import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("discord_good_first_issues.py")
SPEC = importlib.util.spec_from_file_location("discord_good_first_issues", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_discord_payload_is_bounded_and_disables_mentions() -> None:
    payload = MODULE.discord_payload(
        {
            "number": 7,
            "title": "Friendly starter " * 30,
            "html_url": "https://github.com/markup-carve/carve/issues/7",
            "repository_url": "https://api.github.com/repos/markup-carve/carve",
            "body": "@everyone " + "x" * 1200,
            "labels": [{"name": "good first issue"}],
            "user": {"login": "contributor"},
        }
    )
    assert payload["allowed_mentions"] == {"parse": []}
    assert payload["content"].endswith("markup-carve/carve**")
    assert len(payload["embeds"][0]["title"]) == 256
    assert len(payload["embeds"][0]["description"]) == 1000


def test_seen_state_round_trip(tmp_path: Path) -> None:
    MODULE.STATE_PATH = tmp_path / "state.json"
    assert MODULE.load_seen() == set()
    MODULE.save_seen({9, 2})
    assert json.loads(MODULE.STATE_PATH.read_text()) == {"seen": [2, 9]}
    assert MODULE.load_seen() == {2, 9}


def search_api(monkeypatch: pytest.MonkeyPatch, *pages: dict) -> list[str]:
    """Serve these search pages and record every requested URL."""
    urls: list[str] = []

    def fake(method: str, url: str, **_: object) -> dict:
        urls.append(url)
        if method == "POST":
            return {"id": "1"}
        return pages[len([u for u in urls if "/search/" in u]) - 1]

    monkeypatch.setattr(MODULE, "request_json", fake)
    return urls


def issue(number: int, **extra: object) -> dict:
    return {
        "id": number,
        "number": number,
        "title": "Starter",
        "html_url": f"https://github.com/markup-carve/carve/issues/{number}",
        "repository_url": "https://api.github.com/repos/markup-carve/carve",
        "user": {"login": "contributor"},
        **extra,
    }


def test_search_stops_at_the_last_page_github_serves(monkeypatch, capsys) -> None:
    pages = [
        {"total_count": 1200, "items": [issue(n) for n in range(p * 100, p * 100 + 100)]}
        for p in range(10)
    ]
    urls = search_api(monkeypatch, *pages)
    assert len(MODULE.current_issues("token")) == 1000
    assert len(urls) == 10
    assert "::warning::" in capsys.readouterr().out


def test_overlapping_pages_return_an_item_once(monkeypatch) -> None:
    first = {"total_count": 101, "items": [issue(n) for n in range(100)]}
    second = {"total_count": 101, "items": [issue(99), issue(100)]}
    search_api(monkeypatch, first, second)
    assert [item["id"] for item in MODULE.current_issues("token")] == list(range(101))


def test_incomplete_search_keeps_its_items_and_warns(monkeypatch, capsys) -> None:
    page = {"total_count": 123, "incomplete_results": True, "items": [issue(1)]}
    search_api(monkeypatch, page)
    assert len(MODULE.current_issues("token")) == 1
    assert "incomplete" in capsys.readouterr().out


def test_payload_accepts_a_missing_author() -> None:
    payload = MODULE.discord_payload(issue(1, user=None))
    assert payload["embeds"][0]["footer"]["text"] == "Opened by ghost"


@pytest.mark.parametrize("text", ['{"seen":[', "{}", "[]", "", '{"seen": null}'])
def test_corrupt_state_stops_the_run_and_is_kept(monkeypatch, tmp_path, text) -> None:
    state = tmp_path / "state.json"
    state.write_text(text)
    monkeypatch.setattr(MODULE, "STATE_PATH", state)
    monkeypatch.setenv("GH_TOKEN", "token")
    monkeypatch.setenv("DISCORD_WEBHOOK", "https://discord.invalid/hook")
    urls = search_api(monkeypatch, {"total_count": 1, "items": [issue(1)]})
    with pytest.raises(RuntimeError, match="unreadable notification state"):
        MODULE.main()
    assert urls == []
    assert state.read_text() == text


def test_state_survives_an_interrupted_write(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(MODULE, "STATE_PATH", tmp_path / "state.json")
    MODULE.save_seen({1})

    def interrupted(path: Path, text: str, **_: object) -> int:
        with path.open("w", encoding="utf-8") as file:
            file.write(text[:4])
        raise OSError("disk full")

    monkeypatch.setattr(Path, "write_text", interrupted)
    with pytest.raises(OSError):
        MODULE.save_seen({1, 2})
    assert MODULE.load_seen() == {1}


def test_known_items_stay_silent_and_new_ones_wait_for_delivery(
    monkeypatch, tmp_path
) -> None:
    state = tmp_path / "state.json"
    state.write_text('{"seen": [1]}\n')
    monkeypatch.setattr(MODULE, "STATE_PATH", state)
    monkeypatch.setenv("GH_TOKEN", "token")
    monkeypatch.setenv("DISCORD_WEBHOOK", "https://discord.invalid/hook?thread_id=5")
    urls = search_api(monkeypatch, {"total_count": 2, "items": [issue(1), issue(2)]})
    MODULE.main()
    assert urls[1:] == ["https://discord.invalid/hook?thread_id=5&wait=true"]
    assert json.loads(state.read_text()) == {"seen": [1, 2]}
