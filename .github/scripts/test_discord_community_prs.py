import importlib.util
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).parent
sys.path.insert(0, str(SCRIPTS))
SPEC = importlib.util.spec_from_file_location(
    "discord_community_prs", SCRIPTS / "discord_community_prs.py"
)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def item(
    *, association: str = "NONE", user_type: str = "User", login: str = "outside"
) -> dict:
    return {
        "id": 42,
        "number": 3,
        "title": "Improve parser behavior",
        "html_url": "https://github.com/markup-carve/carve/pull/3",
        "repository_url": "https://api.github.com/repos/markup-carve/carve",
        "body": "A focused contribution.",
        "author_association": association,
        "user": {"login": login, "type": user_type},
    }


def test_filter_keeps_community_and_excludes_internal_and_bots() -> None:
    assert MODULE.is_community_pr(item())
    assert not MODULE.is_community_pr(item(association="MEMBER"))
    assert not MODULE.is_community_pr(item(association="OWNER"))
    assert not MODULE.is_community_pr(item(login="dereuromark"))
    assert not MODULE.is_community_pr(item(login="Dereuromark"))
    assert not MODULE.is_community_pr(item(user_type="Bot"))
    assert not MODULE.is_community_pr(item(login="dependabot[bot]"))


def test_payload_announces_only_open_pr_context_without_mentions() -> None:
    payload = MODULE.discord_payload(item())
    assert payload["allowed_mentions"] == {"parse": []}
    assert "New community contribution" in payload["content"]
    assert "Open pull request" in payload["embeds"][0]["footer"]["text"]
    assert "closed" not in str(payload).lower()
    assert "merged" not in str(payload).lower()


def test_missing_author_is_handled() -> None:
    pull_request = {**item(), "user": None}
    assert MODULE.is_community_pr(pull_request)
    assert "**@ghost**" in MODULE.discord_payload(pull_request)["content"]


def test_main_posts_each_new_pr_once_and_waits_for_delivery(
    monkeypatch, tmp_path
) -> None:
    state = tmp_path / "state.json"
    state.write_text('{"seen": [1]}\n')
    pages = [
        [{**item(), "id": number} for number in range(1, 101)],
        [{**item(), "id": 100}],
    ]
    posted: list[str] = []

    def fake(method: str, url: str, **_: object) -> dict:
        if method == "POST":
            posted.append(url)
            return {"id": "1"}
        return {"total_count": 100, "items": pages.pop(0)}

    # Patch both names: the module may call its own import of the function.
    monkeypatch.setattr(sys.modules["discord_good_first_issues"], "request_json", fake)
    monkeypatch.setattr(MODULE, "request_json", fake, raising=False)
    monkeypatch.setattr(MODULE, "STATE_PATH", state)
    monkeypatch.setenv("GH_TOKEN", "token")
    monkeypatch.setenv("DISCORD_WEBHOOK", "https://discord.invalid/hook")
    MODULE.main()
    assert posted == ["https://discord.invalid/hook?wait=true"] * 99
    assert json.loads(state.read_text()) == {"seen": list(range(1, 101))}


def test_corrupt_state_is_an_error(monkeypatch, tmp_path) -> None:
    state = tmp_path / "state.json"
    state.write_text('{"seen":[')
    monkeypatch.setattr(MODULE, "STATE_PATH", state)
    try:
        MODULE.load_seen()
    except RuntimeError:
        return
    raise AssertionError("corrupt state was read as empty")
