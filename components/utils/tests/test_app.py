"""Headless Textual tests for the rel-status TUI (card TOOL-001)."""

from __future__ import annotations

from rel_status import ReleaseInfo, RepoStatus
from rel_status.app import RelStatusApp

FAKE_STATUSES = [
    RepoStatus(
        slug="o/parent",
        path=".",
        depth=0,
        releases=[
            ReleaseInfo(
                tag_name="v1.0.0",
                name="One",
                published_at="2026-12-01T10:00:00Z",
                prerelease=False,
                draft=False,
                html_url="https://github.com/o/parent/releases/tag/v1.0.0",
            )
        ],
    ),
    RepoStatus(slug="o/child", path="src/child", depth=1, releases=[]),
]


def _fake_collect(**kwargs):
    assert kwargs["owner"] == "o" and kwargs["repo"] == "parent"
    return FAKE_STATUSES


async def test_collect_populates_table_and_detail() -> None:
    app = RelStatusApp(collect_fn=_fake_collect, token=None)
    async with app.run_test() as pilot:
        app.query_one("#repo-input").value = "o/parent"
        await pilot.press("r")
        await pilot.pause()

        table = app.query_one("#status-table")
        assert table.row_count == 2
        assert app._root_slug == "o/parent"
        assert "2 repositories" in app._status_message

        detail = app.query_one("#detail-table")
        assert detail.row_count == 1  # root has one release


async def test_write_report_before_collection_is_rejected() -> None:
    app = RelStatusApp(collect_fn=_fake_collect, token=None)
    async with app.run_test() as pilot:
        await pilot.press("w")
        await pilot.pause()
        assert "Nothing collected yet" in app._status_message


async def test_write_report_after_collection(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    app = RelStatusApp(collect_fn=_fake_collect, token=None)
    async with app.run_test() as pilot:
        app.query_one("#repo-input").value = "o/parent"
        await pilot.press("r")
        await pilot.pause()
        await pilot.press("w")
        await pilot.pause()

        report = tmp_path / "REL_STATUS.md"
        assert report.exists()
        assert "o/parent" in report.read_text(encoding="utf-8")
        assert "REL_STATUS.md" in app._status_message and "2 repositories" in app._status_message
