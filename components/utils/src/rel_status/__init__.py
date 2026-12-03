"""rel-status — GitHub release status for a repository and its submodules (card TOOL-001)."""

from .collector import (
    ReleaseInfo,
    RepoStatus,
    collect_statuses,
    fetch_gitmodules,
    fetch_releases,
    github_get_json,
    parse_gitmodules,
    parse_github_slug,
    render_markdown,
    resolve_token,
)

__all__ = [
    "ReleaseInfo",
    "RepoStatus",
    "collect_statuses",
    "fetch_gitmodules",
    "fetch_releases",
    "github_get_json",
    "parse_gitmodules",
    "parse_github_slug",
    "render_markdown",
    "resolve_token",
]
__version__ = "0.1.0"
