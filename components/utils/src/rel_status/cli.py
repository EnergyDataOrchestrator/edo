"""CLI entry points for rel-status (card TOOL-001).

``rel-status collect <repo>`` — non-interactive collection → REL_STATUS.md.
``rel-status-tui`` — the Textual app (same machinery, interactive).
"""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .app import RelStatusApp
from .collector import collect_statuses, parse_github_slug, render_markdown, resolve_token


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

    markdown = render_markdown(f"{owner}/{repo}", statuses)
    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(markdown)

    print(f"Wrote {args.output} ({len(statuses)} repository/repositories inspected).")
    return 0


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
        help="GitHub repository URL or 'owner/repo' (e.g., https://github.com/org/repo or org/repo)",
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
        "--token",
        default=None,
        help="GitHub personal access token (defaults to GITHUB_TOKEN or GH_TOKEN env var)",
    )
    collect.set_defaults(func=run_collect)

    args = parser.parse_args(argv)
    return args.func(args)


def tui(argv: list[str] | None = None) -> int:
    """Entry point for ``rel-status-tui``."""
    app = RelStatusApp()
    app.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
