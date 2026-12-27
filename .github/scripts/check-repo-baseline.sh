#!/usr/bin/env bash
# Reports repositories whose settings do not match REPOSITORY_BASELINE.md.
#
# Read-only on purpose: GitHub applies nothing at repository creation, so the
# gap this closes is "nobody noticed", not "nobody could fix it". Applying a
# correction is a maintainer action, with the commands the baseline page gives.
#
# Usage: check-repo-baseline.sh [repo ...]   (no argument: every repository that is not archived)
# Exit 0 everything matches, 1 a deviation was found, 2 something could not be read.

set -uo pipefail

ORG=${ORG:-markup-carve}

command -v gh >/dev/null || { echo "gh is not on PATH" >&2; exit 2; }

# The settings the baseline page pins, as field:expected.
EXPECTED=(
  default_branch:main
  delete_branch_on_merge:true
  allow_squash_merge:true
  allow_merge_commit:false
  allow_rebase_merge:false
  allow_auto_merge:true
  allow_update_branch:true
  has_projects:false
  web_commit_signoff_required:false
)

# The repositories that allow merge commits; REPOSITORY_BASELINE.md says why.
MERGE_COMMIT_REPOS=' carve carve-js carve-php carve-rs '

# The kind and area labels every repository carries. Keep in step with the
# autopilot skill's taxonomy, which is what creates them.
LABELS=(
  bug enhancement chore documentation
  area:parser area:renderer area:importer area:ast area:cli area:grammar
  area:lsp area:editor area:corpus area:spec area:docs area:tooling
)

deviations=0
unreadable=0

note() {
  printf '%s: %s\n' "$1" "$2"
  deviations=$((deviations + 1))
}

unread() {
  local reason
  reason=$(grep -o 'gh: .*' <<<"$3" | tail -n 1)
  printf '%s: %s could not be read (%s)\n' "$1" "$2" "${reason:-${3##*$'\n'}}" >&2
  unreadable=$((unreadable + 1))
}

# Prints what the protection does that the baseline does not allow.
PROTECTION_JQ='
  (if ((.required_status_checks.contexts // []) + (.required_status_checks.checks // []) | length) == 0
    then "protection requires no status checks" else empty end),
  (if .required_pull_request_reviews != null
    then "protection requires reviews, baseline does not" else empty end),
  (if .enforce_admins.enabled == true
    then "protection includes administrators, baseline does not" else empty end)'

check_repo() {
  local repo=$1 settings pair field want got branch protection line labels label

  # One request for every pinned field, as `field<TAB>value` lines.
  settings=$(gh api "repos/$ORG/$repo" \
    --jq 'to_entries[] | select(.value != null) | "\(.key)\t\(.value)"' 2>&1) || {
    unread "$repo" 'settings' "$settings"
    return
  }

  for pair in "${EXPECTED[@]}"; do
    field=${pair%%:*}
    want=${pair#*:}
    if [ "$field" = allow_merge_commit ] && [[ $MERGE_COMMIT_REPOS == *" ${repo,,} "* ]]; then
      want=true
    fi
    got=$(awk -F'\t' -v f="$field" '$1 == f { print $2; exit }' <<<"$settings")
    [ -n "$got" ] || got='(absent)'
    [ "$got" = "$want" ] || note "$repo" "$field is $got, baseline is $want"
  done

  branch=$(awk -F'\t' '$1 == "default_branch" { print $2; exit }' <<<"$settings")
  branch=${branch:-main}

  if protection=$(gh api "repos/$ORG/$repo/branches/$branch/protection" --jq "$PROTECTION_JQ" 2>&1); then
    while IFS= read -r line; do
      # The prefix keeps out what gh itself writes to stderr.
      [[ $line != 'protection '* ]] || note "$repo" "$branch $line"
    done <<<"$protection"
  # A plain "Not Found" is a token without admin access, not a missing protection.
  elif grep -qE 'Branch not (protected|found)' <<<"$protection"; then
    note "$repo" "$branch protection is missing"
  else
    unread "$repo" "$branch protection" "$protection"
  fi

  labels=$(gh api "repos/$ORG/$repo/labels?per_page=100" --paginate --jq '.[].name' 2>&1) || {
    unread "$repo" 'labels' "$labels"
    return
  }
  for label in "${LABELS[@]}"; do
    grep -qxF -- "$label" <<<"$labels" || note "$repo" "label $label is missing"
  done
}

repos=("$@")
if [ ${#repos[@]} -eq 0 ]; then
  names=$(gh api "orgs/$ORG/repos?per_page=100&type=all" --paginate --jq '.[] | select(.archived | not) | .name' | sort) || {
    echo "the repository list of $ORG could not be read" >&2
    exit 2
  }
  [ -n "$names" ] || { echo "no repositories returned for $ORG" >&2; exit 2; }
  mapfile -t repos <<<"$names"
fi

for repo in "${repos[@]}"; do
  check_repo "$repo"
done

if [ "$deviations" -gt 0 ]; then
  printf '\n%d deviation(s). REPOSITORY_BASELINE.md has the commands that correct them.\n' "$deviations"
fi
if [ "$unreadable" -gt 0 ]; then
  printf '%d read(s) failed, so this report is incomplete.\n' "$unreadable" >&2
  exit 2
fi
if [ "$deviations" -eq 0 ]; then
  printf 'baseline: all %d checked repositories match\n' "${#repos[@]}"
  exit 0
fi
exit 1
