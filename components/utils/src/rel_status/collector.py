"""Release-status collector — GitHub releases for a repo and its (nested) submodules.

The collection logic is the user-provided script (card TOOL-001, 2026-12-03),
packaged verbatim minus the argparse entry point (which lives in ``cli``).
"""

from __future__ import annotations

import base64
import json
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

GITHUB_API = "https://api.github.com"


@dataclass
class ReleaseInfo:
    tag_name: str
    name: str
    published_at: str
    prerelease: bool
    draft: bool
    html_url: str


@dataclass
class RepoStatus:
    slug: str
    path: str
    depth: int
    releases: list[ReleaseInfo] = field(default_factory=list)
    error: str | None = None


def parse_github_slug(url_or_slug: str) -> tuple[str, str] | None:
    """Extract (owner, repo) from a GitHub URL, SSH remote, or 'owner/repo' string."""
    cleaned = url_or_slug.strip().rstrip("/")
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]

    # Direct owner/repo shorthand
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", cleaned):
        owner, repo = cleaned.split("/", 1)
        return owner, repo

    # SSH format: git@github.com:owner/repo
    ssh_match = re.search(r"github\.com[:/]([^/]+)/([^/]+)$", cleaned)
    if ssh_match:
        return ssh_match.group(1), ssh_match.group(2)

    # HTTPS / HTTP URL (GitHub hosts only — gitlab etc. must not pass as GitHub)
    https_match = re.search(r"https?://(?:www\.)?github\.com/([^/]+)/([^/]+)", cleaned)
    if https_match:
        return https_match.group(1), https_match.group(2)

    return None


def github_get_json(
    endpoint: str, token: str | None, params: dict[str, str] | None = None
) -> tuple[Any, str | None]:
    """Perform a GET request against the GitHub REST API and return (data, error)."""
    url = f"{GITHUB_API}{endpoint}"
    if params:
        query = "&".join(f"{k}={quote(str(v))}" for k, v in params.items())
        url = f"{url}?{query}"

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "rel-status-collector/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = Request(url, headers=headers, method="GET")
    try:
        with urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw), None
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return None, f"HTTP {exc.code} ({exc.reason}): {body[:200]}"
    except URLError as exc:
        return None, f"Network error: {exc.reason}"
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON response: {exc}"


def parse_gitmodules(content: str) -> list[tuple[str, str]]:
    """Parse .gitmodules text and return a list of (submodule_path, submodule_url)."""
    entries: list[tuple[str, str]] = []
    current_path: str | None = None
    current_url: str | None = None

    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", ";")):
            continue

        if stripped.startswith("[submodule "):
            if current_path and current_url:
                entries.append((current_path, current_url))
            current_path = None
            current_url = None
            continue

        if "=" in stripped:
            key, val = [part.strip() for part in stripped.split("=", 1)]
            val = val.strip('"').strip("'")
            if key == "path":
                current_path = val
            elif key == "url":
                current_url = val

    if current_path and current_url:
        entries.append((current_path, current_url))

    return entries


def fetch_gitmodules(
    owner: str, repo: str, token: str | None, ref: str | None = None
) -> list[tuple[str, str]]:
    """Retrieve and parse .gitmodules from a repository if present."""
    params = {"ref": ref} if ref else None
    data, err = github_get_json(f"/repos/{owner}/{repo}/contents/.gitmodules", token, params)
    if err or not isinstance(data, dict):
        return []

    encoding = data.get("encoding")
    encoded_content = data.get("content", "")
    if encoding == "base64" and encoded_content:
        decoded = base64.b64decode(encoded_content).decode("utf-8", errors="replace")
        return parse_gitmodules(decoded)
    return []


def fetch_releases(
    owner: str, repo: str, token: str | None, include_drafts: bool = False
) -> tuple[list[ReleaseInfo], str | None]:
    """Fetch all published releases (with pagination) for a repository."""
    releases: list[ReleaseInfo] = []
    page = 1

    while True:
        data, err = github_get_json(
            f"/repos/{owner}/{repo}/releases",
            token,
            params={"per_page": "100", "page": str(page)},
        )
        if err:
            return releases, err
        if not isinstance(data, list) or not data:
            break

        for item in data:
            is_draft = bool(item.get("draft", False))
            if is_draft and not include_drafts:
                continue
            releases.append(
                ReleaseInfo(
                    tag_name=str(item.get("tag_name", "")),
                    name=str(item.get("name") or item.get("tag_name") or "(untitled)"),
                    published_at=str(item.get("published_at") or item.get("created_at") or "N/A"),
                    prerelease=bool(item.get("prerelease", False)),
                    draft=is_draft,
                    html_url=str(item.get("html_url", "")),
                )
            )

        if len(data) < 100:
            break
        page += 1

    return releases, None


def collect_statuses(
    owner: str,
    repo: str,
    token: str | None,
    path: str = ".",
    depth: int = 0,
    recursive: bool = True,
    include_drafts: bool = False,
    visited: set[str] | None = None,
    exclude: set[str] | None = None,
) -> list[RepoStatus]:
    """Recursively collect release statuses for a repository and its submodules.

    Deviation from the provided script (card TOOL-001): the ``visited`` check runs
    *before* the releases fetch, so a repeated repo (diamond dependency, loop)
    emits no duplicate row and its releases are not fetched twice.

    ``exclude`` (card TOOL-002) skips repos whose slug or path matches one of the
    entries (case-insensitive); excluded entries are returned as error rows with a
    dedicated message so the report shows them as excluded, not silently dropped.
    """
    if visited is None:
        visited = set()
    if exclude is None:
        exclude = set()
    exclude_lower = {entry.lower() for entry in exclude}

    slug = f"{owner}/{repo}".lower()
    if slug in visited:
        return []
    if path.lower() in exclude_lower or slug in exclude_lower:
        return [
            RepoStatus(
                slug=f"{owner}/{repo}",
                path=path,
                depth=depth,
                releases=[],
                error=f"excluded by --exclude ({path if path != '.' else slug})",
            )
        ]

    releases, err = fetch_releases(owner, repo, token, include_drafts=include_drafts)
    statuses = [
        RepoStatus(
            slug=f"{owner}/{repo}",
            path=path,
            depth=depth,
            releases=releases,
            error=err,
        )
    ]
    visited.add(slug)

    if recursive:
        submodules = fetch_gitmodules(owner, repo, token)
        for sub_path, sub_url in submodules:
            parsed = parse_github_slug(sub_url)
            if not parsed:
                statuses.append(
                    RepoStatus(
                        slug=sub_url,
                        path=f"{path}/{sub_path}" if path != "." else sub_path,
                        depth=depth + 1,
                        error=f"Unsupported or non-GitHub submodule URL: {sub_url}",
                    )
                )
                continue

            sub_owner, sub_repo = parsed
            combined_path = f"{path}/{sub_path}" if path != "." else sub_path
            if combined_path.lower() in exclude_lower or f"{sub_owner}/{sub_repo}".lower() in exclude_lower:
                statuses.append(
                    RepoStatus(
                        slug=f"{sub_owner}/{sub_repo}",
                        path=combined_path,
                        depth=depth + 1,
                        releases=[],
                        error=f"excluded by --exclude ({combined_path})",
                    )
                )
                continue

            statuses.extend(
                collect_statuses(
                    owner=sub_owner,
                    repo=sub_repo,
                    token=token,
                    path=combined_path,
                    depth=depth + 1,
                    recursive=True,
                    include_drafts=include_drafts,
                    visited=visited,
                    exclude=exclude,
                )
            )

    return statuses


def render_markdown(root_slug: str, statuses: list[RepoStatus]) -> str:
    """Render collected repository and submodule release statuses as Markdown."""
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines: list[str] = [
        "# Release Status Report",
        "",
        f"- **Root Repository:** `{root_slug}`",
        f"- **Generated:** {generated_at}",
        f"- **Repositories Checked:** {len(statuses)}",
        "",
        "## Summary",
        "",
        "| Role / Path | Repository | Latest Release | Published | Total Releases | Status |",
        "| --- | --- | --- | --- | ---: | --- |",
    ]

    for item in statuses:
        role = "Root" if item.depth == 0 else f"Submodule (`{item.path}`)"
        repo_link = f"[`{item.slug}`](https://github.com/{item.slug})"
        if item.error:
            lines.append(
                f"| {role} | {repo_link} | — | — | 0 | Error: {item.error.splitlines()[0]} |"
            )
        elif not item.releases:
            lines.append(f"| {role} | {repo_link} | None | — | 0 | No releases |")
        else:
            latest = item.releases[0]
            pub_date = latest.published_at[:10]
            tag_label = f"`{latest.tag_name}`" + (" *(pre)*" if latest.prerelease else "")
            lines.append(
                f"| {role} | {repo_link} | {tag_label} | {pub_date} | {len(item.releases)} | OK |"
            )

    lines.extend(["", "## Detailed Releases", ""])

    for item in statuses:
        heading_prefix = "Root Repository" if item.depth == 0 else f"Submodule: `{item.path}`"
        lines.append(f"### {heading_prefix} — `{item.slug}`")
        lines.append("")

        if item.error:
            lines.append(f"> **Error:** {item.error}")
            lines.append("")
            continue

        if not item.releases:
            lines.append("_No releases found._")
            lines.append("")
            continue

        lines.append("| Tag | Name | Published | Type | Link |")
        lines.append("| --- | --- | --- | --- | --- |")
        for rel in item.releases:
            rel_type = []
            if rel.draft:
                rel_type.append("Draft")
            if rel.prerelease:
                rel_type.append("Pre-release")
            if not rel_type:
                rel_type.append("Release")
            pub_display = rel.published_at[:19].replace("T", " ") if rel.published_at != "N/A" else "N/A"
            safe_name = rel.name.replace("|", "\\|")
            lines.append(
                f"| `{rel.tag_name}` | {safe_name} | {pub_display} | {', '.join(rel_type)} | [View]({rel.html_url}) |"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def resolve_token(explicit: str | None = None) -> str | None:
    """Token precedence: explicit argument > GITHUB_TOKEN > GH_TOKEN."""
    return explicit or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
