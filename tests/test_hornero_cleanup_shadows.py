"""Verify scripts/cleanup-hornero-shadows.sh and clean template rendering."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLEANUP_SCRIPT = ROOT / "scripts/cleanup-hornero-shadows.sh"


def _seed_fake_home(home: Path, factory_hypr: Path) -> dict[str, Path]:
    # Stale shadows & redundant .bak/.pre-refresh clutter (must be removed on --apply)
    stale = [
        home / ".local/bin/hornero-settings-shim",
        home / ".local/bin/hornero-switcher-shim",
        home / ".local/bin/remove_horneroctl",
        home / ".local/share/applications/hornero-settings.desktop",
        home / ".local/share/applications/hornero-welcome.desktop",
        home / ".config/fastfetch/config.jsonc",
        home / ".config/fastfetch/hornero-emblem.png",
        home / ".config/fastfetch/art/hornero-nest-emblem-original.png",
        home / ".config/btop/btop.conf",
        home / ".config/cava/config",
        home / ".config/fontconfig/fonts.conf",
        home / ".config/handlr/handlr.toml",
        home / ".config/Thunar/accels.scm",
        home / ".config/Thunar/renamerc",
        home / ".config/Thunar/uca.xml",
        home / ".config/lxqt/lxqt.conf",
        home / ".config/lxqt/lxqt-config-input.conf",
        home / ".Xresources",
        home / ".xinitrc",
        home / ".xprofile",
        home / ".local/share/fonts/feather.ttf",
        home / ".local/share/fonts/iosevka-nerd-font.ttf",
        home / ".local/share/hornero/wallpapers/README.md",
        home / ".config/hypr/hypridle.conf",
        home / ".config/hypr/hyprlock.conf",
        home / ".config/hypr/monitors.conf",
        home / ".config/hypr/workspaces.conf",
        home / ".config/hypr/hyprland.lua.pre-refresh",
        home / ".config/hypr/hyprland.lua.bak",
        home / ".config/hypr/hyprland.lua.d/static.lua",
        home / ".config/hypr/hyprland.lua.d/environment.lua",
        home / ".config/hypr/hyprland.lua.d/autostart.lua",
        home / ".config/hornero/shell.json.pre-flagship.bak",
        home / ".config/btop/btop.conf.bak",
        home / ".config/systemd/user/hornero-offline-coordinator.service",
        home / ".config/systemd/user/hornero-p33-build.service",
        home / ".config/systemd/user/hornero-shell-fixed.service",
        home / ".config/systemd/user/colibri-keep-awake.service",
        home / ".config/systemd/user/default.target.wants/colibri-keep-awake.service",
    ]
    for path in stale:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("stale\n", encoding="utf-8")

    # Legacy hyprland.lua (must be refreshed from factory_hypr without .bak clutter)
    hypr_entry = home / ".config/hypr/hyprland.lua"
    hypr_entry.write_text('dofile("legacy.lua")\n', encoding="utf-8")
    factory_hypr.write_text('load_factory()\nload_user()\n', encoding="utf-8")

    # Strictly preserved personal/user files (must survive intact)
    preserved = {
        "skypiea": home / ".local/share/skypiea-backups/snapshot.tar.zst",
        "reaper": home / ".config/REAPER/reaper.ini",
        "qpwgraph": home / ".config/qpwgraph/music-studio.qpwgraph",
        "pipewire": home / ".config/pipewire/pipewire.conf.d/60-reaper-music-studio.conf",
        "guitar": home / ".config/guitar-lesson/README.md",
        "reaper_state": home / ".local/share/reaper-studio/common.sh",
        "qpwgraph_svc": home / ".config/systemd/user/qpwgraph-music-studio.service",
        "keybindings_user": home / ".config/hypr/hyprland.lua.d/keybindings-user.lua",
        "monitors_user": home / ".config/hypr/hyprland.lua.d/monitors-user.lua",
        "window_rules_user": home / ".config/hypr/hyprland.lua.d/window-rules-user.lua",
        "shell_json": home / ".config/hornero/shell.json",
        "profile_bundle": home / ".config/hornero/profile-bundles/guitarra-discord-llamada.json",
        "assistant": home / ".local/state/hornero/assistant-state.json",
        "hermes": home / ".hermes/state.json",
        "ssh": home / ".ssh/config",
        "git": home / ".config/git/config",
        "bookmarks": home / ".config/gtk-3.0/bookmarks",
        "gtk3_settings": home / ".config/gtk-3.0/settings.ini",
        "gtk2_rc": home / ".gtkrc-2.0",
    }
    for key, path in preserved.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"preserved:{key}\n", encoding="utf-8")

    return {"stale": stale, "preserved": preserved, "hypr_entry": hypr_entry}


def test_cleanup_script_dry_run_default_and_apply_preserves_allowlist():
    with tempfile.TemporaryDirectory(prefix="dotfiles-cleanup-shadows-") as tmp:
        base = Path(tmp)
        home = base / "home"
        factory_hypr = base / "factory-hyprland.lua"
        sys_systemd = base / "etc-systemd-system"
        (sys_systemd / "multi-user.target.wants").mkdir(parents=True)
        sys_unit = sys_systemd / "colibri-keep-awake.service"
        sys_unit.write_text("[Unit]\nDescription=keep awake\n", encoding="utf-8")
        sys_wants = sys_systemd / "multi-user.target.wants/colibri-keep-awake.service"
        sys_wants.symlink_to(sys_unit)

        seeded = _seed_fake_home(home, factory_hypr)
        env = dict(
            os.environ,
            HORNERO_HYPR_FACTORY_ENTRYPOINT=str(factory_hypr),
            HORNERO_SYSTEM_SYSTEMD_DIR=str(sys_systemd),
        )

        # 1. Default invocation is dry-run: mutates nothing.
        dry = subprocess.run(
            ["bash", str(CLEANUP_SCRIPT), "--home", str(home)],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )
        assert "Dry-run complete:" in dry.stdout
        for path in seeded["stale"]:
            assert path.exists(), f"dry-run mutated {path}"
        assert sys_unit.exists() and sys_wants.is_symlink()
        assert seeded["hypr_entry"].read_text(encoding="utf-8") == 'dofile("legacy.lua")\n'

        # 2. Explicit --apply cleans shadows and .bak clutter without creating new .bak dirs.
        applied = subprocess.run(
            ["bash", str(CLEANUP_SCRIPT), "--apply", "--home", str(home)],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )
        assert "Cleanup complete:" in applied.stdout
        for path in seeded["stale"]:
            assert not path.exists(), f"--apply left stale shadow: {path}"
        assert not sys_unit.exists() and not sys_wants.exists()
        assert seeded["hypr_entry"].read_text(encoding="utf-8") == "load_factory()\nload_user()\n"

        # No dotfiles-cleanup-bak-* mirror or new .bak files created
        assert not list((home / ".local/state/hornero").glob("dotfiles-cleanup-bak-*"))
        assert not list(home.rglob("*.bak"))
        assert not list(home.rglob("*.pre-refresh"))

        # Preserved allowlist untouched
        for key, path in seeded["preserved"].items():
            assert path.read_text(encoding="utf-8") == f"preserved:{key}\n", key

        # 3. Idempotent re-run reports 0 stale items.
        rerun = subprocess.run(
            ["bash", str(CLEANUP_SCRIPT), "--apply", "--home", str(home)],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )
        assert "0 stale item(s) removed" in rerun.stdout


def test_chezmoi_templates_render_cleanly_without_live_lastpass():
    chezmoi = shutil.which("chezmoi") or str(Path.home() / ".local/bin/chezmoi")
    if not Path(chezmoi).exists():
        return

    with tempfile.TemporaryDirectory(prefix="dotfiles-tmpl-check-") as tmp:
        base = Path(tmp)
        dest = base / "home"
        dest.mkdir()
        cfg = base / "chezmoi.toml"
        cfg.write_text(
            '[data]\n'
            '  personal = true\n'
            '  docker = true\n'
            '  ephemeral = false\n'
            '  headless = false\n'
            '  horneroNative = false\n'
            '  desktop = "hornero"\n'
            '  hostname = "colibri"\n'
            '  osid = "linux-arch"\n'
            '[data.profile.user]\n'
            '  name = "Fixture User"\n'
            '  email = "fixture@example.invalid"\n'
            '[data.gitconfig.user]\n'
            '  name = "Fixture User"\n'
            '  email = "fixture@example.invalid"\n',
            encoding="utf-8",
        )

        # Render packages script and validate zero colliding Hornero packages
        pkg_tmpl = ROOT / "home/.chezmoiscripts/linux/run_onchange_before_install-packages.sh.tmpl"
        rendered_pkg = subprocess.run(
            [
                chezmoi,
                "execute-template",
                "--config",
                str(cfg),
                "--file",
                str(pkg_tmpl),
                "--source",
                str(ROOT),
                "--destination",
                str(dest),
            ],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        assert "auto-cpufreq" not in rendered_pkg
        assert "power-profiles-daemon" not in rendered_pkg
        assert "reaper" in rendered_pkg
        assert "copyq" in rendered_pkg
        assert "safeeyes" in rendered_pkg

        # Render all non-LastPass templates under home/
        for tmpl in sorted((ROOT / "home").rglob("*.tmpl")):
            content = tmpl.read_text(encoding="utf-8")
            if "lastpassRaw" in content:
                continue
            if tmpl.name == ".chezmoi.toml.tmpl":
                subprocess.run(
                    [
                        chezmoi,
                        "execute-template",
                        "--init",
                        "--file",
                        str(tmpl),
                        "--source",
                        str(ROOT),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                continue
            subprocess.run(
                [
                    chezmoi,
                    "execute-template",
                    "--config",
                    str(cfg),
                    "--file",
                    str(tmpl),
                    "--source",
                    str(ROOT),
                    "--destination",
                    str(dest),
                ],
                check=True,
                capture_output=True,
                text=True,
            )


def test_cleanup_skips_hypr_module_removal_when_factory_lacks_load_factory():
    with tempfile.TemporaryDirectory(prefix="dotfiles-cleanup-legacy-") as tmp:
        base = Path(tmp)
        home = base / "home"
        factory_hypr = base / "legacy-factory-hyprland.lua"
        sys_systemd = base / "etc-systemd-system"
        sys_systemd.mkdir(parents=True)

        seeded = _seed_fake_home(home, factory_hypr)
        factory_hypr.write_text('local here = "."\ndofile(here .. "static.lua")\n', encoding="utf-8")
        env = dict(
            os.environ,
            HORNERO_HYPR_FACTORY_ENTRYPOINT=str(factory_hypr),
            HORNERO_SYSTEM_SYSTEMD_DIR=str(sys_systemd),
        )
        res = subprocess.run(
            ["bash", str(CLEANUP_SCRIPT), "--apply", "--home", str(home)],
            check=True,
            capture_output=True,
            text=True,
            env=env,
        )
        assert "SKIP (hyprland.lua.d)" in res.stdout
        assert (home / ".config/hypr/hyprland.lua.d/static.lua").is_file()
        assert (home / ".config/hypr/hyprland.lua.d/autostart.lua").is_file()
        assert seeded["hypr_entry"].read_text(encoding="utf-8") == 'dofile("legacy.lua")\n'

