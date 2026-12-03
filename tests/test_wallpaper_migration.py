"""HorneroOS/config owns product wallpapers; dotfiles removes legacy README and link script."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_hornero_wallpaper_assets_and_link_script_are_removed_from_dotfiles():
    assert not (
        ROOT / "home/.chezmoiscripts/linux/run_onchange_after_link-wallpapers.sh.tmpl"
    ).exists()
    assert not (ROOT / "home/dot_local/share/hornero/wallpapers/README.md").exists()
    assert ".local/share/hornero/wallpapers/README.md" in (
        ROOT / "home/.chezmoiremove"
    ).read_text(encoding="utf-8")
