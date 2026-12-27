from pathlib import Path

WORKFLOW = Path(__file__).parents[1] / "workflows/discord-good-first-issues.yml"
STEPS = WORKFLOW.read_text(encoding="utf-8").split("\n      - ")


def step(name: str) -> str:
    return next(text for text in STEPS if text.startswith(f"name: {name}\n"))


def test_each_attempt_saves_state_under_its_own_key() -> None:
    key = "key: discord-community-${{ github.run_id }}-${{ github.run_attempt }}\n"
    assert key in step("Restore notification state") + "\n"
    assert key in step("Save notification state") + "\n"


def test_state_saved_by_earlier_runs_is_still_restored() -> None:
    assert "restore-keys: discord-community-" in step("Restore notification state")


def test_pr_feed_runs_after_a_failed_issue_feed_but_not_without_state() -> None:
    assert "id: state\n" in step("Restore notification state")
    condition = (
        "if: ${{ success() || "
        "(!cancelled() && steps.state.outputs.cache-matched-key != '') }}\n"
    )
    assert condition in step("Post new external pull requests")
