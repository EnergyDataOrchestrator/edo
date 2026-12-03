"""Offline unit tests for the rel-status collector logic (card TOOL-001)."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from rel_status import ReleaseInfo, RepoStatus
from rel_status.collector import (
    collect_statuses,  # noqa: F401 (used via patch below)
    parse_gitmodules,
    parse_github_slug,
    render_markdown,
)


# --- parse_github_slug ------------------------------------------------------


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("org/repo", ("org", "repo")),
        ("https://github.com/org/repo", ("org", "repo")),
        ("https://github.com/org/repo.git", ("org", "repo")),
        ("git@github.com:org/repo", ("org", "repo")),
        ("git@github.com:org/repo.git", ("org", "repo")),
        ("https://github.com/org/repo/", ("org", "repo")),
    ],
)
def test_parse_github_slug_accepts_common_forms(raw: str, expected: tuple[str, str]) -> None:
    assert parse_github_slug(raw) == expected


@pytest.mark.parametrize("raw", ["", "not-a-slug", "https://gitlab.com/org/repo"])
def test_parse_github_slug_rejects_non_github(raw: str) -> None:
    assert parse_github_slug(raw) is None


# --- parse_gitmodules -------------------------------------------------------


def test_parse_gitmodules_reads_paths_and_urls() -> None:
    content = """
# comment
[submodule "core"]
	path = core
	url = git@github.com:EnergyDataOrchestrator/regimo-core.git
[submodule "frontend/vue-frontend"]
	path = frontend/vue-frontend
	url = https://github.com/EnergyDataOrchestrator/vue-frontend.git
"""
    entries = parse_gitmodules(content)
    assert entries == [
        ("core", "git@github.com:EnergyDataOrchestrator/regimo-core.git"),
        ("frontend/vue-frontend", "https://github.com/EnergyDataOrchestrator/vue-frontend.git"),
    ]


def test_parse_gitmodules_empty_content() -> None:
    assert parse_gitmodules("") == []


# --- collect_statuses (injected fake API, no network) ------------------------


def _b64(text: str) -> str:
    import base64

    return base64.b64encode(text.encode()).decode()


def _gitmodules_response(content: str) -> dict[str, str]:
    return {"encoding": "base64", "content": _b64(content)}


def _fake_get(responses: dict[str, object]):
    """Return a github_get_json stand-in keyed by endpoint substring."""

    def fake(endpoint: str, token: str | None, params=None):
        for key, value in responses.items():
            if key in endpoint:
                if isinstance(value, str):
                    return None, value
                return value, None
        return None, f"unexpected endpoint {endpoint}"

    return fake


def test_collect_statuses_traverses_submodules_recursively() -> None:
    responses = {
        "/releases": [
            {"tag_name": "v1.0.0", "name": "One", "published_at": "2026-12-01T00:00:00Z"}
        ],
        "/contents/.gitmodules": _gitmodules_response(
            'path = src\nurl = git@github.com:org/child.git'
        ),
    }
    with patch("rel_status.collector.github_get_json", _fake_get(responses)):
        statuses = collect_statuses("org", "parent", token=None)

    assert [s.slug for s in statuses] == ["org/parent", "org/child"]
    root, child = statuses
    assert root.depth == 0 and root.path == "."
    assert child.depth == 1 and child.path == "src"
    assert root.releases[0].tag_name == "v1.0.0"
    assert child.releases[0].tag_name == "v1.0.0"


def test_collect_statuses_surfaces_errors_per_repo_without_crashing() -> None:
    responses = {
        "org/parent/releases": "HTTP 404 (Not Found): {}",
        "org/parent/contents/.gitmodules": _gitmodules_response(
            "[submodule \"ext\"]\npath = ext\nurl = https://gitlab.com/a/b.git\n"
            "[submodule \"other\"]\npath = other\nurl = git@github.com:org/other.git"
        ),
        "org/other/releases": [
            {"tag_name": "v0.2.0", "name": "n", "published_at": "2026-11-23T00:00:00Z"}
        ],
        "org/other/contents/.gitmodules": [],
    }
    with patch("rel_status.collector.github_get_json", _fake_get(responses)):
        statuses = collect_statuses("org", "parent", token=None)

    by_slug = {s.slug: s for s in statuses}
    assert by_slug["org/parent"].error and by_slug["org/parent"].error.startswith("HTTP 404")
    # non-GitHub submodule URL is reported as its own error row, collection continues
    assert any("gitlab" in s.slug for s in statuses)
    assert by_slug["org/other"].releases[0].tag_name == "v0.2.0"


def test_collect_statuses_non_recursive_stops_at_depth_zero() -> None:
    responses = {
        "/releases": [],
        "/contents/.gitmodules": _gitmodules_response("url = git@github.com:o/child.git"),
        "o/child/releases": [],
        "o/child/contents/.gitmodules": [],
    }
    with patch("rel_status.collector.github_get_json", _fake_get(responses)):
        statuses = collect_statuses("o", "parent", token=None, recursive=False)

    assert [s.slug for s in statuses] == ["o/parent"]


def test_collect_statuses_visits_diamond_dependency_once() -> None:
    # parent -> {a, b}; a -> shared; b -> shared (shared must be collected once)
    responses = {
        "parent/contents/.gitmodules": _gitmodules_response(
            "[submodule \"a\"]\npath = a\nurl = git@github.com:o/a.git\n"
            "[submodule \"b\"]\npath = b\nurl = git@github.com:o/b.git"
        ),
        "o/a/contents/.gitmodules": _gitmodules_response(
            "path = s\nurl = git@github.com:o/shared.git"
        ),
        "o/b/contents/.gitmodules": _gitmodules_response(
            "path = s\nurl = git@github.com:o/shared.git"
        ),
        "o/shared/contents/.gitmodules": [],
    }
    with patch("rel_status.collector.github_get_json", _fake_get(responses)):
        statuses = collect_statuses("o", "parent", token=None)

    shared_rows = [s for s in statuses if s.slug == "o/shared"]
    assert len(shared_rows) == 1, "diamond dependency must be visited once"


# --- --exclude (card TOOL-002) -------------------------------------------------


def _exclusion_responses() -> dict[str, object]:
    return {
        "parent/contents/.gitmodules": _gitmodules_response(
            "[submodule \"stagehmc\"]\npath = stagehmc\nurl = git@github.com:GhassenMr07/StageHMC.git\n"
            "[submodule \"core\"]\npath = core\nurl = git@github.com:o/core.git"
        ),
        "o/core/contents/.gitmodules": _gitmodules_response(
            "path = nested\nurl = git@github.com:GhassenMr07/StageHMC.git"
        ),
        "o/core/releases": [],
        "GhassenMr07/StageHMC/releases": [],
        "GhassenMr07/StageHMC/contents/.gitmodules": [],
    }


def test_exclude_by_slug_and_path_marks_rows_without_fetching() -> None:
    seen: list[str] = []

    def tracking_fake(endpoint: str, token: str | None, params=None):
        seen.append(endpoint)
        return _fake_get(_exclusion_responses())(endpoint, token, params)

    with patch("rel_status.collector.github_get_json", tracking_fake):
        statuses = collect_statuses(
            "o", "parent", token=None, exclude={"GhassenMr07/StageHMC"}
        )

    excluded = [s for s in statuses if "StageHMC" in s.slug]
    # both the direct submodule and the nested one are excluded (slug propagates)
    assert len(excluded) == 2
    assert all(s.error and s.error.startswith("excluded by --exclude") for s in excluded)
    # exclusion row must show the submodule path, not the slug
    assert any(s.path == "stagehmc" for s in excluded)
    # excluded repos must not trigger a releases fetch
    assert all("StageHMC/releases" not in endpoint for endpoint in seen)

    core = next(s for s in statuses if s.slug == "o/core")
    assert core.error is None and core.releases == []


def test_exclude_by_submodule_path_case_insensitive() -> None:
    # path exclusion matches the full combined path (case-insensitive);
    # a StageHMC instance nested under another submodule is NOT excluded by it
    with patch("rel_status.collector.github_get_json", _fake_get(_exclusion_responses())):
        statuses = collect_statuses("o", "parent", token=None, exclude={"STAGEHMC"})

    excluded = [s for s in statuses if s.error and s.error.startswith("excluded by --exclude")]
    assert len(excluded) == 1  # only the direct submodule (path 'stagehmc')
    assert excluded[0].slug == "GhassenMr07/StageHMC" and excluded[0].path == "stagehmc"

    nested = next(s for s in statuses if s.slug == "GhassenMr07/StageHMC" and s.path != "stagehmc")
    assert nested.error is None and nested.releases == []


# --- render_markdown ---------------------------------------------------------


def _sample_statuses() -> list[RepoStatus]:
    return [
        RepoStatus(
            slug="o/parent",
            path=".",
            depth=0,
            releases=[
                ReleaseInfo(
                    tag_name="v1.0.0",
                    name="First | release",
                    published_at="2026-12-01T10:00:00Z",
                    prerelease=False,
                    draft=False,
                    html_url="https://github.com/o/parent/releases/tag/v1.0.0",
                )
            ],
        ),
        RepoStatus(slug="o/child", path="src/child", depth=1, releases=[]),
        RepoStatus(
            slug="gitlab.com/x/y",
            path="ext",
            depth=1,
            error="Unsupported or non-GitHub submodule URL: https://gitlab.com/x/y",
        ),
    ]


def test_render_markdown_summary_and_details() -> None:
    md = render_markdown("o/parent", _sample_statuses())
    assert "# Release Status Report" in md
    assert "`o/parent`" in md
    assert "| Root |" in md
    assert "Submodule (`src/child`)" in md
    assert "Error: Unsupported or non-GitHub submodule URL" in md
    assert "`v1.0.0`" in md
    # pipe in release names must be escaped for the Markdown table
    assert "First \\| release" in md


def test_render_markdown_empty_release_section() -> None:
    md = render_markdown("o/child", [RepoStatus(slug="o/child", path=".", depth=0, releases=[])])
    assert "_No releases found._" in md


# --- live (opt-in) ------------------------------------------------------------


@pytest.mark.live
def test_live_collect_parent_repo() -> None:
    import os

    if os.environ.get("EDO_LIVE_GITHUB") != "1":
        pytest.skip("EDO_LIVE_GITHUB=1 not set")
    statuses = collect_statuses(
        "EnergyDataOrchestrator", "regimo-infrastructure", token=None
    )
    assert statuses[0].slug == "EnergyDataOrchestrator/regimo-infrastructure"
