"""Offline unit tests for the rel-status collector logic (card TOOL-001)."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from rel_status import ReleaseInfo, RepoStatus
from rel_status.collector import (
    collect_statuses,  # noqa: F401 (used via patch below)
    harmonisation_report,
    latest_tag,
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


# --- tags (card TOOL-003, BUG-001) --------------------------------------------


def test_collect_statuses_fetches_tags_alongside_releases() -> None:
    responses = {
        "/releases": [
            {"tag_name": "v0.2.1", "name": "n", "published_at": "2026-12-02T00:00:00Z"}
        ],
        "/tags": [
            {"name": "v0.2.1", "commit": {"sha": "a"}},
            {"name": "v0.4.0", "commit": {"sha": "b"}},
            {"name": "v0.2.0", "commit": {"sha": "c"}},
        ],
    }
    with patch("rel_status.collector.github_get_json", _fake_get(responses)):
        statuses = collect_statuses("o", "parent", token=None)

    assert statuses[0].tags == ["v0.2.1", "v0.4.0", "v0.2.0"]
    assert statuses[0].error is None


def test_collect_statuses_tolerates_failing_tags_fetch() -> None:
    responses = {
        "/releases": [
            {"tag_name": "v1.0.0", "name": "n", "published_at": "2026-12-01T00:00:00Z"}
        ],
        "/tags": "HTTP 500 (Server Error): {}",
    }
    with patch("rel_status.collector.github_get_json", _fake_get(responses)):
        statuses = collect_statuses("o", "parent", token=None)

    assert statuses[0].error is None, "a failing tags fetch must not become a repo error"
    assert statuses[0].tags == []
    assert statuses[0].releases[0].tag_name == "v1.0.0"


def test_latest_tag_sorts_semver_aware() -> None:
    assert latest_tag(["v0.2.1", "v0.10.0", "v0.9.0"]) == "v0.10.0"
    assert latest_tag(["v0.4.0", "v0.2.0", "v1.0.0"]) == "v1.0.0"
    assert latest_tag(["release-42", "v0.1.0"]) == "v0.1.0"  # non-numeric tags last
    assert latest_tag([]) is None


def test_render_markdown_shows_tag_only_repo_and_mismatch() -> None:
    statuses = [
        RepoStatus(
            slug="o/tagged",
            path="sub",
            depth=1,
            releases=[],
            tags=["v0.4.0", "v0.2.1"],
        ),
        RepoStatus(
            slug="o/lagging",
            path="sub2",
            depth=1,
            releases=[
                ReleaseInfo(
                    tag_name="v0.2.1",
                    name="old",
                    published_at="2026-12-02T00:00:00Z",
                    prerelease=False,
                    draft=False,
                    html_url="https://github.com/o/lagging/releases/tag/v0.2.1",
                )
            ],
            tags=["v0.4.0", "v0.2.1"],
        ),
    ]
    md = render_markdown("o/root", statuses)

    # summary header carries the new column and both states are visible
    assert "| Role / Path | Repository | Latest Tag | Latest Release |" in md
    assert "| Submodule (`sub`) | [`o/tagged`](https://github.com/o/tagged) | `v0.4.0` | — | — | 0 | Tag only (no release) |" in md
    assert "Tag ahead of release" in md
    # detailed section lists the tags and names the tag-only case
    assert "**Tags (2):** `v0.4.0`, `v0.2.1`" in md
    assert "_No release objects (tag-only repo)._" in md


# --- pointer/HEAD + harmonisation (card TOOL-004) -----------------------------


def test_collect_statuses_resolves_pointer_and_head() -> None:
    responses = {
        "o/parent/contents/.gitmodules": _gitmodules_response(
            "path = src\nurl = git@github.com:o/child.git"
        ),
        "o/child/contents/.gitmodules": [],
        "o/child/commits": [{"sha": "b" * 40}],
        "/releases": [],
        "/tags": [{"name": "v0.4.0", "commit": {"sha": "x"}}],
        "/commits": [{"sha": "a" * 40}],
        "o/parent/contents/src": {"type": "submodule", "sha": "b" * 40},
    }
    with patch("rel_status.collector.github_get_json", _fake_get(responses)):
        statuses = collect_statuses("o", "parent", token=None)

    root, child = statuses
    assert root.head_sha == "a" * 40 and root.pointer_sha is None
    assert child.pointer_sha == "b" * 40 and child.head_sha == "b" * 40


def test_pointer_and_head_failures_stay_none_not_errors() -> None:
    responses = {
        "o/parent/contents/.gitmodules": _gitmodules_response(
            "path = src\nurl = git@github.com:o/child.git"
        ),
        "o/child/contents/.gitmodules": [],
        "/releases": [],
        "/tags": [],
        "/commits": "HTTP 500 (Server Error): {}",
        "o/parent/contents/src": "HTTP 404 (Not Found): {}",
    }
    with patch("rel_status.collector.github_get_json", _fake_get(responses)):
        statuses = collect_statuses("o", "parent", token=None)

    assert all(s.error is None for s in statuses), "best-effort fields must not error rows"
    child = statuses[1]
    assert child.pointer_sha is None and child.head_sha is None


def _harmonised_fixtures() -> list[RepoStatus]:
    return [
        RepoStatus(slug="o/parent", path=".", depth=0, tags=["v0.4.0", "v0.2.0"],
                   head_sha="a" * 40),
        RepoStatus(slug="o/child", path="src", depth=1, tags=["v0.4.0"],
                   pointer_sha="b" * 40, head_sha="b" * 40),
    ]


def test_harmonisation_ready_when_all_at_target_and_synced() -> None:
    verdict = harmonisation_report("o/parent", _harmonised_fixtures())
    assert verdict.target == "v0.4.0"
    assert verdict.ready and verdict.blockers == []


def test_harmonisation_blocks_on_tag_mismatch_and_pointer_drift() -> None:
    statuses = _harmonised_fixtures()
    statuses[1].tags = ["v0.2.1"]
    statuses[1].pointer_sha = "c" * 40
    verdict = harmonisation_report("o/parent", statuses, target="v0.4.0")

    assert not verdict.ready
    assert any("v0.2.1 ≠ target v0.4.0" in b for b in verdict.blockers)
    assert any("pointer c" in b for b in verdict.blockers)


def test_harmonisation_unknown_data_blocks_never_false_ready() -> None:
    statuses = _harmonised_fixtures()
    statuses[1].pointer_sha = None  # contents API failed
    verdict = harmonisation_report("o/parent", statuses)

    assert not verdict.ready
    child_row = verdict.rows[1]
    assert child_row.sync is None
    assert any("unknown" in b for b in verdict.blockers)


def test_harmonisation_target_defaults_to_root_latest_tag() -> None:
    statuses = _harmonised_fixtures()
    statuses[0].tags = ["v1.2.3"]
    verdict = harmonisation_report("o/parent", statuses)
    assert verdict.target == "v1.2.3"


def test_render_markdown_harmonisation_section_and_wording() -> None:
    statuses = _harmonised_fixtures()
    statuses.append(
        RepoStatus(
            slug="o/lagging", path="sub2", depth=1, releases=[
                ReleaseInfo(
                    tag_name="v0.2.1", name="old", published_at="2026-12-02T00:00:00Z",
                    prerelease=False, draft=False,
                    html_url="https://github.com/o/lagging/releases/tag/v0.2.1",
                )
            ],
            tags=["v0.4.0"], pointer_sha="d" * 40, head_sha="d" * 40,
        )
    )
    verdict = harmonisation_report("o/parent", statuses)
    md = render_markdown("o/parent", statuses, verdict)

    assert "## Harmonisation" in md
    assert "**Target version:** `v0.4.0`" in md
    assert "ready to release" in md
    assert "Harmonised v0.4.0 — parent release pending" in md


def test_render_markdown_tag_drift_wording_when_behind_target() -> None:
    statuses = _harmonised_fixtures()
    statuses.append(
        RepoStatus(
            slug="o/behind", path="sub3", depth=1, releases=[
                ReleaseInfo(
                    tag_name="v0.2.1", name="old", published_at="2026-12-02T00:00:00Z",
                    prerelease=False, draft=False,
                    html_url="https://github.com/o/behind/releases/tag/v0.2.1",
                )
            ],
            tags=["v0.2.1"], pointer_sha="e" * 40, head_sha="e" * 40,
        )
    )
    verdict = harmonisation_report("o/parent", statuses)
    md = render_markdown("o/parent", statuses, verdict)

    assert "Tag drift (latest v0.2.1 ≠ target v0.4.0)" in md
    assert not verdict.ready


def test_render_markdown_without_verdict_keeps_legacy_wording() -> None:
    md = render_markdown("o/parent", _sample_statuses())
    assert "Harmonisation" not in md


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
