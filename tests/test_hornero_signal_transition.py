"""Keep the personal source aligned with Hornero Signal ownership boundaries."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HYPR_USER = ROOT / "home/dot_config/hypr/hyprland.lua.d"


def test_hornero_owned_font_fastfetch_and_desktop_installer_are_removed():
    assert not (
        ROOT / "home/.chezmoiscripts/linux/run_onchange_before_install-hornero-desktop.sh.tmpl"
    ).exists()
    assert not (ROOT / "home/dot_config/fontconfig").exists()
    assert not (ROOT / "home/dot_config/fastfetch").exists()
    assert not (ROOT / "home/dot_local/share/fonts").exists()


def test_user_hyprland_overrides_use_only_stable_personal_apis():
    allowed = re.compile(r"\bhl\.(monitor|bind|unbind|dsp\.exec_cmd)\b")
    for path in sorted(HYPR_USER.glob("*-user.lua")):
        for line in path.read_text().splitlines():
            code = line.split("--", 1)[0]
            for api in re.findall(r"\bhl\.[A-Za-z_.]+", code):
                assert allowed.fullmatch(api) or allowed.match(api), (path.name, api)
        assert "layers_hog_keyboard_focus" not in path.read_text()


def test_dot_profile_strips_colliding_hornero_env_vars_and_keeps_personal_paths():
    profile = (ROOT / "home/executable_dot_profile").read_text(encoding="utf-8")

    for forbidden in (
        "QT_QPA_PLATFORMTHEME",
        "GTK_IM_MODULE",
        "QT_IM_MODULE",
        "XMODIFIERS",
    ):
        assert forbidden not in profile, forbidden

    for required in (
        "PASSWORD_STORE_DIR",
        "gnome-keyring-daemon",
        "${HOME}/.local/bin",
        "${HOME}/bin",
        "${HOME}/.pyenv/shims",
    ):
        assert required in profile, required


def test_readme_has_no_retired_material_terminology():
    readme = (ROOT / "README.md").read_text()

    assert "Material Design 3" not in readme
    assert "`dots " not in readme
    assert "home/dot_config/quickshell/LICENSE" not in readme
