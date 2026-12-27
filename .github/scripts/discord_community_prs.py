"""Post newly discovered open community pull requests to Discord once."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from discord_good_first_issues import (
    author_login,
    post_to_discord,
    read_state,
    search_items,
    write_state,
)

QUERY = "org:markup-carve is:pr is:open"
STATE_PATH = Path(".bridge-state/community-prs.json")
INTERNAL_ASSOCIATIONS = {"OWNER", "MEMBER", "COLLABORATOR"}
# GitHub's search results do not always expose an organization's private team
# membership consistently. Keep known internal accounts as a defensive filter.
INTERNAL_LOGINS = {"dereuromark"}


def is_community_pr(item: dict[str, Any]) -> bool:
    user = item.get("user") or {}
    login = author_login(item).lower()
    return (
        item.get("author_association") not in INTERNAL_ASSOCIATIONS
        and login not in INTERNAL_LOGINS
        and user.get("type") != "Bot"
        and not login.endswith("[bot]")
    )


def current_community_prs(github_token: str) -> list[dict[str, Any]]:
    return [item for item in search_items(QUERY, github_token) if is_community_pr(item)]


def discord_payload(item: dict[str, Any]) -> dict[str, Any]:
    repository = item["repository_url"].rsplit("/", 1)[-1]
    title = f"Community PR · {repository}#{item['number']}: {item['title']}"[:256]
    description = (item.get("body") or "No description provided.")[:1000]
    return {
        "username": "Carve GitHub",
        "content": f"New community contribution from **@{author_login(item)}**",
        "embeds": [
            {
                "title": title,
                "url": item["html_url"],
                "description": description,
                "color": 0x3498DB,
                "footer": {"text": "Open pull request · discussion and review welcome"},
            }
        ],
        "allowed_mentions": {"parse": []},
    }


def load_seen() -> set[int]:
    return read_state(STATE_PATH)


def save_seen(seen: set[int]) -> None:
    write_state(STATE_PATH, seen)


def main() -> None:
    github_token = os.environ["GH_TOKEN"]
    discord_webhook = os.environ["DISCORD_WEBHOOK"]
    seen = load_seen()
    pull_requests = current_community_prs(github_token)
    new_items = [item for item in pull_requests if int(item["id"]) not in seen]
    for item in new_items:
        post_to_discord(discord_webhook, discord_payload(item))
        seen.add(int(item["id"]))
        save_seen(seen)
    save_seen(seen)
    print(
        f"Found {len(pull_requests)} open community PRs; posted {len(new_items)} new item(s)."
    )


if __name__ == "__main__":
    main()
