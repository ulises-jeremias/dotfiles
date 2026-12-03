from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]


def _render_template(rel_path: str, data: dict) -> str:
    chezmoi = shutil.which("chezmoi")
    if not chezmoi:
        pytest.skip("chezmoi not installed")
    import json

    tmpl = (ROOT / rel_path).read_text(encoding="utf-8")
    proc = subprocess.run(
        [chezmoi, "execute-template", "--override-data", json.dumps(data)],
        input=tmpl,
        text=True,
        capture_output=True,
        check=True,
    )
    return proc.stdout


def test_ai_tools_script_respects_personal_desktop_guard():
    rel = "home/.chezmoiscripts/linux/run_onchange_after_install-ai-tools.sh.tmpl"

    personal_arch = _render_template(
        rel,
        {"osid": "linux-arch", "personal": True, "ephemeral": False, "headless": False},
    )
    assert "agent-toolkit-bin" in personal_arch
    assert "claude-code" in personal_arch
    assert "opencode" in personal_arch
    assert "herdr.dev/install.sh" in personal_arch
    assert "agent-toolkit install" in personal_arch

    non_personal = _render_template(
        rel,
        {"osid": "linux-arch", "personal": False, "ephemeral": False, "headless": False},
    )
    assert non_personal.strip() == ""

    ephemeral = _render_template(
        rel,
        {"osid": "linux-arch", "personal": True, "ephemeral": True, "headless": False},
    )
    assert ephemeral.strip() == ""

    headless = _render_template(
        rel,
        {"osid": "linux-arch", "personal": True, "ephemeral": False, "headless": True},
    )
    assert headless.strip() == ""


def test_creative_tools_and_scripts_present_and_clean():
    rel = "home/.chezmoiscripts/linux/run_onchange_after_install-creative-ai-tools.sh.tmpl"
    rendered = _render_template(
        rel,
        {"osid": "linux-arch", "personal": True, "ephemeral": False, "headless": False},
    )
    assert "mcp-kdenlive==0.3.0" in rendered
    assert "faster-whisper==1.2.1" in rendered
    assert "creative-transcribe.py" in rendered

    non_personal = _render_template(
        rel,
        {"osid": "linux-arch", "personal": False, "ephemeral": False, "headless": False},
    )
    assert non_personal.strip() == ""

    for path in (
        ROOT / "home/dot_local/bin/executable_dots-creative-setup",
        ROOT / "home/dot_local/bin/executable_dots-creative-doctor",
        ROOT / "home/dot_local/share/creative-tools/creative-transcribe.py",
        ROOT / "docs/Creative-Workstation.md",
    ):
        assert path.is_file(), f"missing migrated file: {path}"


def test_node_script_installs_fnm_lts_and_pnpm():
    rel = "home/.chezmoiscripts/linux/run_onchange_before_install-node.sh.tmpl"
    rendered = _render_template(rel, {"osid": "linux-arch", "ephemeral": False})
    assert "fnm install --lts" in rendered
    assert "corepack enable pnpm" in rendered

    ephemeral = _render_template(rel, {"osid": "linux-arch", "ephemeral": True})
    assert ephemeral.strip() == ""


def test_uv_tools_reinstall_hook_filters_shells_and_logs_failures():
    hook = (
        ROOT / "home/dot_local/share/chezmoi-system/hooks/uv-tools-reinstall.hook"
    ).read_text(encoding="utf-8")
    assert "$7 !~ /(nologin|false)$/" in hook
    assert "logger -t uv-tools-reinstall" in hook
    assert "runuser -u" in hook
