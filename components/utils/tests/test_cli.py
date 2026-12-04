"""CLI tests (cards TOOL-003): default repo argument."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from rel_status import RepoStatus
from rel_status.cli import main


def test_collect_defaults_to_edo_parent_repo(tmp_path: Path) -> None:
    out = tmp_path / "REL_STATUS.md"
    captured: dict[str, object] = {}

    def fake_collect(**kwargs: object) -> list[RepoStatus]:
        captured.update(kwargs)
        return [RepoStatus(slug="EnergyDataOrchestrator/edo", path=".", depth=0)]

    with (
        patch("rel_status.cli.collect_statuses", fake_collect),
        patch("rel_status.cli.parse_github_slug", side_effect=lambda raw: (*raw.split("/"),)),
    ):
        exit_code = main(["collect", "-o", str(out)])

    assert exit_code == 0
    assert captured["owner"] == "EnergyDataOrchestrator"
    assert captured["repo"] == "edo"
    assert out.exists()
