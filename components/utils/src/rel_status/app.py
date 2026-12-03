"""Textual TUI for rel-status (card TOOL-001).

Layout: input row (repo + options) → status table (root + submodules) →
release detail pane for the selected repo → write action with loud
confirmation. The collect function is injectable so headless tests never
touch the network (same pattern as the edo-infra admin TUI's injected
connections, CF2-010-T04-S02).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, DataTable, Footer, Header, Input, Static

from .collector import RepoStatus, collect_statuses, render_markdown, resolve_token

CollectFn = Callable[..., list[RepoStatus]]


class RelStatusApp(App[None]):
    TITLE = "rel-status"
    SUB_TITLE = "GitHub release status — repo + submodules (TOOL-001)"

    CSS = """
    #repo-row { height: 3; }
    #repo-input { width: 1fr; }
    #status-table { height: 45%; }
    #detail-pane { height: 1fr; border-top: solid $accent; padding: 0 1; }
    #detail-title { color: $accent; }
    #status-bar { height: 1; color: $text-muted; }
    """

    BINDINGS = [
        Binding("r", "collect", "Collect"),
        Binding("w", "write_report", "Write REL_STATUS.md"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, collect_fn: CollectFn | None = None, token: str | None = None) -> None:
        super().__init__()
        self._collect_fn: CollectFn = collect_fn or collect_statuses
        self._token = token if token is not None else resolve_token()
        self._statuses: list[RepoStatus] = []
        self._root_slug: str | None = None
        self._status_message = "Ready."

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal(id="repo-row"):
            yield Input(placeholder="owner/repo or https://github.com/org/repo", id="repo-input")
            yield Button("Collect (r)", id="collect-btn", variant="primary")
        yield DataTable(id="status-table")
        with Vertical(id="detail-pane"):
            yield Static("Select a row to inspect its releases", id="detail-title")
            yield DataTable(id="detail-table")
        yield Static("Ready.", id="status-bar")
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#status-table", DataTable)
        table.cursor_type = "row"
        table.add_columns("Role / Path", "Repository", "Latest", "Published", "Total", "Status")
        detail = self.query_one("#detail-table", DataTable)
        detail.cursor_type = "row"
        detail.add_columns("Tag", "Name", "Published", "Type", "Link")

    # --- collection -------------------------------------------------------

    def action_collect(self) -> None:
        raw = self.query_one("#repo-input", Input).value.strip()
        self._run_collection(raw, recursive=True, include_drafts=False)

    @work(thread=True, group="collect", exclusive=True)
    def _run_collection(self, raw: str, recursive: bool, include_drafts: bool) -> None:
        from .collector import parse_github_slug

        parsed = parse_github_slug(raw)
        if not parsed:
            self.call_from_thread(self._set_status, f"Cannot parse GitHub repo from '{raw}'.")
            return

        owner, repo = parsed
        self.call_from_thread(self._set_status, f"Collecting {owner}/{repo} …")
        statuses = self._collect_fn(
            owner=owner,
            repo=repo,
            token=self._token,
            recursive=recursive,
            include_drafts=include_drafts,
        )
        self.call_from_thread(self._apply_statuses, f"{owner}/{repo}", statuses)

    def _set_status(self, message: str) -> None:
        self._status_message = message
        self.query_one("#status-bar", Static).update(message)

    def _apply_statuses(self, root_slug: str, statuses: list[RepoStatus]) -> None:
        self._statuses = statuses
        self._root_slug = root_slug
        table = self.query_one("#status-table", DataTable)
        table.clear()
        for item in statuses:
            role = "Root" if item.depth == 0 else f"Submodule ({item.path})"
            if item.error:
                latest, published, status = "—", "—", f"Error: {item.error.splitlines()[0]}"
            elif not item.releases:
                latest, published, status = "None", "—", "No releases"
            else:
                latest_rel = item.releases[0]
                latest = latest_rel.tag_name + (" (pre)" if latest_rel.prerelease else "")
                published = latest_rel.published_at[:10]
                status = "OK"
            table.add_row(role, item.slug, latest, published, str(len(item.releases)), status)
        self._set_status(
            f"Collected {len(statuses)} repositories for {root_slug}. Press w to write REL_STATUS.md."
        )
        self._render_detail(0)

    # --- detail pane ------------------------------------------------------

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        if event.data_table.id == "status-table":
            self._render_detail(event.cursor_row or 0)

    def _render_detail(self, index: int) -> None:
        detail_title = self.query_one("#detail-title", Static)
        detail = self.query_one("#detail-table", DataTable)
        detail.clear()
        if index >= len(self._statuses):
            return
        item = self._statuses[index]
        detail_title.update(f"Releases — {item.slug} ({item.path})")
        if item.error:
            detail_title.update(f"{item.slug}: ERROR — {item.error}")
            return
        for rel in item.releases:
            rel_type = "Release"
            if rel.draft:
                rel_type = "Draft"
            elif rel.prerelease:
                rel_type = "Pre-release"
            published = rel.published_at[:19].replace("T", " ")
            detail.add_row(rel.tag_name, rel.name, published, rel_type, rel.html_url)

    # --- report writing ---------------------------------------------------

    def action_write_report(self) -> None:
        if not self._statuses or not self._root_slug:
            self._set_status("Nothing collected yet — run a collection first (r).")
            return
        target = Path("REL_STATUS.md")
        target.write_text(render_markdown(self._root_slug, self._statuses), encoding="utf-8")
        self._set_status(f"Wrote {target.resolve()} ({len(self._statuses)} repositories).")
        self.notify(f"REL_STATUS.md written ({len(self._statuses)} repositories).", title="rel-status")
