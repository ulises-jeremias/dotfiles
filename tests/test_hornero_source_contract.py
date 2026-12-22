from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def test_hornero_owns_configs_assets_launchers_and_fonts_not_dotfiles():
    removed_paths = (
        "home/dot_config/btop",
        "home/dot_config/cava",
        "home/dot_config/fastfetch",
        "home/dot_config/fontconfig",
        "home/dot_config/handlr",
        "home/dot_config/gtk-3.0/settings.ini",
        "home/dot_gtkrc-2.0.tmpl",
        "home/dot_config/Thunar",
        "home/dot_config/lxqt",
        "home/dot_Xresources",
        "home/executable_dot_xprofile",
        "home/executable_dot_xinitrc",
        "home/dot_local/bin/remove_horneroctl",
        "home/dot_local/share/fonts",
        "home/dot_local/share/hornero/wallpapers/README.md",
        "home/dot_local/share/applications",
        "home/dot_config/veasel/tui-theme",
        "home/dot_config/copyq/copyq.conf.tmpl",
        "home/dot_config/autostart/thunar-daemon.desktop",
        "home/dot_config/systemd/user/veasel-serve.service.d/path.conf.tmpl",
        "home/dot_config/private_credentials/private_weather_api_key.tmpl",
        "home/dot_config/private_credentials/private_openai_api_key_for_dotfiles.tmpl",
        "home/dot_config/yazi/yazi.toml",
        "home/dot_config/yazi/keymap.toml",
        "home/dot_config/yazi/theme.toml",
        "home/dot_config/yazi/init.lua",
        "home/.chezmoiscripts/run_after_install-yazi-preview-helper.sh.tmpl",
        "home/dot_local/share/chezmoi-system/hooks/pipx-reinstall.hook",
        "home/dot_local/share/chezmoi-system/hooks/uv-tools-reinstall.hook",
        "home/.chezmoiscripts/linux/run_onchange_before_install-001-pacman-hooks.sh.tmpl",
    )
    for rel in removed_paths:
        assert not (ROOT / rel).exists(), f"Hornero-owned path still exists: {rel}"

    assert not (ROOT / ("home/dot_local/share/" + "dots")).exists()
    assert not (ROOT / ("home/dot_local/lib/" + "dots")).exists()
    assert not (ROOT / "home/dot_local/lib/hornero/switcher-theme.sh").exists()
    assert not list((ROOT / "home").glob("dot_local/share/applications/hornero-*.desktop"))


def test_personal_and_minimal_hornero_user_hooks_are_preserved():
    preserved_paths = (
        "home/dot_config/hornero/profile-bundles/guitarra-discord-llamada.json.tmpl",
        "home/.chezmoiscripts/linux/run_onchange_after_import-hornero-profiles.sh.tmpl",
        "home/dot_config/gtk-3.0/bookmarks.tmpl",
        "home/dot_config/REAPER",
        "home/dot_config/qpwgraph",
        "home/dot_config/pipewire/pipewire.conf.d/10-guitar-lesson.conf",
        "home/dot_config/pipewire/pipewire.conf.d/60-reaper-music-studio.conf",
        "home/dot_config/pipewire/pipewire.conf.d/65-browser-backing.conf",
        "home/dot_config/pipewire/jack.conf.d/60-reaper-low-latency.conf",
        "home/dot_config/guitar-lesson/README.md",
        "home/dot_zshrc",
        "home/dot_p10k.zsh",
        "home/dot_config/tmux/tmux.conf",
        "home/dot_config/git/config.tmpl",
        "home/private_dot_ssh/executable_config",
        "home/dot_config/sss/config.toml",
        "home/dot_config/autostart/safeeyes.desktop",
    )
    for rel in preserved_paths:
        assert (ROOT / rel).exists(), f"Personal/user-hook path missing: {rel}"


def test_managed_source_has_no_retired_runtime_names_or_overrides():
    retired = (
        ".local/share/" + "dots",
        ".local/lib/" + "dots",
        ".cache/" + "dots",
        "config " + "migrate",
    )
    files = [
        *(ROOT / "home").rglob("*"),
        ROOT / "README.md",
        ROOT / "AGENTS.md",
        ROOT / "CONTRIBUTING.md",
    ]
    text_suffixes = {
        ".sh", ".tmpl", ".conf", ".json", ".toml", ".yaml", ".yml",
        ".md", ".ini", ".py", ".zsh", ".txt", ".scm", ".css",
    }
    sources = [
        path for path in files
        if path.is_file() and ".git" not in path.parts
        and (path.suffix in text_suffixes or path.name in {"README", "AGENTS.md", "CONTRIBUTING.md"})
    ]

    for path in sources:
        content = path.read_text(errors="ignore")
        for token in retired:
            assert token not in content, f"retired runtime marker {token!r} in {path.relative_to(ROOT)}"


def test_personal_dots_scripts_are_allowed():
    bin_dir = ROOT / "home/dot_local/bin"
    assert (bin_dir / "executable_dots-guitar-lesson").is_file()


def test_theme_helpers_are_not_duplicated_in_personal_source():
    bin_dir = ROOT / "home/dot_local/bin"
    assert not list(bin_dir.glob("*settings*shim*"))
    assert not list(bin_dir.glob("*switcher*shim*"))


def test_kitty_defaults_are_owned_by_the_hornero_config_package():
    assert not (ROOT / "home/dot_config/kitty").exists()


def test_selected_terminal_association_is_not_overwritten_by_dotfiles():
    assert not (ROOT / "home/dot_config/xfce4/helpers.rc").exists()
    ignore = (ROOT / "home/.chezmoiignore.tmpl").read_text()
    assert ".config/xfce4/helpers.rc" in ignore


def test_horneroctl_is_canonical_owner_of_hermes_base_files():
    assert not (ROOT / "home/dot_config/systemd/user/hornero-hermes.service").exists()
    assert not (ROOT / "home/dot_hermes/skills/hornero/SKILL.md").exists()
    ownership = (ROOT / "docs/Hermes-Ownership.md").read_text()
    for command in (
        "horneroctl assistant setup --adopt-dotfiles --dry-run",
        "horneroctl assistant setup --adopt-dotfiles --yes",
        "horneroctl assistant setup --remove",
    ):
        assert command in ownership
    assert "chezmoi forget" in ownership
    assert "chezmoi destroy" in ownership
    assert "service.d/10-dotfiles.conf" in ownership
    assert "skills/hornero-local/SKILL.md" in ownership
    managed_patterns = re.findall(r"chezmoi managed \| rg -q '([^']+)'", ownership)
    assert len(managed_patterns) == 3
    assert re.search(managed_patterns[0], "~/.config/systemd/user/hornero-hermes.service")
    assert not re.search(
        managed_patterns[0],
        "~/.config/systemd/user/hornero-hermes.service.d/10-dotfiles.conf",
    )
    assert re.search(managed_patterns[1], "~/.hermes/skills/hornero/SKILL.md")
    assert not re.search(
        managed_patterns[1], "~/.hermes/skills/hornero-local/SKILL.md"
    )


def test_hyprland_factory_is_owned_by_hornero_config_not_dotfiles():
    hypr = ROOT / "home/dot_config/hypr"
    assert not (hypr / "hyprland.lua").exists()
    assert not (hypr / "hypridle.conf").exists()
    assert not (hypr / "hyprlock.conf").exists()
    assert not (hypr / "hyprland.lua.d/monitors-user.lua").exists()
    assert not (hypr / "hyprland.lua.d/keybindings-user.lua").exists()


def test_hornero_runtime_comes_from_aur_packages_not_dotfiles_installers():
    scripts = ROOT / "home/.chezmoiscripts/linux"
    assert not (ROOT / "home/dot_local/bin/executable_horneroctl").exists()
    assert not (scripts / "run_onchange_before_install-hornero-desktop.sh.tmpl").exists()
    assert not (scripts / "run_onchange_before_install-horneroctl.sh.tmpl").exists()
    assert not (scripts / "run_onchange_before_install-quickshell.sh.tmpl").exists()
    assert not (scripts / "run_before_install-hornero-shell.sh.tmpl").exists()
    assert not (scripts / "run_onchange_after_build-quickshell-plugin.sh.tmpl").exists()
    assert not (ROOT / "home/dot_local/bin/remove_horneroctl").exists()

    for script in (
        ROOT / "playground/e2e/lib/env.sh",
        ROOT / "home/executable_dot_profile",
    ):
        content = script.read_text()
        assert ".local/lib/quickshell" not in content
        assert "QS_PLUGIN_PATH" not in content

    assert "QS_CONFIG_PATH=/etc/xdg/quickshell/hornero/shell.qml" in (
        ROOT / "playground/e2e/lib/env.sh"
    ).read_text()
