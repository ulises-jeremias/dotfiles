import json
import os
from pathlib import Path
import shutil
import stat
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
SYNC_SCRIPT = ROOT / "home/dot_local/bin/executable_dots-ai-toolkits-sync"


def _render_template(rel_path: str, data: dict, *, init: bool = False, extra_args: list[str] | None = None, env_extra: dict[str, str] | None = None) -> str:
    chezmoi = shutil.which("chezmoi")
    if not chezmoi:
        pytest.skip("chezmoi not installed")

    tmpl = (ROOT / rel_path).read_text(encoding="utf-8")
    cmd = [
        chezmoi,
        "execute-template",
        "--source",
        str(ROOT),
        "--override-data",
        json.dumps(data),
    ]
    if init:
        cmd.append("--init")
    if extra_args:
        cmd.extend(extra_args)
    env = os.environ.copy()
    # Keep tests deterministic regardless of host env vars
    for key in ("HORNERO_E2E", "HORNERO_NATIVE", "HORNERO_CODING_AGENTS", "HORNERO_NANLABS_TOOLKIT", "CODESPACES", "REMOTE_CONTAINERS_IPC"):
        env.pop(key, None)
    if env_extra:
        env.update(env_extra)

    proc = subprocess.run(
        cmd,
        input=tmpl,
        text=True,
        capture_output=True,
        check=True,
        env=env,
    )
    return proc.stdout


def test_chezmoi_init_template_sets_coding_agents_and_hornero_nanlabs():
    rel = "home/.chezmoi.toml.tmpl"

    hornero = _render_template(
        rel,
        {"chezmoi": {"os": "linux", "osRelease": {"id": "arch"}, "hostname": "hornero", "username": "ulisesjcf"}},
        init=True,
    )
    assert "codingAgents = true" in hornero
    assert "nanlabsToolkit = true" in hornero
    assert "personal = true" in hornero

    colibri = _render_template(
        rel,
        {"chezmoi": {"os": "linux", "osRelease": {"id": "arch"}, "hostname": "colibri", "username": "ulisesjcf"}},
        init=True,
    )
    assert "codingAgents = true" in colibri
    assert "nanlabsToolkit = false" in colibri

    pelicano = _render_template(
        rel,
        {"chezmoi": {"os": "linux", "osRelease": {"id": "arch"}, "hostname": "pelicano", "username": "ulisesjcf"}},
        init=True,
    )
    assert "codingAgents = false" in pelicano
    assert "nanlabsToolkit = false" in pelicano

    e2e = _render_template(
        rel,
        {"chezmoi": {"os": "linux", "osRelease": {"id": "arch"}, "hostname": "hornero", "username": "ulisesjcf"}},
        init=True,
        env_extra={"HORNERO_E2E": "1"},
    )
    assert "codingAgents = false" in e2e
    assert "nanlabsToolkit = false" in e2e

    # Verify interactive prompt declarations exist in template
    raw = (ROOT / rel).read_text(encoding="utf-8")
    assert 'promptBoolOnce . "codingAgents"' in raw
    assert 'promptBoolOnce . "nanlabsToolkit"' in raw


def test_ai_tools_script_respects_coding_agents_and_hornero_nanlabs_guards():
    rel = "home/.chezmoiscripts/linux/run_onchange_after_install-ai-tools.sh.tmpl"

    # Legacy static config without codingAgents/nanlabsToolkit keys (CI static-config.toml compatibility)
    personal_colibri = _render_template(
        rel,
        {"osid": "linux-arch", "hostname": "colibri", "personal": True, "ephemeral": False, "headless": False},
    )
    assert "agent-toolkit-bin" in personal_colibri
    assert "claude-code" in personal_colibri
    assert "opencode" in personal_colibri
    assert "herdr.dev/install.sh" in personal_colibri
    assert "dots-ai-toolkits-sync" in personal_colibri
    assert "--with-nanlabs" not in personal_colibri

    # Hornero enables nanlabs/agent-toolkit automatically even with legacy static config
    personal_hornero = _render_template(
        rel,
        {"osid": "linux-arch", "hostname": "hornero", "personal": True, "ephemeral": False, "headless": False},
    )
    assert "dots-ai-toolkits-sync" in personal_hornero
    assert "--with-nanlabs" in personal_hornero

    # Non-personal workstation that opted into codingAgents=true at `chezmoi init`
    opted_in_workstation = _render_template(
        rel,
        {
            "osid": "linux-arch",
            "hostname": "newbox",
            "personal": False,
            "codingAgents": True,
            "nanlabsToolkit": False,
            "ephemeral": False,
            "headless": False,
        },
    )
    assert "agent-toolkit-bin" in opted_in_workstation
    assert "dots-ai-toolkits-sync" in opted_in_workstation
    assert "--with-nanlabs" not in opted_in_workstation

    # Opted out explicitly even on a personal host
    opted_out = _render_template(
        rel,
        {
            "osid": "linux-arch",
            "hostname": "colibri",
            "personal": True,
            "codingAgents": False,
            "nanlabsToolkit": False,
            "ephemeral": False,
            "headless": False,
        },
    )
    assert opted_out.strip() == ""

    # Legacy non-personal static config (CI static-config.toml)
    non_personal = _render_template(
        rel,
        {"osid": "linux-arch", "hostname": "ci-static", "personal": False, "ephemeral": False, "headless": False},
    )
    assert non_personal.strip() == ""

    ephemeral = _render_template(
        rel,
        {"osid": "linux-arch", "hostname": "hornero", "personal": True, "codingAgents": True, "ephemeral": True, "headless": False},
    )
    assert ephemeral.strip() == ""

    headless = _render_template(
        rel,
        {"osid": "linux-arch", "hostname": "colibri", "personal": True, "ephemeral": False, "headless": True},
    )
    assert headless.strip() == ""


def _install_fake_cli(bin_dir: Path, name: str, log_file: Path) -> None:
    script = bin_dir / name
    script.write_text(
        f'#!/usr/bin/env bash\nprintf "%s %s\\n" "{name}" "$*" >> "{log_file}"\n',
        encoding="utf-8",
    )
    script.chmod(script.stat().st_mode | stat.S_IXUSR)


def test_dots_ai_toolkits_sync_default_and_with_nanlabs(tmp_path: Path):
    assert SYNC_SCRIPT.is_file()
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    log_file = tmp_path / "calls.log"

    for cli in ("claude", "copilot", "codex", "agent", "agent-toolkit", "opencode", "pi", "muse"):
        _install_fake_cli(fake_bin, cli, log_file)

    env = {
        "HOME": str(fake_home),
        "PATH": f"{fake_bin}:/usr/bin:/bin",
    }

    # 1. Default run (non-hornero): ulises-jeremias/agent-toolkit plugins + non-plugin profiles only
    subprocess.run(["bash", str(SYNC_SCRIPT), "--no-cursor-local"], env=env, check=True)
    calls = log_file.read_text(encoding="utf-8").splitlines()

    assert "claude plugin marketplace add ulises-jeremias/agent-toolkit" in calls
    for plugin in ("agent-toolkit-core", "agent-toolkit-agents", "agent-toolkit-forge", "agent-toolkit-craft"):
        assert f"claude plugin install --scope user --yes {plugin}@agent-toolkit" in calls
        assert f"copilot plugin install {plugin}@agent-toolkit" in calls
        assert f"codex plugin add {plugin}@agent-toolkit" in calls
    assert not any("agent-toolkit-complete" in line for line in calls)
    assert not any("nanlabs" in line for line in calls)
    # Non-plugin profile install must never duplicate claude-code or cursor
    at_calls = [c for c in calls if c.startswith("agent-toolkit install ")]
    assert at_calls == ["agent-toolkit install --tools opencode,pi,muse-code"]

    # 2. --with-nanlabs (hornero): installs both ulises-jeremias and all 10 nanlabs plugins
    log_file.unlink()
    subprocess.run(["bash", str(SYNC_SCRIPT), "--with-nanlabs", "--no-cursor-local"], env=env, check=True)
    hornero_calls = log_file.read_text(encoding="utf-8").splitlines()

    assert "claude plugin marketplace add nanlabs/agent-toolkit" in hornero_calls
    for plugin in (
        "nanlabs-core",
        "nanlabs-data",
        "nanlabs-delivery",
        "nanlabs-design",
        "nanlabs-forge",
        "nanlabs-integrations",
        "nanlabs-ops",
        "nanlabs-tooling",
        "nanlabs-workflow",
        "nanlabs-agents",
    ):
        assert f"claude plugin install --scope user --yes {plugin}@nanlabs-agent-toolkit" in hornero_calls
        assert f"copilot plugin install nanlabs/agent-toolkit:plugins/{plugin}" in hornero_calls
        assert f"codex plugin add {plugin}@nanlabs-agent-toolkit" in hornero_calls
    assert "agent plugin marketplace add https://github.com/nanlabs/agent-toolkit.git" in hornero_calls

    # 3. --dry-run must not invoke any client binary
    log_file.unlink()
    dry = subprocess.run(
        ["bash", str(SYNC_SCRIPT), "--with-nanlabs", "--dry-run"],
        env=env,
        text=True,
        capture_output=True,
        check=True,
    )
    assert not log_file.exists()
    assert "[dry-run]" in dry.stdout
    assert "nanlabs-core@nanlabs-agent-toolkit" in dry.stdout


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
