from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_hornero_desktop_and_gtk_theme_ownership_moved_to_hornero_packages():
    assert not (
        ROOT / "home/.chezmoiscripts/linux/run_onchange_before_install-hornero-desktop.sh.tmpl"
    ).exists()
    assert not (ROOT / "home/dot_config/gtk-3.0/settings.ini").exists()
    assert not (ROOT / "home/dot_gtkrc-2.0.tmpl").exists()
    # Personal bookmarks stay in dotfiles.
    assert (ROOT / "home/dot_config/gtk-3.0/bookmarks.tmpl").is_file()


def test_packages_script_excludes_auto_cpufreq_and_hornero_owned_packages():
    packages = (
        ROOT / "home/.chezmoiscripts/linux/run_onchange_before_install-packages.sh.tmpl"
    ).read_text(encoding="utf-8")

    forbidden = (
        "auto-cpufreq",
        "power-profiles-daemon",
        "hyprlock",
        "hypridle",
        "orchis-theme",
        "numix-circle-icon-theme-git",
        "snappy-switcher",
        "pamac-aur",
        "xdg-desktop-portal",
        "xdg-desktop-portal-hyprland",
        "grim",
        "slurp",
        "cliphist",
        "pamixer",
        "playerctl",
        "brightnessctl",
        "upower",
        "pipewire-pulse",
        "gnome-keyring",
        "pacman-contrib",
        "btop",
        "cava",
        "fastfetch",
        "lxqt-config",
    )
    for pkg in forbidden:
        assert f'"{pkg}"' not in packages, f"colliding package still present: {pkg}"

    for personal_pkg in ("copyq", "safeeyes", "reaper", "qpwgraph", "uv", "jq"):
        assert f'"{personal_pkg}"' in packages, f"personal package missing: {personal_pkg}"


def test_e2e_provisioner_uses_arch_cava_without_broad_overwrite():
    script = (ROOT / "playground/e2e/lib/provision.sh").read_text()
    readme = (ROOT / "playground/e2e/README.md").read_text()

    assert "pacman -Qq lib-cava" in script
    assert "sudo pacman -R --noconfirm ${packages}" in script
    assert 'e2e_ssh "sudo pacman -Syu --noconfirm --needed ${PACMAN_PKGS}"' in script
    assert "--overwrite" not in script
    assert "libcava'" not in script
    assert "chaotic.cx" not in script
    assert "chaotic-mirrorlist" not in script
    assert "Chaotic-AUR" not in readme
