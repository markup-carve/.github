import json
import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("check-repo-baseline.sh")

# Answers `gh api <path> [--paginate] --jq <filter>` from routes.json: a list of
# [status, body] pages per path, stopping at the first failed one as gh does.
FAKE_GH = r"""#!/usr/bin/env python3
import json, os, subprocess, sys
args = sys.argv[1:]
assert args[0] == "api" and not {"-X", "--method", "-f", "-F", "--input"} & set(args)
routes = json.load(open(os.environ["GH_ROUTES"]))
if os.environ.get("FAKE_GH_NOISE"):
    print("* Request took 12ms", file=sys.stderr)
for status, body in routes[args[1].split("?")[0]]:
    if status != 200:
        print(json.dumps(body), end="")
        sys.exit(f"gh: {body['message']} (HTTP {status})")
    subprocess.run(
        ["jq", "-r", args[args.index("--jq") + 1]],
        input=json.dumps(body), text=True, check=True,
    )
"""

SETTINGS = {
    "default_branch": "main",
    "delete_branch_on_merge": True,
    "allow_squash_merge": True,
    "allow_merge_commit": False,
    "allow_rebase_merge": False,
    "allow_auto_merge": True,
    "allow_update_branch": True,
    "has_projects": False,
    "web_commit_signoff_required": False,
}
AREAS = "parser renderer importer ast cli grammar lsp editor corpus spec docs tooling"
LABELS = ["bug", "enhancement", "chore", "documentation"] + [
    f"area:{area}" for area in AREAS.split()
]
LABEL_PAGE = [{"name": name} for name in LABELS]
PROTECTION = {
    "required_status_checks": {"contexts": ["build"], "checks": [{"context": "build"}]},
    "enforce_admins": {"enabled": False},
}
FORBIDDEN = [403, {"message": "Forbidden"}]


def run(
    tmp_path: Path, *args: str, repo: str = "demo", **routes: list
) -> subprocess.CompletedProcess:
    paths = {
        "repos": "orgs/markup-carve/repos",
        "settings": f"repos/markup-carve/{repo}",
        "protection": f"repos/markup-carve/{repo}/branches/main/protection",
        "labels": f"repos/markup-carve/{repo}/labels",
    }
    pages = {
        "repos": [[200, [{"name": "demo"}]]],
        "settings": [[200, SETTINGS]],
        "protection": [[200, PROTECTION]],
        "labels": [[200, LABEL_PAGE]],
        **routes,
    }
    gh = tmp_path / "gh"
    gh.write_text(FAKE_GH)
    gh.chmod(0o755)
    data = tmp_path / "routes.json"
    data.write_text(json.dumps({paths[key]: value for key, value in pages.items()}))
    env = {
        **os.environ,
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "GH_ROUTES": str(data),
        "ORG": "markup-carve",
    }
    return subprocess.run(
        ["bash", str(SCRIPT), *args], env=env, capture_output=True, text=True
    )


def test_compliant_repository_matches(tmp_path: Path) -> None:
    result = run(tmp_path)
    assert (result.returncode, result.stderr) == (0, "")
    assert "all 1 checked repositories match" in result.stdout


def test_gh_diagnostics_are_not_deviations(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("FAKE_GH_NOISE", "1")
    result = run(tmp_path, "demo")
    assert (result.returncode, result.stdout.count("demo:")) == (0, 0)


def test_failed_sort_is_not_a_success(tmp_path: Path) -> None:
    sort = tmp_path / "sort"
    sort.write_text("#!/bin/sh\nexit 1\n")
    sort.chmod(0o755)
    result = run(tmp_path)
    assert (result.returncode, result.stdout) == (2, "")


def test_wrong_setting_is_a_deviation(tmp_path: Path) -> None:
    result = run(tmp_path, settings=[[200, {**SETTINGS, "has_projects": True}]])
    assert result.returncode == 1
    assert "demo: has_projects is true, baseline is false" in result.stdout


def test_partial_repository_list_is_not_a_success(tmp_path: Path) -> None:
    result = run(tmp_path, repos=[[200, [{"name": "demo"}]], FORBIDDEN])
    assert result.returncode == 2
    assert "match" not in result.stdout


def test_protection_beyond_the_baseline_is_reported(tmp_path: Path) -> None:
    protection = {
        **PROTECTION,
        "enforce_admins": {"enabled": True},
        "required_pull_request_reviews": {"required_approving_review_count": 1},
    }
    result = run(tmp_path, "demo", protection=[[200, protection]])
    assert result.returncode == 1
    assert "requires reviews" in result.stdout
    assert "includes administrators" in result.stdout


def test_empty_required_checks_are_reported(tmp_path: Path) -> None:
    protection = {
        **PROTECTION,
        "required_status_checks": {"strict": True, "contexts": [], "checks": []},
    }
    result = run(tmp_path, "demo", protection=[[200, protection]])
    assert result.returncode == 1
    assert "requires no status checks" in result.stdout


def test_missing_protection_is_a_deviation(tmp_path: Path) -> None:
    result = run(
        tmp_path, "demo", protection=[[404, {"message": "Branch not protected"}]]
    )
    assert result.returncode == 1
    assert "main protection is missing" in result.stdout


def test_failed_reads_are_not_deviations(tmp_path: Path) -> None:
    for route in ("settings", "protection", "labels"):
        result = run(tmp_path, "demo", **{route: [FORBIDDEN]})
        assert result.returncode == 2, route
        assert result.stdout == "", route
        assert "could not be read (gh: Forbidden (HTTP 403))" in result.stderr


def test_unreadable_protection_is_not_reported_as_missing(tmp_path: Path) -> None:
    result = run(tmp_path, "demo", protection=[[404, {"message": "Not Found"}]])
    assert result.returncode == 2
    assert "missing" not in result.stdout


def test_failed_label_page_is_not_a_success(tmp_path: Path) -> None:
    result = run(tmp_path, "demo", labels=[[200, LABEL_PAGE], FORBIDDEN])
    assert result.returncode == 2


def test_label_is_found_in_a_long_list(tmp_path: Path) -> None:
    extra = [{"name": f"extra-{number:05}-{'x' * 40}"} for number in range(5000)]
    result = run(tmp_path, "demo", labels=[[200, LABEL_PAGE + extra]])
    assert (result.returncode, result.stdout.count("missing")) == (0, 0)


@pytest.mark.parametrize("repo", ["carve", "carve-js", "carve-php", "carve-rs", "Carve-JS"])
def test_bundling_repositories_must_allow_merge_commits(
    tmp_path: Path, repo: str
) -> None:
    allowed = {**SETTINGS, "allow_merge_commit": True}
    assert run(tmp_path, repo, repo=repo, settings=[[200, allowed]]).returncode == 0
    result = run(tmp_path, repo, repo=repo)
    assert result.returncode == 1
    assert f"{repo}: allow_merge_commit is false, baseline is true" in result.stdout


@pytest.mark.parametrize("repo", ["demo", "carve-py", "js"])
def test_other_repositories_must_not_allow_merge_commits(
    tmp_path: Path, repo: str
) -> None:
    assert run(tmp_path, repo, repo=repo).returncode == 0
    allowed = {**SETTINGS, "allow_merge_commit": True}
    result = run(tmp_path, repo, repo=repo, settings=[[200, allowed]])
    assert result.returncode == 1
    assert f"{repo}: allow_merge_commit is true, baseline is false" in result.stdout


def test_archived_repositories_are_skipped(tmp_path: Path) -> None:
    listed = [{"name": "demo", "archived": False}, {"name": "old", "archived": True}]
    result = run(tmp_path, repos=[[200, listed]])
    assert (result.returncode, result.stderr) == (0, "")
    assert "all 1 checked repositories match" in result.stdout
