"""Post newly discovered `good first issue` items to Discord."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import parse_qsl, quote_plus, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

GITHUB_API = "https://api.github.com"
QUERY = 'org:markup-carve is:issue is:open label:"good first issue"'
STATE_PATH = Path(".bridge-state/good-first-issues.json")
PAGE_SIZE = 100
# GitHub search rejects any page past the first 1,000 results.
MAX_PAGES = 10


def request_json(
    method: str,
    url: str,
    *,
    token: str | None = None,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "markup-carve-discord",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    for attempt in range(3):
        try:
            with urlopen(
                Request(url, data=data, headers=headers, method=method)
            ) as response:
                raw = response.read()
                return json.loads(raw) if raw else {}
        except HTTPError as error:
            if error.code == 429 and attempt < 2:
                time.sleep(float(error.headers.get("Retry-After", "1")))
                continue
            detail = error.read().decode(errors="replace")
            raise RuntimeError(
                f"{method} request failed with HTTP {error.code}: {detail}"
            ) from error
    raise RuntimeError("request retry limit reached")


def search_items(query: str, github_token: str) -> list[dict[str, Any]]:
    """Return each search hit once; pages can overlap while items are created."""
    found: dict[int, dict[str, Any]] = {}
    total = 0
    incomplete = False
    for page in range(1, MAX_PAGES + 1):
        url = f"{GITHUB_API}/search/issues?q={quote_plus(query)}&sort=created&order=asc&per_page={PAGE_SIZE}&page={page}"
        response = request_json("GET", url, token=github_token)
        items = response.get("items", [])
        for item in items:
            found.setdefault(int(item["id"]), item)
        total = max(total, int(response.get("total_count", 0)))
        incomplete = incomplete or bool(response.get("incomplete_results"))
        if len(items) < PAGE_SIZE:
            break
    # A missed item stays unseen, so a later run still announces it.
    if incomplete:
        print("::warning::GitHub returned incomplete search results.")
    if total > MAX_PAGES * PAGE_SIZE:
        print(f"::warning::Only the oldest 1,000 of {total} search results are reachable.")
    return list(found.values())


def current_issues(github_token: str) -> list[dict[str, Any]]:
    return search_items(QUERY, github_token)


def author_login(item: dict[str, Any]) -> str:
    """Return the author, or GitHub's placeholder when the account is gone."""
    return (item.get("user") or {}).get("login") or "ghost"


def post_to_discord(webhook: str, payload: dict[str, Any]) -> None:
    # Without wait=true Discord answers before it has saved the message.
    parts = urlsplit(webhook)
    query = [pair for pair in parse_qsl(parts.query) if pair[0] != "wait"]
    url = urlunsplit(parts._replace(query=urlencode([*query, ("wait", "true")])))
    request_json("POST", url, payload=payload)


def discord_payload(issue: dict[str, Any]) -> dict[str, Any]:
    repository = issue["repository_url"].rsplit("/", 1)[-1]
    labels = ", ".join(label["name"] for label in issue.get("labels", []))[:1024]
    title = f"#{issue['number']}: {issue['title']}"[:256]
    return {
        "username": "Carve GitHub",
        "content": f"New good first issue in **markup-carve/{repository}**",
        "embeds": [
            {
                "title": title,
                "url": issue["html_url"],
                "description": (issue.get("body") or "No description provided.")[:1000],
                "color": 0x57F287,
                "fields": [{"name": "Labels", "value": labels or "good first issue"}],
                "footer": {"text": f"Opened by {author_login(issue)}"},
            }
        ],
        "allowed_mentions": {"parse": []},
    }


def read_state(path: Path) -> set[int]:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return set()
    try:
        return {int(item_id) for item_id in json.loads(text)["seen"]}
    except (KeyError, TypeError, ValueError) as error:
        # An empty set here would announce every open item again.
        raise RuntimeError(f"unreadable notification state in {path}") from error


def write_state(path: Path, seen: set[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Replace in one step: a run stopped mid-write must not leave half a file.
    partial = path.with_name(path.name + ".tmp")
    partial.write_text(json.dumps({"seen": sorted(seen)}) + "\n", encoding="utf-8")
    partial.replace(path)


def load_seen() -> set[int]:
    return read_state(STATE_PATH)


def save_seen(seen: set[int]) -> None:
    write_state(STATE_PATH, seen)


def main() -> None:
    github_token = os.environ["GH_TOKEN"]
    discord_webhook = os.environ["DISCORD_WEBHOOK"]
    seen = load_seen()
    issues = current_issues(github_token)
    new_issues = [issue for issue in issues if int(issue["id"]) not in seen]
    for issue in new_issues:
        post_to_discord(discord_webhook, discord_payload(issue))
        seen.add(int(issue["id"]))
        # Preserve every successful delivery if a later webhook call fails.
        save_seen(seen)
    save_seen(seen)
    print(
        f"Found {len(issues)} open good-first issues; posted {len(new_issues)} new item(s)."
    )


if __name__ == "__main__":
    main()
