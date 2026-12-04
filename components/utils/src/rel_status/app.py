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
from textual.screen import ModalScreen
from textual.widgets import Button, DataTable, Footer, Header, Input, Static

from .collector import RepoStatus, collect_statuses, harmonisation_report, latest_tag, render_markdown, resolve_token
from .release import ReleaseResult, run_release

CollectFn = Callable[..., list[RepoStatus]]
ReleaseFn = Callable[..., "ReleaseResult"]


class ConfirmReleaseScreen(ModalScreen[bool]):
    """Guard before the real `gh release create` (TOOL-004)."""

    CSS = """
    ConfirmReleaseScreen { align: center middle; }
    #confirm-box { width: 60; height: auto; border: solid $accent; padding: 1 2; }
    #confirm-buttons { height: auto; align: center middle; }
    """

    def __init__(self, root_slug: str, target: str) -> None:
        super().__init__()
        self._root_slug = root_slug
        self._target = target

    def compose(self) -> ComposeResult:
        with Vertical(id="confirm-box"):
            yield Static(
                f"Create release {self._target} on {self._root_slug} via gh?",
                id="confirm-text",
            )
            with Horizontal(id="confirm-buttons"):
                yield Button("Create", id="confirm-yes", variant="error")
                yield Button("Cancel", id="confirm-no", variant="default")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "confirm-yes":
            self.dismiss(True)
        else:
            self.dismiss(False)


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
        Binding("h", "harmonisation", "Harmonisation"),
        Binding("g", "release", "Release (gh)"),
        Binding("w", "write_report", "Write REL_STATUS.md"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(
        self,
        collect_fn: CollectFn | None = None,
        token: str | None = None,
        release_fn: ReleaseFn | None = None,
    ) -> None:
        super().__init__()
        self._collect_fn: CollectFn = collect_fn or collect_statuses
        self._release_fn: ReleaseFn = release_fn or run_release
        self._token = token if token is not None else resolve_token()
        self._statuses: list[RepoStatus] = []
        self._root_slug: str | None = None
        self._verdict = None  # Harmonisation | None
        self._status_message = "Ready."

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal(id="repo-row"):
            yield Input(value="EnergyDataOrchestrator/edo", placeholder="owner/repo or https://github.com/org/repo", id="repo-input")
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
        table.add_columns("Role / Path", "Repository", "Latest Tag", "Latest", "Published", "Total", "Status")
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
        verdict = harmonisation_report(f"{owner}/{repo}", statuses)
        self.call_from_thread(self._apply_statuses, f"{owner}/{repo}", statuses, verdict)

    def _set_status(self, message: str) -> None:
        self._status_message = message
        self.query_one("#status-bar", Static).update(message)

    def _apply_statuses(
        self, root_slug: str, statuses: list[RepoStatus], verdict=None
    ) -> None:
        self._statuses = statuses
        self._root_slug = root_slug
        self._verdict = verdict
        table = self.query_one("#status-table", DataTable)
        table.clear()
        for item in statuses:
            role = "Root" if item.depth == 0 else f"Submodule ({item.path})"
            tag_col = latest_tag(item.tags) or "—"
            if item.error:
                latest, published, status = "—", "—", f"Error: {item.error.splitlines()[0]}"
            elif not item.releases and not item.tags:
                latest, published, status = "None", "—", "No releases"
            elif not item.releases:
                latest, published, status = "—", "—", "Tag only (no release)"
            else:
                latest_rel = item.releases[0]
                latest = latest_rel.tag_name + (" (pre)" if latest_rel.prerelease else "")
                published = latest_rel.published_at[:10]
                current_tag = latest_tag(item.tags)
                if verdict is not None and verdict.target and current_tag != verdict.target:
                    status = f"Tag drift (latest {current_tag} ≠ target {verdict.target})"
                elif current_tag == latest_rel.tag_name:
                    status = "OK"
                elif verdict is not None and verdict.target:
                    status = f"Harmonised {verdict.target} — parent release pending"
                else:
                    status = "Tag ahead of release"
            table.add_row(role, item.slug, tag_col, latest, published, str(len(item.releases)), status)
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
        tag_note = f" — {len(item.tags)} tags, latest {latest_tag(item.tags)}" if item.tags else ""
        detail_title.update(f"Releases — {item.slug} ({item.path}){tag_note}")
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

    # --- harmonisation view + release action (TOOL-004) --------------------

    def action_harmonisation(self) -> None:
        if not self._statuses:
            self._set_status("Nothing collected yet — run a collection first (r).")
            return
        self._render_harmonisation(self._verdict)

    def _render_harmonisation(self, verdict) -> None:
        detail_title = self.query_one("#detail-title", Static)
        detail = self.query_one("#detail-table", DataTable)
        detail.clear(columns=True)
        detail.add_columns("Repository", "Latest Tag", "Harmonised", "Pointer", "HEAD", "Sync")
        if verdict is None:
            detail_title.update("Harmonisation — no verdict available")
            return
        target = verdict.target or "(none)"
        state = "READY" if verdict.ready else "BLOCKED"
        detail_title.update(f"Harmonisation — target {target} [{state}]")
        for row in verdict.rows:
            tag_cell = row.latest_tag or "—"
            harm_cell = {True: "yes", False: "no", None: "unknown"}[row.harmonised]
            sync_cell = {True: "yes", False: "no", None: "unknown"}[row.sync]
            pointer_cell = row.pointer_sha[:7] if row.pointer_sha else "—"
            head_cell = row.head_sha[:7] if row.head_sha else "—"
            detail.add_row(row.slug, tag_cell, harm_cell, pointer_cell, head_cell, sync_cell)
        if not verdict.ready:
            self._set_status("Not ready: " + "; ".join(verdict.blockers))
        else:
            self._set_status(f"Harmonised at {target} — press g to release (dry-run preview first).")

    def action_release(self) -> None:
        if not self._statuses or not self._root_slug:
            self._set_status("Nothing collected yet — run a collection first (r).")
            return
        if self._verdict is None or not self._verdict.ready or not self._verdict.target:
            blockers = "; ".join(self._verdict.blockers) if self._verdict else "no verdict — collect first (r)"
            self._set_status(f"Release blocked: {blockers}")
            return
        # guarded: dry-run preview first, then a modal confirmation for the real run
        result = self._release_fn(
            repo=self._root_slug,
            target=self._verdict.target,
            token=self._token,
            dry_run=True,
        )
        self._set_status(result.message)
        self.notify(result.message, title="rel-status release (dry run)")
        self.app.push_screen(
            ConfirmReleaseScreen(self._root_slug, self._verdict.target),
            callback=self._on_release_confirmed,
        )

    def _on_release_confirmed(self, confirmed: bool | None) -> None:
        if confirmed:
            self.do_real_release()
        else:
            self._set_status("Release cancelled.")

    def do_real_release(self) -> None:
        assert self._verdict is not None and self._verdict.target is not None
        result = self._release_fn(
            repo=self._root_slug,
            target=self._verdict.target,
            token=self._token,
            dry_run=False,
        )
        self._set_status(result.message)
        self.notify(result.message, title="rel-status release")

    # --- report writing ---------------------------------------------------

    def action_write_report(self) -> None:
        if not self._statuses or not self._root_slug:
            self._set_status("Nothing collected yet — run a collection first (r).")
            return
        target = Path("REL_STATUS.md")
        target.write_text(render_markdown(self._root_slug, self._statuses), encoding="utf-8")
        self._set_status(f"Wrote {target.resolve()} ({len(self._statuses)} repositories).")
        self.notify(f"REL_STATUS.md written ({len(self._statuses)} repositories).", title="rel-status")
