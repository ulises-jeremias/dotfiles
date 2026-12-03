"""Verify HorneroOS desktop base ownership moved upstream while personal studio/profile hooks stay."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINUX_SCRIPTS = ROOT / "home/.chezmoiscripts/linux"
GUITAR_ASSETS_SCRIPT = LINUX_SCRIPTS / "run_onchange_after_install-reaper-guitar-assets.sh.tmpl"
PROFILE_IMPORT_SCRIPT = LINUX_SCRIPTS / "run_onchange_after_import-hornero-profiles.sh.tmpl"
PACKAGES_SCRIPT = LINUX_SCRIPTS / "run_onchange_before_install-packages.sh.tmpl"


def test_hornero_desktop_base_and_plugin_setup_are_not_duplicated_in_dotfiles():
    for removed in (
        "run_onchange_after_configure-hornero-desktop-base.sh.tmpl",
        "run_onchange_after_configure-hornero-plugins.sh.tmpl",
        "run_onchange_before_install-studio.sh.tmpl",
        "run_onchange_before_install-hornero-desktop.sh.tmpl",
        "run_onchange_before_install-hyprland.sh.tmpl",
        "run_onchange_before_install-sddm-with-theme.sh.tmpl",
        "run_onchange_before_install-bluetooth.sh.tmpl",
        "run_onchange_before_install-fonts.sh.tmpl",
        "run_onchange_before_install-thunar.sh.tmpl",
        "run_onchange_before_install-xdg.tmpl",
        "run_onchange_before_install-kitty.sh.tmpl",
        "run_onchange_before_install-lutris.sh.tmpl",
        "run_onchange_before_install-000-aaa-chaotic-aur.sh.tmpl",
        "run_onchange_after_hornero-os-identity.sh.tmpl",
    ):
        assert not (LINUX_SCRIPTS / removed).exists(), removed

    assert not (ROOT / "home/dot_config/systemd/user/app-models.slice").exists()
    assert not (ROOT / "home/dot_config/systemd/user/app-agents.slice").exists()
    assert not (ROOT / "home/dot_config/hornero/shell.json").exists()


def test_personal_studio_and_hornero_profile_hooks_are_preserved():
    assets = GUITAR_ASSETS_SCRIPT.read_text(encoding="utf-8")
    assert "reaper-guitar-assets" in assets
    assert '"${helper}" verify' in assets
    assert '"${helper}" install' in assets
    assert "sudo" not in assets

    profiles = PROFILE_IMPORT_SCRIPT.read_text(encoding="utf-8")
    assert "guitarra-discord-llamada.json.tmpl" in profiles
    assert "horneroctl profile import" in profiles

    packages = PACKAGES_SCRIPT.read_text(encoding="utf-8")
    assert "reaper" in packages
    assert "qpwgraph" in packages
    assert "pipewire-jack" in packages
