"""Offline tests for the release-from-tool action (card TOOL-004)."""

from __future__ import annotations

from unittest.mock import patch

from rel_status import ReleaseInfo, RepoStatus
from rel_status.release import build_gh_command, release_notes, run_release


def _harmonised_statuses() -> list[RepoStatus]:
    rel = ReleaseInfo(
        tag_name="v0.2.0", name="root", published_at="2026-11-23T00:00:00Z",
        prerelease=False, draft=False, html_url="https://github.com/o/parent/releases/tag/v0.2.0",
    )
    return [
        RepoStatus(slug="o/parent", path=".", depth=0, releases=[rel], tags=["v0.4.0", "v0.2.0"],
                   head_sha="a" * 40),
        RepoStatus(slug="o/child", path="src", depth=1, releases=[], tags=["v0.4.0"],
                   pointer_sha="b" * 40, head_sha="b" * 40),
    ]


def _patch_collect(statuses: list[RepoStatus]):
    return patch("rel_status.release.collect_statuses", return_value=statuses)


def test_run_release_dry_run_ready_prints_command_without_executing() -> None:
    with _patch_collect(_harmonised_statuses()), patch(
        "rel_status.release.subprocess.run"
    ) as run_mock:
        result = run_release("o/parent", target="v0.4.0", dry_run=True)

    assert result.ok and result.target == "v0.4.0"
    assert result.command is not None and result.command[0] == "gh"
    assert "release" in result.command and "create" in result.command and "v0.4.0" in result.command
    run_mock.assert_not_called()  # dry run must never shell out
    assert "DRY RUN" in result.message


def test_run_release_refuses_when_not_harmonised() -> None:
    statuses = _harmonised_statuses()
    statuses[1].tags = ["v0.2.1"]  # subrepo lags the target
    with _patch_collect(statuses), patch("rel_status.release.subprocess.run") as run_mock:
        result = run_release("o/parent", target="v0.4.0", dry_run=False)

    assert not result.ok
    assert "blockers" in result.message and "o/child" in result.message
    run_mock.assert_not_called()  # gating must prevent any gh invocation


def test_run_release_refuses_on_pointer_drift() -> None:
    statuses = _harmonised_statuses()
    statuses[1].pointer_sha = "c" * 40  # parent records an older commit
    with _patch_collect(statuses), patch("rel_status.release.subprocess.run") as run_mock:
        result = run_release("o/parent", target="v0.4.0")

    assert not result.ok
    assert any("pointer" in b for b in (result.harmonisation.blockers if result.harmonisation else []))
    run_mock.assert_not_called()


def test_run_release_executes_gh_when_ready() -> None:
    statuses = _harmonised_statuses()
    with _patch_collect(statuses), patch(
        "rel_status.release.subprocess.run", return_value=_proc(0)
    ) as run_mock:
        result = run_release("o/parent", target="v0.4.0")

    assert result.ok and result.message.startswith("Release v0.4.0 created")
    run_mock.assert_called_once()
    assert run_mock.call_args.args[0][0] == "gh"


def test_run_release_reports_gh_failure() -> None:
    statuses = _harmonised_statuses()
    with _patch_collect(statuses), patch(
        "rel_status.release.subprocess.run", return_value=_proc(1)
    ):
        result = run_release("o/parent", target="v0.4.0")

    assert not result.ok
    assert "exit code 1" in result.message


def _proc(code: int):
    from types import SimpleNamespace

    return SimpleNamespace(returncode=code)


def test_release_notes_lists_submodules_and_exclusions() -> None:
    from rel_status.collector import Harmonisation, HarmonisationRow

    statuses = _harmonised_statuses() + [
        RepoStatus(slug="x/external", path="ext", depth=1, error="excluded by --exclude (ext)"),
    ]
    rows = [
        HarmonisationRow("o/parent", ".", 0, "v0.4.0", True, None, "a" * 40, None),
        HarmonisationRow("o/child", "src", 1, "v0.4.0", True, "b" * 40, "b" * 40, True),
    ]
    verdict = Harmonisation(target="v0.4.0", ready=True, rows=rows)
    notes = release_notes("o/parent", verdict, statuses)

    assert "`o/parent`" in notes and "v0.4.0" in notes
    assert "`o/child` (src)" in notes
    assert "`x/external`" in notes  # excluded repos are visible, not hidden


def test_build_gh_command_shape() -> None:
    command = build_gh_command("o/parent", "v0.4.0", "notes body")
    assert command[:4] == ["gh", "release", "create", "v0.4.0"]
    assert "--verify-tag" in command
