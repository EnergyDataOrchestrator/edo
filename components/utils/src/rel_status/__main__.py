"""Allow ``python -m rel_status`` to launch the TUI."""

from .cli import tui

if __name__ == "__main__":
    raise SystemExit(tui())
