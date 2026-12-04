"""Release-from-tool: create the parent release once the train is harmonised.

The release action shells out to ``gh release create`` — gh is the auth
boundary, rel-status never touches tokens itself (card TOOL-004). Gating is
strict: no release unless ``harmonisation_report`` says ready.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass

from .collector import (
    Harmonisation,
    RepoStatus,
    collect_statuses,
    harmonisation_report,
    parse_github_slug,
)

RELEASE_KIND = "release"


@dataclass
class ReleaseResult:
    ok: bool
    target: str | None
    message: str
    command: list[str] | None = None  # the exact gh invocation (dry-run/preview)
    harmonisation: Harmonisation | None = None


def release_notes(root_slug: str, harmonisation: Harmonisation, statuses: list[RepoStatus]) -> str:
    """Train summary used as the gh release notes body."""
    excluded = [s for s in statuses if s.error and s.error.startswith("excluded by --exclude")]
    lines = [
        f"Release train cut for `{root_slug}` at `{harmonisation.target}`.",
        "",
        "Harmonised submodules (tagged "
        f"`{harmonisation.target}`, releases live on the parent only):",
    ]
    lines.extend(f"- `{row.slug}` ({row.path})" for row in harmonisation.rows if row.depth > 0)
    if excluded:
        lines.append("")
        lines.append("Excluded from the train: " + ", ".join(f"`{s.slug}`" for s in excluded))
    return "\n".join(lines)


def build_gh_command(root_slug: str, target: str, notes: str) -> list[str]:
    return [
        "gh", "release", "create", target,
        "--verify-tag",
        "--title", f"{target} — {root_slug}",
        "--notes", notes,
    ]


def run_release(
    repo: str,
    target: str | None = None,
    token: str | None = None,
    exclude: set[str] | None = None,
    dry_run: bool = False,
    include_drafts: bool = False,
) -> ReleaseResult:
    """Collect → verdict → (dry-run?) create the parent release via gh.

    Refuses (ok=False) with the blocker list unless the train is harmonised.
    ``dry_run`` prints the exact command without executing it.
    """
    parsed = parse_github_slug(repo)
    if not parsed:
        return ReleaseResult(ok=False, target=target, message=f"Cannot parse GitHub repo from '{repo}'.")

    owner, name = parsed
    root_slug = f"{owner}/{name}"
    statuses = collect_statuses(
        owner=owner, repo=name, token=token,
        recursive=True, include_drafts=include_drafts, exclude=exclude or set(),
    )
    verdict = harmonisation_report(root_slug, statuses, target)
    if not verdict.ready or not verdict.target:
        blockers = "\n".join(f"  - {b}" for b in verdict.blockers) or "  - (no blockers listed)"
        return ReleaseResult(
            ok=False, target=verdict.target,
            message=f"Not ready to release {verdict.target or '(no target)'} — blockers:\n{blockers}",
            harmonisation=verdict,
        )

    notes = release_notes(root_slug, verdict, statuses)
    command = build_gh_command(root_slug, verdict.target, notes)
    if dry_run:
        return ReleaseResult(
            ok=True, target=verdict.target,
            message="DRY RUN — command:\n  " + " ".join(command) + "\n\nnotes:\n" + notes,
            command=command,
            harmonisation=verdict,
        )

    proc = subprocess.run(command, check=False)
    if proc.returncode != 0:
        return ReleaseResult(
            ok=False, target=verdict.target,
            message=f"gh release create failed with exit code {proc.returncode}.",
            command=command,
            harmonisation=verdict,
        )
    return ReleaseResult(
        ok=True, target=verdict.target,
        message=f"Release {verdict.target} created on {root_slug}.",
        command=command,
        harmonisation=verdict,
    )
