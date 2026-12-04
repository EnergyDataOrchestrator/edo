"""CLI entry points for rel-status (card TOOL-001).

``rel-status collect <repo>`` — non-interactive collection → REL_STATUS.md.
``rel-status release`` — create the parent release via gh (TOOL-004).
``rel-status tui`` — the Textual app (same machinery, interactive).
``rel-status-tui`` — deprecated alias for ``rel-status tui``.
"""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .app import RelStatusApp
from .collector import collect_statuses, parse_github_slug, render_markdown, resolve_token
from .collector import harmonisation_report
from .release import run_release


def run_collect(args: argparse.Namespace) -> int:
    parsed = parse_github_slug(args.repo)
    if not parsed:
        print(f"Error: Could not parse GitHub repository from '{args.repo}'.", file=sys.stderr)
        return 1

    owner, repo = parsed
    statuses = collect_statuses(
        owner=owner,
        repo=repo,
        token=resolve_token(args.token),
        recursive=not args.non_recursive,
        include_drafts=args.include_drafts,
        exclude=set(args.exclude),
    )

    verdict = harmonisation_report(f"{owner}/{repo}", statuses, args.target)
    markdown = render_markdown(f"{owner}/{repo}", statuses, verdict)
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(markdown)

    state = "ready to release" if verdict.ready else "NOT ready to release"
    print(
        f"Wrote {args.output} ({len(statuses)} repository/repositories inspected). "
        f"Harmonisation target {verdict.target or '(none)'}: {state}."
    )
    if not verdict.ready:
        for blocker in verdict.blockers:
            print(f"  - {blocker}")
    return 0


def run_release_cli(args: argparse.Namespace) -> int:
    result = run_release(
        repo=args.repo,
        target=args.target,
        token=resolve_token(args.token),
        exclude=set(args.exclude),
        dry_run=args.dry_run,
    )
    print(result.message)
    return 0 if result.ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="rel-status",
        description="Fetch releases for a GitHub repository and its submodules and write REL_STATUS.md.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    collect = sub.add_parser("collect", help="Collect release status and write REL_STATUS.md")
    collect.add_argument(
        "repo",
        nargs="?",
        default="EnergyDataOrchestrator/edo",
        help="GitHub repository URL or 'owner/repo' (default: EnergyDataOrchestrator/edo)",
    )
    collect.add_argument(
        "-o",
        "--output",
        default="REL_STATUS.md",
        help="Output Markdown file path (default: REL_STATUS.md)",
    )
    collect.add_argument(
        "--non-recursive",
        action="store_true",
        help="Only check direct submodules rather than nested submodules",
    )
    collect.add_argument(
        "--include-drafts",
        action="store_true",
        help="Include draft releases (requires authentication with repo access)",
    )
    collect.add_argument(
        "--exclude",
        action="append",
        metavar="SLUG_OR_PATH",
        default=[],
        help="Skip a repo by 'owner/repo' slug or submodule path (repeatable, case-insensitive)",
    )
    collect.add_argument(
        "--target",
        default=None,
        metavar="VX.Y.Z",
        help="Harmonisation target version (default: the root repo's latest tag)",
    )
    collect.add_argument(
        "--token",
        default=None,
        help="GitHub personal access token (defaults to GITHUB_TOKEN or GH_TOKEN env var)",
    )
    collect.set_defaults(func=run_collect)

    release = sub.add_parser(
        "release",
        help="Create the parent release via gh once the train is harmonised (TOOL-004)",
    )
    release.add_argument(
        "repo",
        nargs="?",
        default="EnergyDataOrchestrator/edo",
        help="GitHub repository URL or 'owner/repo' (default: EnergyDataOrchestrator/edo)",
    )
    release.add_argument(
        "--target",
        default=None,
        metavar="VX.Y.Z",
        help="Release version (default: the root repo's latest tag)",
    )
    release.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the exact gh command and notes without creating the release",
    )
    release.add_argument(
        "--exclude",
        action="append",
        metavar="SLUG_OR_PATH",
        default=[],
        help="Skip a repo by 'owner/repo' slug or submodule path (repeatable, case-insensitive)",
    )
    release.add_argument(
        "--token",
        default=None,
        help="GitHub personal access token (defaults to GITHUB_TOKEN or GH_TOKEN env var)",
    )
    release.set_defaults(func=run_release_cli)

    tui_parser = sub.add_parser(
        "tui",
        help="Launch the interactive Textual app (replaces the legacy `rel-status-tui` command)",
    )
    tui_parser.set_defaults(func=lambda _args: run_tui())

    args = parser.parse_args(argv)
    return args.func(args)


def run_tui() -> int:
    """Launch the Textual app (``rel-status tui``)."""
    app = RelStatusApp()
    app.run()
    return 0


def tui(argv: list[str] | None = None) -> int:
    """Entry point for the deprecated ``rel-status-tui`` alias."""
    return run_tui()


if __name__ == "__main__":
    raise SystemExit(main())
