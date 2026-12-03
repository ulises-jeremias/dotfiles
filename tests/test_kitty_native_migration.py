#!/usr/bin/env python3
"""Kitty ownership lives in HorneroOS/config; retired dotfiles migration script is removed."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REMOVE = ROOT / "home/.chezmoiremove"


def test_retired_kitty_script_and_config_are_removed_from_dotfiles() -> None:
    assert not (
        ROOT / "home/.chezmoiscripts/linux/run_after_remove-retired-kitty.sh.tmpl"
    ).exists()
    assert not (
        ROOT / "home/.chezmoiscripts/linux/run_onchange_before_install-kitty.sh.tmpl"
    ).exists()
    assert not (ROOT / "home/dot_config/kitty").exists()

    entries = [
        line.strip()
        for line in REMOVE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    assert not any("kitty" in entry for entry in entries), (
        "kitty must not be a persistent .chezmoiremove entry"
    )


def main() -> None:
    test_retired_kitty_script_and_config_are_removed_from_dotfiles()
    print("kitty deduplication contract OK")


if __name__ == "__main__":
    main()
