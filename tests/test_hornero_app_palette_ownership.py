"""Ensure btop and Cava configs are owned by HorneroOS/config, not dotfiles."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_btop_and_cava_configs_are_not_duplicated_in_dotfiles():
    assert not (ROOT / "home/dot_config/btop").exists()
    assert not (ROOT / "home/dot_config/cava").exists()
