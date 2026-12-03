"""Ghostty seeding is owned by HorneroOS/config seed-user.sh, not dotfiles."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_ghostty_seeding_is_not_duplicated_in_dotfiles():
    assert not (ROOT / "scripts/seed-ghostty-config.sh").exists()
    assert not (
        ROOT / "home/.chezmoiscripts/linux/run_after_seed-ghostty-config.sh.tmpl"
    ).exists()
    assert not (ROOT / "home/dot_config/ghostty").exists()
