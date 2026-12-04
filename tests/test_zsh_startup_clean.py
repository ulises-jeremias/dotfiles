"""Ensure zsh startup files produce zero console output when optional tools are absent."""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ZSH_DIR = ROOT / "home/dot_zsh/config.d"
ZSHRC = ROOT / "home/dot_zshrc"
PATHS_ZSH = ZSH_DIR / "paths.zsh"
P10K_ZSH = ZSH_DIR / "p10k.zsh"


def _require_zsh() -> str:
    zsh = shutil.which("zsh")
    if not zsh:
        pytest.skip("zsh is not installed")
    return zsh


def test_zsh_config_files_pass_syntax_check() -> None:
    zsh = _require_zsh()
    files = [ZSHRC, *sorted(ZSH_DIR.glob("*.zsh"))]
    for path in files:
        result = subprocess.run(
            [zsh, "-n", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, f"{path} failed zsh -n: {result.stderr}"


def test_paths_zsh_is_silent_when_optional_tools_are_missing(tmp_path: Path) -> None:
    zsh = _require_zsh()
    env = {
        "HOME": str(tmp_path),
        "PATH": "",
        "TERM": "dumb",
    }
    result = subprocess.run(
        [zsh, "--no-rcs", "-c", f'source "{PATHS_ZSH}"'],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == "", f"unexpected stdout: {result.stdout!r}"
    assert result.stderr == "", f"unexpected stderr: {result.stderr!r}"


def test_paths_zsh_adds_go_and_fnm_without_empty_segments(tmp_path: Path) -> None:
    zsh = _require_zsh()
    local_bin = tmp_path / ".local/bin"
    local_bin.mkdir(parents=True)
    fnm_dir = tmp_path / ".fnm"
    fnm_dir.mkdir(parents=True)
    go_path = tmp_path / "go"

    fake_go = local_bin / "go"
    fake_go.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "env" ] && [ "$2" = "GOBIN" ]; then exit 0; fi\n'
        f'if [ "$1" = "env" ] && [ "$2" = "GOPATH" ]; then printf "%s\\n" "{go_path}"; fi\n',
        encoding="utf-8",
    )
    fake_go.chmod(fake_go.stat().st_mode | stat.S_IXUSR)

    fake_fnm = fnm_dir / "fnm"
    fake_fnm.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "env" ]; then printf "export FNM_INIT_OK=1\\n"; fi\n',
        encoding="utf-8",
    )
    fake_fnm.chmod(fake_fnm.stat().st_mode | stat.S_IXUSR)

    env = {
        "HOME": str(tmp_path),
        "PATH": "/usr/bin:/bin",
        "TERM": "dumb",
    }
    result = subprocess.run(
        [
            zsh,
            "--no-rcs",
            "-c",
            f'source "{PATHS_ZSH}" && printf "%s\\n%s\\n" "$PATH" "$FNM_INIT_OK"',
        ],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == "", f"unexpected stderr: {result.stderr!r}"
    lines = result.stdout.splitlines()
    assert len(lines) == 2
    path_entries = lines[0].split(os.pathsep)
    assert "" not in path_entries, f"empty segment in PATH: {lines[0]!r}"
    assert str(local_bin) in path_entries
    assert str(fnm_dir) in path_entries
    assert str(go_path / "bin") in path_entries
    assert lines[1] == "1"


def test_p10k_theme_source_is_guarded() -> None:
    content = P10K_ZSH.read_text(encoding="utf-8")
    assert "[[ -r /usr/share/zsh-theme-powerlevel10k/powerlevel10k.zsh-theme ]]" in content


def test_zshrc_loads_paths_before_other_config_d_files() -> None:
    content = ZSHRC.read_text(encoding="utf-8")
    paths_line = 'source "$HOME/.zsh/config.d/paths.zsh"'
    loop_line = "for config_file ($HOME/.zsh/config.d/*.zsh(N)); do"
    assert paths_line in content
    assert loop_line in content
    assert content.index(paths_line) < content.index(loop_line)
    assert '[[ "$config_file" == "$HOME/.zsh/config.d/paths.zsh" ]] && continue' in content
