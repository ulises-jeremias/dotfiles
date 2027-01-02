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
    if not extra_args or "--config" not in extra_args:
        cmd.extend(["--config", "/dev/null", "--config-format", "toml"])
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

    # Verify default profile and git identity values
    assert '[data.profile.user]\n    name = "Ulises Jeremias"\n    email = "ulisescf.24@gmail.com"' in colibri
    assert '[data.gitconfig.user]\n    name = "ulises-jeremias"\n    email = "ulisescf.24@gmail.com"' in colibri

    # Verify interactive prompt declarations exist in template with matching nested keys and defaults
    raw = (ROOT / rel).read_text(encoding="utf-8")
    assert 'promptBoolOnce . "codingAgents"' in raw
    assert 'promptBoolOnce . "nanlabsToolkit"' in raw
    assert 'promptStringOnce . "profile.user.name" "What is your full name" $userName' in raw
    assert 'promptStringOnce . "profile.user.email" "What is your personal email account" $userEmail' in raw
    assert 'promptStringOnce . "gitconfig.user.name" "What is the name you use for git" $gitUserName' in raw
    assert 'promptStringOnce . "gitconfig.user.email" "What is the email you use for git" $gitUserEmail' in raw


def test_ai_tools_script_respects_coding_agents_and_hornero_nanlabs_guards():
    rel = "home/.chezmoiscripts/linux/run_onchange_after_install-ai-tools.sh.tmpl"

    # Legacy static config without codingAgents/nanlabsToolkit keys (CI static-config.toml compatibility)
    personal_colibri = _render_template(
        rel,
        {"osid": "linux-arch", "hostname": "colibri", "personal": True, "ephemeral": False, "headless": False},
    )
    assert "agent-toolkit-bin" in personal_colibri
    assert "antigravity-cli" in personal_colibri
    assert "claude-code" in personal_colibri
    assert "opencode" in personal_colibri
    assert "pi-coding-agent-bin" in personal_colibri
    assert "veasel-code-bin" in personal_colibri
    assert "veasel-desktop-bin" in personal_colibri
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

    headless_opted_in = _render_template(
        rel,
        {
            "osid": "linux-arch",
            "hostname": "runner-box",
            "personal": False,
            "codingAgents": True,
            "nanlabsToolkit": False,
            "ephemeral": False,
            "headless": True,
        },
    )
    assert "veasel-code-bin" in headless_opted_in
    assert "veasel-desktop-bin" not in headless_opted_in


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

    for cli in ("veasel", "git", "claude", "copilot", "codex", "agent", "agent-toolkit", "opencode", "pi", "muse"):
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
    assert not any("agent-toolkit-social-studio" in line for line in calls)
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
    assert not any("agent-toolkit-social-studio" in line for line in hornero_calls)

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
    assert "agent-toolkit-social-studio" not in [
        line for line in dry.stdout.splitlines() if "claude " in line or "copilot " in line or "codex " in line
    ]


def test_dots_ai_toolkits_sync_links_veasel_plugins(tmp_path: Path):
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_home = tmp_path / "home"
    fake_home.mkdir()
    log_file = tmp_path / "calls.log"

    for cli in ("veasel", "git", "claude", "copilot", "codex", "agent", "cursor-agent", "agent-toolkit", "opencode", "pi", "muse"):
        _install_fake_cli(fake_bin, cli, log_file)

    ulises_plugins = (
        "agent-toolkit-core",
        "agent-toolkit-agents",
        "agent-toolkit-forge",
        "agent-toolkit-craft",
    )
    nanlabs_plugins = (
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
    )

    mirror_dir = fake_home / ".local" / "share" / "agent-toolkits" / "agent-toolkit"
    (mirror_dir / ".git").mkdir(parents=True)
    for plugin in (*ulises_plugins, "agent-toolkit-social-studio"):
        (mirror_dir / "plugins" / plugin).mkdir(parents=True)

    nanlabs_mirror_dir = fake_home / ".local" / "share" / "agent-toolkits" / "nanlabs-agent-toolkit"
    (nanlabs_mirror_dir / ".git").mkdir(parents=True)
    for plugin in nanlabs_plugins:
        (nanlabs_mirror_dir / "plugins" / plugin).mkdir(parents=True)

    env = {
        "HOME": str(fake_home),
        "PATH": f"{fake_bin}:/usr/bin:/bin",
    }

    # 1. Default run leaves personal Veasel plugins to dots-veasel-sync (single owner per host-profile.json)
    subprocess.run(["bash", str(SYNC_SCRIPT), "--no-cursor-local"], env=env, check=True)
    calls = log_file.read_text(encoding="utf-8").splitlines()

    assert not any(line.startswith("veasel plugins links add") for line in calls)
    assert not any("nanlabs" in line for line in calls)

    # 2. --with-nanlabs links all 10 nanlabs plugins (including nanlabs-forge) to client-engineering group
    log_file.unlink()
    subprocess.run(["bash", str(SYNC_SCRIPT), "--with-nanlabs", "--no-cursor-local"], env=env, check=True)
    with_nanlabs_calls = log_file.read_text(encoding="utf-8").splitlines()

    for plugin in nanlabs_plugins:
        assert (
            f"veasel plugins links add --replace --group client-engineering {nanlabs_mirror_dir}/plugins/{plugin}"
            in with_nanlabs_calls
        )
    assert not any("agent-toolkit-core" in line and line.startswith("veasel ") for line in with_nanlabs_calls)

    # 3. Veasel --dry-run prints client-engineering link commands without invoking veasel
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
    assert (
        f"veasel plugins links add --replace --group client-engineering {nanlabs_mirror_dir}/plugins/nanlabs-forge"
        in dry.stdout
    )

    # 4. Failed veasel link registration warns per failed item and exits non-zero
    veasel_stub = fake_bin / "veasel"
    veasel_stub.write_text(
        "#!/usr/bin/env bash\n"
        f'printf "veasel %s\\n" "$*" >> "{log_file}"\n'
        'if [[ "$*" == *"nanlabs-forge"* ]]; then exit 1; fi\n',
        encoding="utf-8",
    )
    veasel_stub.chmod(veasel_stub.stat().st_mode | stat.S_IXUSR)

    log_file.unlink(missing_ok=True)
    failed_proc = subprocess.run(
        ["bash", str(SYNC_SCRIPT), "--with-nanlabs", "--no-cursor-local"],
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert failed_proc.returncode != 0
    assert f"WARN: veasel plugins links add failed for {nanlabs_mirror_dir}/plugins/nanlabs-forge" in failed_proc.stderr
    failed_calls = log_file.read_text(encoding="utf-8").splitlines()
    assert (
        f"veasel plugins links add --replace --group client-engineering {nanlabs_mirror_dir}/plugins/nanlabs-core"
        in failed_calls
    )


def test_creative_tools_use_unified_agent_toolkit_checkout_path(tmp_path: Path):
    setup = ROOT / "home/dot_local/bin/executable_dots-creative-setup"
    doctor = ROOT / "home/dot_local/bin/executable_dots-creative-doctor"

    for script in (setup, doctor):
        assert "agent-toolkit-creative-studio-src" not in script.read_text(encoding="utf-8")

    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    for tool in ("ffmpeg", "ffprobe", "melt"):
        stub = fake_bin / tool
        stub.write_text(f'#!/usr/bin/env bash\necho "{tool} 1.0"\n', encoding="utf-8")
        stub.chmod(stub.stat().st_mode | stat.S_IXUSR)

    fake_home = tmp_path / "home"
    data_home = fake_home / ".local" / "share"
    unified_checkout = data_home / "agent-toolkits" / "agent-toolkit"
    creative_pkg = unified_checkout / "plugins" / "agent-toolkit-creative-studio"
    creative_pkg.mkdir(parents=True)

    env = {
        "HOME": str(fake_home),
        "XDG_DATA_HOME": str(data_home),
        "XDG_CONFIG_HOME": str(fake_home / ".config"),
        "PATH": f"{fake_bin}:/usr/bin:/bin",
    }

    doctor_proc = subprocess.run(
        ["bash", str(doctor), "--json"],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(doctor_proc.stdout)
    assert report["plugin_checkout"]["status"] == "present"
    assert report["plugin_checkout"]["path"] == str(creative_pkg)

    setup_proc = subprocess.run(
        ["bash", str(setup), "--dry-run", "--skip-tools", "--skip-mcp"],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert str(unified_checkout) in setup_proc.stdout


def test_zsh_aliases_uses_runtime_veasel_guards():
    rel = "home/dot_zsh_aliases.tmpl"
    raw = (ROOT / rel).read_text(encoding="utf-8")
    assert 'lookPath "veasel-' not in raw

    rendered = _render_template(rel, {}, env_extra={"PATH": "/usr/bin:/bin"})
    assert "if command -v veasel-tui >/dev/null 2>&1; then alias vt='veasel-tui'; fi" in rendered
    assert "if command -v veasel-desktop >/dev/null 2>&1; then alias vd='veasel-desktop'; fi" in rendered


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


def test_dots_creative_doctor_json_reports_all_m4_probes(tmp_path: Path):
    doctor = ROOT / "home/dot_local/bin/executable_dots-creative-doctor"
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_home = tmp_path / "home"
    data_home = fake_home / ".local" / "share"
    (data_home / "creative-tools").mkdir(parents=True)
    (data_home / "creative-tools" / "creative-transcribe.py").write_text(
        (ROOT / "home/dot_local/share/creative-tools/creative-transcribe.py").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    pxl_js = tmp_path / "pxl.js"
    pxl_js.write_text("// pxl stub\n", encoding="utf-8")

    for tool in (
        "ffmpeg",
        "ffprobe",
        "melt",
        "kdenlive",
        "blender",
        "inkscape",
        "gimp",
        "krita",
        "obs",
        "reaper",
        "audacity",
        "uvx",
        "kdenlive-mcp",
        "blender-mcp",
        "xurl",
        "creative-transcribe",
    ):
        script = fake_bin / tool
        script.write_text(f'#!/usr/bin/env bash\necho "{tool} 1.0.0"\n', encoding="utf-8")
        script.chmod(script.stat().st_mode | stat.S_IXUSR)

    node_stub = fake_bin / "node"
    node_stub.write_text('#!/usr/bin/env bash\necho "v22.22.0"\n', encoding="utf-8")
    node_stub.chmod(node_stub.stat().st_mode | stat.S_IXUSR)

    hornero_stub = fake_bin / "horneroctl"
    hornero_stub.write_text(
        '#!/usr/bin/env bash\necho \'{"ok":true,"message":"all checks passed","data":{"pipewire":"ok"}}\'\n',
        encoding="utf-8",
    )
    hornero_stub.chmod(hornero_stub.stat().st_mode | stat.S_IXUSR)

    env = {
        "HOME": str(fake_home),
        "XDG_DATA_HOME": str(data_home),
        "XDG_CONFIG_HOME": str(fake_home / ".config"),
        "PXL_JS_PATH": str(pxl_js),
        "PATH": f"{fake_bin}:/usr/bin:/bin",
    }
    proc = subprocess.run(
        ["bash", str(doctor), "--json"],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(proc.stdout)
    by_tool = {row["tool"]: row for row in report["tools"]}
    for expected in (
        "kdenlive",
        "melt",
        "ffmpeg",
        "ffprobe",
        "blender",
        "inkscape",
        "gimp",
        "krita",
        "obs",
        "reaper",
        "audacity",
        "uvx",
        "kdenlive-mcp",
        "blender-mcp",
        "xurl",
        "creative-transcribe",
    ):
        assert by_tool[expected]["status"] == "available"

    assert report["hornero_studio_doctor"]["available"] is True
    assert report["hornero_studio_doctor"]["ok"] is True
    assert report["hornero_studio_doctor"]["checks"]["pipewire"] == "ok"
    assert report["pxl"]["status"] == "ready-verified"
    assert report["pxl"]["node_version"] == "v22.22.0"
    assert report["transcription"]["status"] == "ready-verified"
    assert report["transcription"]["ffmpeg_predecode"] is True


def test_dots_creative_setup_non_destructive_uninstall_and_no_silent_sudo(tmp_path: Path):
    setup = ROOT / "home/dot_local/bin/executable_dots-creative-setup"
    assert "sudo " not in setup.read_text(encoding="utf-8") or "sudo pacman" in setup.read_text(encoding="utf-8")
    # Ensure no executable sudo invocation exists outside advisory echo/warn strings.
    for line in setup.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("#") or stripped.startswith("warn ") or stripped.startswith("echo "):
            continue
        assert not stripped.startswith("sudo "), f"unexpected sudo invocation: {line}"

    fake_home = tmp_path / "home"
    veasel_dir = fake_home / ".local" / "share" / "veasel"
    opencode_dir = fake_home / ".config" / "opencode"
    codex_dir = fake_home / ".codex"
    ws_dir = fake_home / ".ai-workspace"
    creative_dir = fake_home / "CreativeStudio"
    videos_dir = fake_home / "Videos" / "hornero-flagship"
    for d in (veasel_dir, opencode_dir, codex_dir, ws_dir / "brands", ws_dir / "intents", creative_dir, videos_dir):
        d.mkdir(parents=True)

    (veasel_dir / "mcp-servers.json").write_text(
        json.dumps({"servers": {"kdenlive": {"command": "kdenlive-mcp"}, "blender": {"command": "blender-mcp"}, "other": {"command": "x"}}}),
        encoding="utf-8",
    )
    (veasel_dir / "plugin-links.json").write_text(
        json.dumps({"links": {"agent-toolkit-creative-studio": "/tmp/src", "keep-me": "/tmp/keep"}}),
        encoding="utf-8",
    )
    (opencode_dir / "opencode.json").write_text(
        json.dumps({"mcp": {"servers": {"kdenlive": {"type": "local"}}}}),
        encoding="utf-8",
    )
    (fake_home / ".claude.json").write_text(
        json.dumps({"mcpServers": {"kdenlive": {"type": "stdio"}}}),
        encoding="utf-8",
    )
    (codex_dir / "config.toml").write_text(
        '[mcp_servers.kdenlive]\ncommand = "kdenlive-mcp"\n\n[mcp_servers.kdenlive.env]\nKDENLIVE_MCP_ALLOWED_ROOTS = "/tmp"\n',
        encoding="utf-8",
    )

    # User data that MUST NEVER be deleted by --uninstall
    brand_file = ws_dir / "brands" / "ulises.yaml"
    intent_file = ws_dir / "intents" / "personal.json"
    proj_file = videos_dir / "project.json"
    creative_proj_file = creative_dir / "project.json"
    brand_file.write_text("id: ulises\n", encoding="utf-8")
    intent_file.write_text('{"id":"personal"}\n', encoding="utf-8")
    proj_file.write_text('{"schema":2}\n', encoding="utf-8")
    creative_proj_file.write_text('{"schema":2}\n', encoding="utf-8")

    env = {
        "HOME": str(fake_home),
        "XDG_DATA_HOME": str(fake_home / ".local" / "share"),
        "XDG_CONFIG_HOME": str(fake_home / ".config"),
        "CODEX_HOME": str(codex_dir),
        "CREATIVE_SETUP_TIMESTAMP": "20261216T000000Z",
        "PATH": "/usr/bin:/bin",
    }

    # First verify setup wires canonical kdenlive-mcp and blender-mcp with ~/CreativeStudio and removes legacy keys.
    subprocess.run(["bash", str(setup), "--skip-tools", "--skip-plugin"], env=env, check=True)
    veasel_servers = json.loads((veasel_dir / "mcp-servers.json").read_text())["servers"]
    assert "kdenlive" not in veasel_servers
    assert "blender" not in veasel_servers
    assert veasel_servers["kdenlive-mcp"]["env"]["KDENLIVE_MCP_ALLOWED_ROOTS"] == str(creative_dir)
    assert "blender-mcp" in veasel_servers
    assert "other" in veasel_servers
    codex_text = (codex_dir / "config.toml").read_text()
    assert "[mcp_servers.kdenlive]" not in codex_text
    assert "[mcp_servers.kdenlive-mcp]" in codex_text
    assert "[mcp_servers.blender-mcp]" in codex_text
    assert str(creative_dir) in codex_text

    # Now verify --uninstall removes canonical and legacy MCP keys cleanly without deleting user data.
    subprocess.run(["bash", str(setup), "--uninstall"], env=env, check=True)

    veasel_after = json.loads((veasel_dir / "mcp-servers.json").read_text())["servers"]
    assert "kdenlive" not in veasel_after
    assert "kdenlive-mcp" not in veasel_after
    assert "blender-mcp" not in veasel_after
    assert "other" in veasel_after
    assert "agent-toolkit-creative-studio" not in json.loads((veasel_dir / "plugin-links.json").read_text())["links"]
    assert "keep-me" in json.loads((veasel_dir / "plugin-links.json").read_text())["links"]
    assert "kdenlive-mcp" not in json.loads((opencode_dir / "opencode.json").read_text())["mcp"]["servers"]
    assert "kdenlive-mcp" not in json.loads((fake_home / ".claude.json").read_text())["mcpServers"]
    assert "[mcp_servers.kdenlive-mcp]" not in (codex_dir / "config.toml").read_text()
    assert "[mcp_servers.blender-mcp]" not in (codex_dir / "config.toml").read_text()

    # Preserved user data checks
    assert brand_file.is_file()
    assert intent_file.is_file()
    assert proj_file.is_file()
    assert creative_proj_file.is_file()


def test_multimachine_portability_no_secrets_and_gpu_fallback(tmp_path: Path):
    # 1. Verify no hardcoded secrets or API tokens in creative provisioning files.
    secret_patterns = ("sk-ant-", "xoxb-", "ghp_", "XAI_API_KEY=", "BEARER_TOKEN=")
    for rel in (
        "home/dot_local/bin/executable_dots-creative-doctor",
        "home/dot_local/bin/executable_dots-creative-setup",
        "home/dot_local/share/creative-tools/creative-transcribe.py",
        "docs/Creative-Workstation.md",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        for pat in secret_patterns:
            assert pat not in text, f"unexpected secret pattern {pat} in {rel}"

    # 2. Simulate a second machine without nvidia-smi and verify libx264 fallback detection.
    doctor = ROOT / "home/dot_local/bin/executable_dots-creative-doctor"
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    fake_home = tmp_path / "home"
    fake_home.mkdir()

    ffmpeg_stub = fake_bin / "ffmpeg"
    ffmpeg_stub.write_text(
        '#!/usr/bin/env bash\n'
        'if [[ "$*" == *"-encoders"* ]]; then\n'
        '  echo " V..... libx264              libx264 H.264"\n'
        '  exit 0\n'
        'fi\n'
        'if [[ "$*" == *"libx264"* ]]; then exit 0; fi\n'
        'exit 1\n',
        encoding="utf-8",
    )
    ffmpeg_stub.chmod(ffmpeg_stub.stat().st_mode | stat.S_IXUSR)

    for tool in ("ffprobe", "melt"):
        s = fake_bin / tool
        s.write_text(f'#!/usr/bin/env bash\necho "{tool} 1.0"\n', encoding="utf-8")
        s.chmod(s.stat().st_mode | stat.S_IXUSR)

    env = {
        "HOME": str(fake_home),
        "XDG_DATA_HOME": str(fake_home / ".local" / "share"),
        "XDG_CONFIG_HOME": str(fake_home / ".config"),
        "PATH": f"{fake_bin}:/usr/bin:/bin",
    }
    proc = subprocess.run(
        ["bash", str(doctor), "--json"],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(proc.stdout)
    assert report["encoders"]["h264_nvenc"] == "unavailable"
    assert report["encoders"]["libx264"] == "functional"


def test_cross_host_workspace_lease_fencing_prevents_double_execution(tmp_path: Path):
    """Scenario J: simulate two hosts sharing ~/.ai-workspace coordinating via loops/<id>/lease.json."""
    loop_dir = tmp_path / "loops" / "oss-daily-briefing"
    loop_dir.mkdir(parents=True)
    lease_path = loop_dir / "lease.json"
    lock_path = loop_dir / "lease.lock"

    def acquire_lease(host_id: str, pid: int, now_wall: int, ttl: int = 120) -> dict:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            os.write(fd, f"{host_id}:{pid}\n".encode("utf-8"))
        finally:
            os.close(fd)
        try:
            next_token = 1
            if lease_path.exists():
                existing = json.loads(lease_path.read_text(encoding="utf-8"))
                next_token = int(existing["fencing_token"]) + 1
                if existing["expires_at_wall"] > now_wall and (
                    existing["host_id"] != host_id or existing["pid"] != pid
                ):
                    raise RuntimeError(
                        f"fenced by {existing['host_id']} (token={existing['fencing_token']})"
                    )
            lease = {
                "lease_id": f"lease-{host_id}-{next_token}",
                "fencing_token": next_token,
                "host_id": host_id,
                "pid": pid,
                "proc_start_ticks": f"ticks-{pid}",
                "acquired_at_wall": now_wall,
                "heartbeat_wall": now_wall,
                "heartbeat_monotonic_ns": 1_000_000,
                "expires_at_wall": now_wall + ttl,
            }
            tmp_lease = loop_dir / ".lease.tmp"
            tmp_lease.write_text(json.dumps(lease), encoding="utf-8")
            os.replace(tmp_lease, lease_path)
            return lease
        finally:
            lock_path.unlink(missing_ok=True)

    # Host A (colibri) acquires fencing_token=1 at t=1000.
    lease_a = acquire_lease("colibri", 101, now_wall=1000, ttl=120)
    assert lease_a["fencing_token"] == 1

    # Host B (pelicano) attempting to run at t=1050 before expiry must be fenced.
    with pytest.raises(RuntimeError, match="fenced by colibri"):
        acquire_lease("pelicano", 202, now_wall=1050, ttl=120)

    # After TTL expiry (t=1200), Host B acquires fencing_token=2 (strictly monotonic).
    lease_b = acquire_lease("pelicano", 202, now_wall=1200, ttl=120)
    assert lease_b["fencing_token"] == 2
    assert lease_b["fencing_token"] > lease_a["fencing_token"]

    # Stale Host A attempting to reclaim before Host B expires is also fenced.
    with pytest.raises(RuntimeError, match="fenced by pelicano"):
        acquire_lease("colibri", 101, now_wall=1250, ttl=120)


def test_veasel_manifest_template_renders_valid_json_and_gates_nanlabs():
    rel = "home/dot_config/veasel/veasel.manifest.json.tmpl"
    raw = (ROOT / rel).read_text(encoding="utf-8")

    # Secret-free guarantee on raw template
    for pat in ("sk-", "ghp_", "LLM_", "api_key", "Bearer"):
        assert pat not in raw, f"unexpected secret pattern {pat!r} in {rel}"

    # 1. nanlabsToolkit = false (personal host like colibri/pelicano)
    rendered_personal = _render_template(
        rel,
        {
            "chezmoi": {"homeDir": "/home/testuser"},
            "hostname": "colibri",
            "nanlabsToolkit": False,
        },
    )
    for pat in ("sk-", "ghp_", "LLM_", "api_key", "Bearer"):
        assert pat not in rendered_personal

    personal_data = json.loads(rendered_personal)
    personal_groups = {g["id"] for g in personal_data["project_groups"]}
    personal_projects = {p["id"]: p for p in personal_data["projects"]}

    assert "client-engineering" not in personal_groups
    assert "nanlabs" not in personal_projects
    expected_seven = (
        "veasel",
        "vulpi",
        "hornero-os",
        "vlang-science",
        "witty",
        "agent-toolkit",
        "create-awesome-app",
        "creative-social-hub",
    )
    assert set(personal_projects.keys()) == set(expected_seven)
    for expected_id in expected_seven:
        assert expected_id in personal_projects
        assert personal_projects[expected_id]["memory_enabled"] is True
    for legacy_id in ("create-node-app", "create-python-app", "create-rust-app", "create-vlang-app"):
        assert legacy_id not in personal_projects
    assert len(personal_projects["create-awesome-app"]["repositories"]) == 25
    assert any(r["name"] == "veasel-self-hosted" for r in personal_projects["veasel"]["repositories"])
    assert len(personal_projects["veasel"]["repositories"]) == 7
    assert len(personal_projects["witty"]["repositories"]) == 7
    assert "/home/testuser/.dotfiles" in personal_projects["veasel"]["directories"]
    assert "/home/testuser/.dotfiles" in personal_projects["hornero-os"]["directories"]
    assert not any(
        r["name"] in ("agentic-harness", "agentic-workstation")
        for r in personal_projects["agent-toolkit"]["repositories"]
    )
    assert ".ai-workspace" not in rendered_personal
    assert sum(len(p["repositories"]) for p in personal_projects.values()) == 84
    assert personal_projects["creative-social-hub"]["kind"] == "creative"
    assert personal_projects["creative-social-hub"]["group_id"] == "personal-ops"
    assert personal_projects["creative-social-hub"]["social_enabled"] is True
    assert "/home/testuser/CreativeStudio/kdenlive" in personal_projects["creative-social-hub"]["directories"]
    assert "/home/testuser/Videos" in personal_projects["creative-social-hub"]["directories"]
    assert personal_projects["veasel"]["target"] == "/home/testuser/.local/share/veasel/repos/github.com/veasel-labs/veasel"
    assert "/home/ulisesjcf" not in rendered_personal
    assert "ollama" not in rendered_personal.lower()
    assert ".ts.net" not in rendered_personal

    # Verify all 7 opinionated presets (no ollama, no -c protocol clobbering, no shell-escaped quotes)
    presets = {p["id"]: p for p in personal_data["presets"]}
    assert set(presets.keys()) == {
        "architect",
        "creative-director",
        "debugger",
        "implementer",
        "ops-runner",
        "reviewer",
        "technical-writer",
    }
    for pid, preset in presets.items():
        assert preset["harness"]
        assert preset["preferred_provider"] == preset["harness"]
        assert preset["preferred_model"]
        assert "-c" not in preset["cli_flags"], f"{pid} must not use -c protocol flag"
        assert all('"' not in flag for flag in preset["cli_flags"]), f"{pid} cli_flags must not embed quotes"
    assert presets["architect"]["harness"] == "agy"
    assert presets["architect"]["preferred_model"] == "claude-opus-5-5-high"
    assert presets["architect"]["cli_flags"] == []
    assert presets["implementer"]["harness"] == "codex"
    assert presets["implementer"]["cli_flags"] == ["--config", "model_reasoning_effort=medium"]
    assert presets["reviewer"]["harness"] == "copilot-cli"
    assert presets["reviewer"]["preferred_model"] == "claude-sonnet-5.6"
    assert presets["debugger"]["harness"] == "codex"
    assert presets["debugger"]["cli_flags"] == ["--config", "model_reasoning_effort=medium"]
    assert presets["technical-writer"]["harness"] == "agy"
    assert presets["technical-writer"]["preferred_model"] == "claude-sonnet-5-5-medium"
    assert presets["technical-writer"]["cli_flags"] == []
    assert presets["creative-director"]["harness"] == "agy"
    assert presets["creative-director"]["preferred_model"] == "gemini-4-neon-medium"
    assert presets["ops-runner"]["harness"] == "muse"
    assert presets["ops-runner"]["preferred_model"] == "muse-spark-1.3"

    # Verify 13 scheduled spawn_session automations covering all 8 projects + OSS Growth loops
    autos = {a["id"]: a for a in personal_data["automations"]}
    expected_autos = {
        "weekly-repo-health",
        "release-launch-pack-draft",
        "manifest-drift-check",
        "oss-triage-veasel",
        "oss-triage-vulpi",
        "oss-triage-hornero-os",
        "oss-triage-vlang-science",
        "oss-triage-agent-toolkit",
        "oss-triage-create-awesome-app",
        "creative-social-hub-readiness",
        "oss-growth-github-radar",
        "oss-growth-editorial-studio",
        "oss-growth-competitor-weekly",
    }
    assert set(autos.keys()) == expected_autos
    for aid, auto in autos.items():
        assert auto["enabled"] is True
        assert auto["trigger_kind"] == "cron"
        assert auto["timezone"] == "UTC"
        assert auto["mode"] == "spawn_session"
        assert auto["permission_mode"] in ("plan", "accept-edits")
        assert auto["schedule"]
        assert auto["preset_id"] in presets
        assert auto["project_id"] in personal_projects
    assert autos["weekly-repo-health"]["permission_mode"] == "plan"
    assert autos["manifest-drift-check"]["permission_mode"] == "plan"
    for pid in ("veasel", "vulpi", "hornero-os", "vlang-science", "agent-toolkit", "create-awesome-app"):
        triage_auto = autos[f"oss-triage-{pid}"]
        assert triage_auto["project_id"] == pid
        assert triage_auto["preset_id"] == "reviewer"
        assert triage_auto["permission_mode"] == "accept-edits"
        assert "single standalone invocation" in triage_auto["prompt"]
        assert "no cd, shell loops" in triage_auto["prompt"]
    assert "read_file" in autos["manifest-drift-check"]["prompt"]
    assert "linkedin:ulisesjcf" in personal_projects["creative-social-hub"]["social_accounts"]
    assert "linkedin:ulises-jeremias" not in personal_projects["creative-social-hub"]["social_accounts"]
    assert autos["creative-social-hub-readiness"]["project_id"] == "creative-social-hub"
    assert autos["creative-social-hub-readiness"]["preset_id"] == "creative-director"
    assert autos["creative-social-hub-readiness"]["permission_mode"] == "accept-edits"

    # 1b. pelicano excludes client-engineering and nanlabs, keeps all 7 canonical projects,
    #     and keeps all 10 personal automations present for manual trigger with enabled=false
    #     so pelicano never duplicates cron runs with colibri.
    rendered_pelicano = json.loads(
        _render_template(
            rel,
            {"chezmoi": {"homeDir": "/home/testuser", "hostname": "pelicano"}, "nanlabsToolkit": False},
        )
    )
    assert "client-engineering" not in {g["id"] for g in rendered_pelicano["project_groups"]}
    assert set(p["id"] for p in rendered_pelicano["projects"]) == set(expected_seven)
    pelicano_autos = {a["id"]: a for a in rendered_pelicano["automations"]}
    assert set(pelicano_autos.keys()) == expected_autos
    assert all(auto["enabled"] is False for auto in pelicano_autos.values())

    # 2. nanlabsToolkit = true (work host like hornero):
    #    omits all 7 personal projects and 10 personal automations, preserves client-engineering
    #    group + nanlabs project + all 7 engineering presets.
    rendered_work = _render_template(
        rel,
        {
            "chezmoi": {"homeDir": "/home/workuser"},
            "hostname": "hornero",
            "nanlabsToolkit": True,
        },
    )
    for pat in ("sk-", "ghp_", "LLM_", "api_key", "Bearer"):
        assert pat not in rendered_work

    work_data = json.loads(rendered_work)
    work_groups = {g["id"] for g in work_data["project_groups"]}
    work_projects = {p["id"] for p in work_data["projects"]}

    assert work_groups == {"client-engineering"}
    assert work_projects == {"nanlabs"}
    for personal_id in expected_seven:
        assert personal_id not in work_projects
    assert work_data["automations"] == []
    assert set(p["id"] for p in work_data["presets"]) == set(presets.keys())
    assert "ollama" not in rendered_work.lower()

    # 3. Static config fallback without nanlabsToolkit key
    legacy_hornero = json.loads(
        _render_template(rel, {"chezmoi": {"homeDir": "/home/testuser"}, "hostname": "hornero"})
    )
    assert {g["id"] for g in legacy_hornero["project_groups"]} == {"client-engineering"}
    assert {p["id"] for p in legacy_hornero["projects"]} == {"nanlabs"}
    assert legacy_hornero["automations"] == []

    legacy_colibri = json.loads(
        _render_template(rel, {"chezmoi": {"homeDir": "/home/testuser"}, "hostname": "colibri"})
    )
    assert "nanlabs" not in {p["id"] for p in legacy_colibri["projects"]}
    assert len(legacy_colibri["automations"]) == 13
    assert all(a["enabled"] is True for a in legacy_colibri["automations"])

    legacy_pelicano = json.loads(
        _render_template(rel, {"chezmoi": {"homeDir": "/home/testuser"}, "hostname": "pelicano"})
    )
    assert "nanlabs" not in {p["id"] for p in legacy_pelicano["projects"]}
    assert len(legacy_pelicano["automations"]) == 13
    assert all(a["enabled"] is False for a in legacy_pelicano["automations"])

    # 4. Special characters in homeDir are JSON-encoded safely via toJson
    special_home = r'/home/a"b\c'
    special_data = json.loads(
        _render_template(rel, {"chezmoi": {"homeDir": special_home}, "nanlabsToolkit": True})
    )
    assert (
        special_data["projects"][0]["target"]
        == f"{special_home}/.local/share/veasel/repos/github.com/ulises-jeremias/agent-toolkit"
    )

    # 5. tui-theme is owned by hornero-config theme sync (not dotfiles) and ai-tools wiring
    assert not (ROOT / "home/dot_config/veasel/tui-theme").exists()
    ai_tools_rendered = _render_template(
        "home/.chezmoiscripts/linux/run_onchange_after_install-ai-tools.sh.tmpl",
        {"osid": "linux-arch", "hostname": "colibri", "personal": True, "ephemeral": False, "headless": False},
    )
    assert "dots-veasel-sync" in ai_tools_rendered


def test_dots_veasel_sync_shellcheck_help_dry_run_and_apply(tmp_path: Path):
    script = ROOT / "home/dot_local/bin/executable_dots-veasel-sync"
    assert script.is_file()
    assert os.access(script, os.X_OK)

    shellcheck = shutil.which("shellcheck")
    if shellcheck:
        subprocess.run([shellcheck, str(script)], check=True)

    help_proc = subprocess.run(
        ["bash", str(script), "--help"],
        text=True,
        capture_output=True,
        check=True,
    )
    assert "--dry-run" in help_proc.stdout
    assert "--clone" in help_proc.stdout
    assert "--apply-only" in help_proc.stdout

    fake_home = tmp_path / "home"
    fake_bin = tmp_path / "bin"
    config_veasel = fake_home / ".config" / "veasel"
    xdg_data = tmp_path / "xdg-data"
    data_veasel = xdg_data / "veasel"
    config_veasel.mkdir(parents=True)
    fake_bin.mkdir()

    manifest = {
        "schema_version": 1,
        "project_groups": [],
        "projects": [
            {
                "id": "veasel",
                "name": "Veasel Labs",
                "repositories": [
                    {
                        "name": "veasel",
                        "path": str(data_veasel / "repos/github.com/veasel-labs/veasel"),
                        "remote_url": "https://github.com/veasel-labs/veasel.git",
                    }
                ],
            }
        ],
        "presets": [],
        "automations": [],
    }
    manifest_file = config_veasel / "veasel.manifest.json"
    manifest_file.write_text(json.dumps(manifest), encoding="utf-8")

    call_log = tmp_path / "veasel_calls.log"
    _install_fake_cli(fake_bin, "veasel", call_log)

    env = {
        "HOME": str(fake_home),
        "XDG_CONFIG_HOME": str(fake_home / ".config"),
        "XDG_DATA_HOME": str(xdg_data),
        "PATH": f"{fake_bin}:/usr/bin:/bin",
    }

    # 1. --dry-run must not write files or invoke veasel
    dry_proc = subprocess.run(
        ["bash", str(script), "--dry-run", "--clone"],
        env=env,
        text=True,
        capture_output=True,
        check=True,
    )
    assert "[dry-run]" in dry_proc.stdout
    assert not (data_veasel / "execution-policy.json").exists()
    assert not (data_veasel / "runtime-settings.json").exists()
    assert not call_log.exists()

    # 2. Seed partial runtime-settings.json to verify non-destructive merge of missing defaults
    data_veasel.mkdir(parents=True)
    (data_veasel / "runtime-settings.json").write_text(
        json.dumps({"architect_model": "custom-model"}),
        encoding="utf-8",
    )

    # 3. --apply-only honors XDG_DATA_HOME, writes defaults, merges missing keys, and applies manifest
    apply_proc = subprocess.run(
        ["bash", str(script), "--apply-only"],
        env=env,
        text=True,
        capture_output=True,
        check=True,
    )
    assert "WARN:" not in apply_proc.stderr

    exec_policy = json.loads((data_veasel / "execution-policy.json").read_text(encoding="utf-8"))
    assert exec_policy == {
        "allow_auto_edit": True,
        "allow_autonomous": False,
        "default_policy": "auto-edit",
    }
    runtime_settings = json.loads((data_veasel / "runtime-settings.json").read_text(encoding="utf-8"))
    assert runtime_settings["architect_model"] == "custom-model"
    assert runtime_settings["include_legacy_user_skill_roots"] is True
    assert runtime_settings["prompt_caching"] is True
    assert stat.S_IMODE((data_veasel / "execution-policy.json").stat().st_mode) == 0o600
    assert stat.S_IMODE((data_veasel / "runtime-settings.json").stat().st_mode) == 0o600

    calls = call_log.read_text(encoding="utf-8").splitlines()
    assert calls == [f"veasel manifest apply {manifest_file}"]

    # 4. Re-running with jq-only (no python3 on PATH) and complete configs must not warn on unchanged JSON
    if shutil.which("jq"):
        jq_only_bin = tmp_path / "jq-bin"
        jq_only_bin.mkdir()
        for tool in ("bash", "jq", "dirname", "mkdir", "mktemp", "chmod", "mv", "cat"):
            tool_path = shutil.which(tool)
            if tool_path:
                (jq_only_bin / tool).symlink_to(tool_path)
        (jq_only_bin / "veasel").symlink_to(fake_bin / "veasel")
        jq_env = dict(env)
        jq_env["PATH"] = str(jq_only_bin)
        jq_proc = subprocess.run(
            [str(jq_only_bin / "bash"), str(script), "--apply-only"],
            env=jq_env,
            text=True,
            capture_output=True,
            check=True,
        )
        assert "invalid or non-object JSON" not in jq_proc.stderr


def test_host_aware_veasel_templates_and_seeds():
    # 1. host-profile.json.tmpl renders distinct role profiles and gates ephemeral/non-personal hosts
    host_rel = "home/dot_config/veasel/host-profile.json.tmpl"
    colibri_raw = _render_template(
        host_rel,
        {"chezmoi": {"hostname": "colibri"}, "hostname": "colibri", "personal": True, "ephemeral": False},
    )
    assert ".ts.net" not in colibri_raw
    colibri = json.loads(colibri_raw)
    assert colibri["role"] == "hub"
    assert colibri["serve_bind"] == "127.0.0.1"
    assert colibri["serve_port"] == 4097
    assert colibri["tailscale_serve_hint"] == "tailscale serve --bg 4097"
    assert colibri["runner_labels"] == ["hub", "colibri", "linux", "x86_64", "personal", "oss"]
    assert colibri["nanlabs_isolated"] is False
    assert colibri["personal_projects_enabled"] is True
    assert colibri["personal_automations_enabled"] is True
    assert colibri["enabled_studios"] == ["engineering", "research", "personal-ops", "social-studio"]
    assert colibri["disabled_studios"] == ["creative-studio"]
    assert colibri["creative_mcps_enabled"] is False
    assert colibri["social_seed_enabled"] is True
    assert colibri["ui_preset"] == "workshop"

    pelicano_raw = _render_template(
        host_rel,
        {"chezmoi": {"hostname": "pelicano"}, "hostname": "pelicano", "personal": True, "ephemeral": False},
    )
    assert ".ts.net" not in pelicano_raw
    pelicano = json.loads(pelicano_raw)
    assert pelicano["role"] == "spoke-runner"
    assert pelicano["runner_labels"] == ["gpu", "creative", "audio", "personal"]
    assert "hub_url_hint" not in pelicano
    assert pelicano["offline_fallback"] is True
    assert pelicano["nanlabs_isolated"] is False
    assert pelicano["personal_projects_enabled"] is True
    assert pelicano["personal_automations_enabled"] is False
    assert pelicano["enabled_studios"] == [
        "engineering",
        "creative-studio",
        "social-studio",
        "research",
        "personal-ops",
    ]
    assert pelicano["disabled_studios"] == []
    assert pelicano["creative_mcps_enabled"] is True
    assert pelicano["social_seed_enabled"] is True
    assert pelicano["ui_preset"] == "workshop"

    # Also verify fallback to .chezmoi.hostname when top-level .hostname is absent (clean config)
    pelicano_fallback = json.loads(
        _render_template(
            host_rel,
            {"chezmoi": {"hostname": "pelicano"}, "personal": True, "ephemeral": False},
            extra_args=["--config", "/dev/null", "--config-format", "toml"],
        )
    )
    assert pelicano_fallback["role"] == "spoke-runner"
    assert "hub_url_hint" not in pelicano_fallback

    hornero_raw = _render_template(
        host_rel,
        {"chezmoi": {"hostname": "hornero"}, "hostname": "hornero", "personal": True, "ephemeral": False},
    )
    assert ".ts.net" not in hornero_raw
    hornero = json.loads(hornero_raw)
    assert hornero["role"] == "work-spoke"
    assert hornero["runner_labels"] == ["work", "hornero-qa", "nanlabs"]
    assert "hub_url_hint" not in hornero
    assert hornero["nanlabs_isolated"] is True
    assert hornero["personal_projects_enabled"] is False
    assert hornero["personal_automations_enabled"] is False
    assert hornero["enabled_studios"] == ["engineering", "research"]
    assert hornero["disabled_studios"] == ["creative-studio", "social-studio", "personal-ops"]
    assert hornero["creative_mcps_enabled"] is False
    assert hornero["social_seed_enabled"] is False
    assert hornero["ui_preset"] == "executive"

    standalone_personal = json.loads(
        _render_template(
            host_rel,
            {"hostname": "box", "personal": True, "ephemeral": False, "nanlabsToolkit": False},
        )
    )
    assert standalone_personal["ui_preset"] == "workshop"
    standalone_work = json.loads(
        _render_template(
            host_rel,
            {"hostname": "box", "personal": True, "ephemeral": False, "nanlabsToolkit": True},
        )
    )
    assert standalone_work["ui_preset"] == "executive"

    # Brand and personal-oss-brand intent allowlist include veasel-labs/veasel-self-hosted
    brand_rendered = _render_template(
        "home/dot_config/veasel/brands/ulises.yaml.tmpl",
        {"hostname": "colibri", "personal": True, "ephemeral": False},
    )
    assert "veasel-labs/veasel-self-hosted" in brand_rendered
    intent_rendered = json.loads(
        _render_template(
            "home/dot_config/veasel/intents/personal-oss-brand.json.tmpl",
            {"hostname": "colibri", "personal": True, "ephemeral": False},
        )
    )
    assert "veasel-labs/veasel-self-hosted" in intent_rendered["constraints"]["public_source_allowlist"]

    assert _render_template(host_rel, {"hostname": "colibri", "personal": False, "ephemeral": False}).strip() == ""
    assert _render_template(host_rel, {"hostname": "colibri", "personal": True, "ephemeral": True}).strip() == ""

    # 2. people.seed.json.tmpl renders all 15 Org Chart People cleanly
    people_rel = "home/dot_config/veasel/people.seed.json.tmpl"
    people_data = json.loads(
        _render_template(people_rel, {"personal": True, "ephemeral": False})
    )
    people = {p["id"]: p for p in people_data["people"]}
    expected_people = (
        "chief-of-staff",
        "staff-architect",
        "v-runtime-eng",
        "ui-craft-eng",
        "security-auditor",
        "swarm-worker",
        "hornero-os-lead",
        "science-researcher",
        "scaffolding-lead",
        "toolkit-curator",
        "creative-director",
        "av-producer",
        "community-manager",
        "oss-growth-researcher",
        "local-librarian",
    )
    assert set(people.keys()) == set(expected_people)
    for pid, p in people.items():
        assert p["spec"] == "agent-toolkit/person@1"
        assert p["goal"].strip()
        assert p["permission_mode"] in ("ask", "accept-edits")
        assert "-c" not in p["cli_flags"], f"{pid} must not use -c protocol flag"
    assert people["local-librarian"]["harness"] == "muse"
    assert people["local-librarian"]["preferred_provider"] == "muse"
    assert people["local-librarian"]["preferred_model"] == "muse-spark-1.3"
    assert people["staff-architect"]["preferred_provider"] == "agy"
    assert people["staff-architect"]["preferred_model"] == "claude-opus-5-5-high"
    assert people["staff-architect"]["cli_flags"] == []
    assert people["security-auditor"]["preferred_provider"] == "copilot-cli"
    assert people["security-auditor"]["preferred_model"] == "claude-sonnet-5.6"
    assert people["toolkit-curator"]["preferred_provider"] == "copilot-cli"
    assert people["toolkit-curator"]["preferred_model"] == "claude-sonnet-5.6"
    assert people["creative-director"]["preferred_provider"] == "agy"
    assert people["creative-director"]["preferred_model"] == "gemini-4-neon-high"
    assert people["creative-director"]["cli_flags"] == []
    assert people["ui-craft-eng"]["preferred_model"] == "composer-2.5"
    assert people["ui-craft-eng"]["permission_mode"] == "ask"
    assert people["swarm-worker"]["preferred_model"] == "gemini-4-hydrogen-low"
    assert people["av-producer"]["preferred_model"] == "gemini-4-neon-medium"
    assert people["chief-of-staff"]["cli_flags"] == ["--config", 'reasoning_effort="medium"']
    assert people["chief-of-staff"]["budget"] == {"max_tokens": 300000, "max_cost_usd": 2.5}
    assert people["v-runtime-eng"]["cli_flags"] == ["--config", 'model_reasoning_effort="medium"']
    creative_ids = {"creative-director", "av-producer", "community-manager"}
    for pid, p in people.items():
        if pid in creative_ids:
            assert p["studio_bindings"] == ["creative-studio", "social-studio"]
        elif pid == "oss-growth-researcher":
            assert p["studio_bindings"] == ["research", "social-studio"]
        else:
            assert p["studio_bindings"] == ["engineering"]

    # Verify oss-growth-inventory.json.tmpl renders for colibri/pelicano and omits hornero
    inv_rel = "home/dot_config/veasel/oss-growth-inventory.json.tmpl"
    inv_colibri = json.loads(
        _render_template(inv_rel, {"hostname": "colibri", "personal": True, "ephemeral": False})
    )
    assert inv_colibri["operations"]["authoritative_hub"] == "colibri"
    assert inv_colibri["operations"]["shadow_mode"] is True
    assert {p["id"] for p in inv_colibri["projects"]} >= {"veasel", "vlang", "vulpi", "hornero-os", "vlang-science", "witty"}
    assert _render_template(inv_rel, {"hostname": "hornero", "personal": True, "ephemeral": False}).strip() == ""
    assert _render_template(inv_rel, {"hostname": "colibri", "personal": False, "ephemeral": False}).strip() == ""
    assert _render_template(people_rel, {"personal": False, "ephemeral": False}).strip() == ""
    assert _render_template(people_rel, {"personal": True, "ephemeral": True}).strip() == ""

    # 3. creative-social-seed.json.tmpl renders fail-closed social policy + 3 pinned memories
    creative_rel = "home/dot_config/veasel/creative-social-seed.json.tmpl"
    creative_seed = json.loads(
        _render_template(creative_rel, {"personal": True, "ephemeral": False})
    )
    assert creative_seed["social_policy"] == {
        "require_approval": True,
        "blocked_patterns": ["nanlabs/*", "skypiea*", ".audit-private"],
        "paused": False,
    }
    memories = creative_seed["pinned_memories"]
    assert [m["id"] for m in memories] == [
        "creative-social-hub-brand-identity",
        "creative-social-hub-av-pipeline",
        "creative-social-hub-social-workflow",
    ]
    assert all(m["pinned"] is True for m in memories)
    assert _render_template(creative_rel, {"personal": False, "ephemeral": False}).strip() == ""
    assert _render_template(creative_rel, {"hostname": "hornero", "personal": True, "ephemeral": False}).strip() == ""

    # 4. systemd veasel-serve PATH drop-in was promoted upstream to veasel-serve.service
    assert not (ROOT / "home/dot_config/systemd/user/veasel-serve.service.d/path.conf.tmpl").exists()

    # 5. sync-veasel-ecosystem chezmoi script gates on linux-arch + personal + not ephemeral
    sync_tmpl = "home/.chezmoiscripts/linux/run_onchange_after_sync-veasel-ecosystem.sh.tmpl"
    sync_rendered = _render_template(
        sync_tmpl,
        {"osid": "linux-arch", "personal": True, "ephemeral": False},
    )
    assert 'dots-veasel-sync" --apply-only' in sync_rendered
    assert _render_template(sync_tmpl, {"osid": "linux-arch", "personal": False, "ephemeral": False}).strip() == ""
    assert _render_template(sync_tmpl, {"osid": "linux-arch", "personal": True, "ephemeral": True}).strip() == ""
    assert _render_template(sync_tmpl, {"osid": "darwin", "personal": True, "ephemeral": False}).strip() == ""


@pytest.mark.parametrize("backend_becomes_ready", [True, False])
def test_dots_veasel_sync_waits_for_backend_on_first_service_start(tmp_path: Path, backend_becomes_ready: bool):
    import http.server
    import threading

    fake_home = tmp_path / "home"
    fake_bin = tmp_path / "bin"
    config_veasel = fake_home / ".config" / "veasel"
    config_veasel.mkdir(parents=True)
    fake_bin.mkdir()
    (config_veasel / "host-profile.json").write_text(
        json.dumps({"hostname": "colibri", "role": "hub", "enabled_studios": ["engineering"]}),
        encoding="utf-8",
    )
    token_path = fake_home / ".local" / "share" / "veasel" / "api-token"
    _install_fake_cli(fake_bin, "veasel", tmp_path / "veasel_calls.log")
    _install_fake_cli(fake_bin, "sleep", tmp_path / "sleep_calls.log")
    systemctl = fake_bin / "systemctl"
    systemctl.write_text(
        "#!/usr/bin/env bash\n"
        'case "$*" in\n'
        f'  "--user show-environment") printf "HOME=%s\\n" "{fake_home}" ;;\n'
        f'  "--user is-active --quiet veasel-serve.service") [[ -f "{token_path}" ]] ;;\n'
        f'  "--user enable --now veasel-serve.service") printf "test-local-token-only\\n" > "{token_path}" ;;\n'
        "esac\n",
        encoding="utf-8",
    )
    systemctl.chmod(0o755)
    health_checks = []
    studio_writes = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def do_GET(self):
            if self.path != "/v1/health":
                self.send_error(404)
                return

            started = token_path.is_file()
            health_checks.append(started)
            self.send_response(200)
            self.end_headers()
            healthy = started and backend_becomes_ready and len(health_checks) > 1
            self.wfile.write(json.dumps({"healthy": healthy}).encode())

        def do_PATCH(self):
            studio_writes.append((self.path, self.headers.get("Authorization")))
            self.send_response(200)
            self.end_headers()

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            proc = subprocess.run(
                ["bash", str(ROOT / "home/dot_local/bin/executable_dots-veasel-sync"), "--apply-only"],
                env={
                    "HOME": str(fake_home),
                    "PATH": f"{fake_bin}:/usr/bin:/bin",
                    "VEASEL_PORT": str(server.server_port),
                },
                text=True,
                capture_output=True,
                check=True,
            )
        finally:
            server.shutdown()
            thread.join()

    if backend_becomes_ready:
        assert health_checks == [True, True]
        assert ("/v1/studios/engineering", "Bearer test-local-token-only") in studio_writes
        assert "Veasel sync complete." in proc.stdout
    else:
        assert health_checks == [True] * 5
        assert not studio_writes
        assert "did not report healthy after five attempts" in proc.stderr
        assert "Live API sync skipped." in proc.stdout
        assert "Veasel sync complete." not in proc.stdout


def test_dots_veasel_sync_upgrades_zero_defaults_creates_creative_dirs_and_syncs_live_api(tmp_path: Path):
    import http.server
    import threading

    script = ROOT / "home/dot_local/bin/executable_dots-veasel-sync"
    fake_home = tmp_path / "home"
    fake_bin = tmp_path / "bin"
    config_veasel = fake_home / ".config" / "veasel"
    xdg_data = tmp_path / "xdg-data"
    data_veasel = xdg_data / "veasel"
    workspace = data_veasel / "workspace"
    config_veasel.mkdir(parents=True)
    data_veasel.mkdir(parents=True)
    (config_veasel / "brands").mkdir(parents=True)
    (config_veasel / "intents").mkdir(parents=True)
    fake_bin.mkdir()

    # Render real templates for pelicano
    manifest_text = _render_template(
        "home/dot_config/veasel/veasel.manifest.json.tmpl",
        {"chezmoi": {"homeDir": str(fake_home), "hostname": "pelicano"}, "hostname": "pelicano", "nanlabsToolkit": False},
    )
    (config_veasel / "veasel.manifest.json").write_text(manifest_text, encoding="utf-8")
    (config_veasel / "host-profile.json").write_text(
        _render_template(
            "home/dot_config/veasel/host-profile.json.tmpl",
            {"chezmoi": {"hostname": "pelicano"}, "hostname": "pelicano", "personal": True, "ephemeral": False},
        ),
        encoding="utf-8",
    )
    (config_veasel / "people.seed.json").write_text(
        _render_template("home/dot_config/veasel/people.seed.json.tmpl", {"personal": True, "ephemeral": False}),
        encoding="utf-8",
    )
    (config_veasel / "creative-social-seed.json").write_text(
        _render_template("home/dot_config/veasel/creative-social-seed.json.tmpl", {"personal": True, "ephemeral": False}),
        encoding="utf-8",
    )
    (config_veasel / "brands" / "ulises.yaml").write_text(
        _render_template("home/dot_config/veasel/brands/ulises.yaml.tmpl", {"hostname": "pelicano", "personal": True, "ephemeral": False}),
        encoding="utf-8",
    )
    for intent_name in ("hornero-flagship-launch", "personal-oss-brand", "vulpi-vlang-showcase"):
        (config_veasel / "intents" / f"{intent_name}.json").write_text(
            _render_template(
                f"home/dot_config/veasel/intents/{intent_name}.json.tmpl",
                {"hostname": "pelicano", "personal": True, "ephemeral": False},
            ),
            encoding="utf-8",
        )

    # Seed runtime-settings.json with deprecated model + zero/empty defaults plus a non-empty user override
    (data_veasel / "runtime-settings.json").write_text(
        json.dumps(
            {
                "architect_model": "claude-opus-5-5",
                "editor_model": "custom-editor-model",
                "parent_token_budget": 0,
                "child_token_budget": 0,
                "parent_cost_budget_usd": 0,
                "child_cost_budget_usd": 0,
                "mcp_lazy_discovery": False,
                "mcp_lazy_threshold": 0,
                "include_legacy_user_skill_roots": False,
                "sandbox_provider": "bwrap",
            }
        ),
        encoding="utf-8",
    )

    # Seed duplicate legacy MCP entries (kdenlive, blender) + unified plugin directories
    (data_veasel / "mcp-servers.json").write_text(
        json.dumps(
            {
                "servers": {
                    "kdenlive": {
                        "transport": "stdio",
                        "command": "/usr/local/bin/kdenlive-mcp",
                        "args": [],
                        "env": {"KDENLIVE_MCP_ALLOWED_ROOTS": str(fake_home / "Videos")},
                    },
                    "blender": {
                        "transport": "stdio",
                        "command": "/usr/local/bin/blender-mcp",
                        "args": [],
                        "env": {},
                    },
                    "inkscape": {
                        "transport": "stdio",
                        "command": "/usr/local/bin/inkscape-mcp",
                        "args": [],
                        "env": {},
                    },
                }
            }
        ),
        encoding="utf-8",
    )
    unified_plugins = xdg_data / "agent-toolkits" / "agent-toolkit" / "plugins"
    for p_name in (
        "agent-toolkit-core",
        "agent-toolkit-agents",
        "agent-toolkit-craft",
        "agent-toolkit-forge",
        "agent-toolkit-creative-studio",
        "agent-toolkit-social-studio",
    ):
        (unified_plugins / p_name).mkdir(parents=True)

    call_log = tmp_path / "veasel_calls.log"
    veasel_stub = fake_bin / "veasel"
    veasel_stub.write_text(
        "#!/usr/bin/env bash\n"
        f'printf "veasel %s\\n" "$*" >> "{call_log}"\n'
        'if [[ "$1 $2 $3" == "plugins links list" ]]; then\n'
        '  echo \'{"links":[{"name":"agent-toolkit-creative-studio"},{"name":"agent-toolkit-social-studio"}]}\'\n'
        "fi\n",
        encoding="utf-8",
    )
    veasel_stub.chmod(veasel_stub.stat().st_mode | stat.S_IXUSR)

    env = {
        "HOME": str(fake_home),
        "XDG_CONFIG_HOME": str(fake_home / ".config"),
        "XDG_DATA_HOME": str(xdg_data),
        "PATH": f"{fake_bin}:/usr/bin:/bin",
        "VEASEL_PORT": "59999",
    }

    # 1. Offline backend run: upgrades zero defaults, preserves custom overrides, creates CreativeStudio dirs,
    #    deduplicates MCPs, writes 14 disk people records, runs manifest/studios/plugins, and warns cleanly.
    offline_proc = subprocess.run(
        ["bash", str(script), "--apply-only"],
        env=env,
        text=True,
        capture_output=True,
        check=True,
    )
    assert "WARN: Veasel backend not reachable" in offline_proc.stderr

    rt = json.loads((data_veasel / "runtime-settings.json").read_text(encoding="utf-8"))
    assert rt["architect_model"] == "claude-opus-5-5-high"
    assert rt["editor_model"] == "custom-editor-model"
    assert rt["parent_token_budget"] == 1200000
    assert rt["child_token_budget"] == 300000
    assert rt["parent_cost_budget_usd"] == 15.0
    assert rt["child_cost_budget_usd"] == 2.5
    assert rt["mcp_lazy_discovery"] is True
    assert rt["mcp_lazy_threshold"] == 16
    assert rt["include_legacy_user_skill_roots"] is True
    assert rt["sandbox_provider"] == "bwrap"

    mcp_servers = json.loads((data_veasel / "mcp-servers.json").read_text(encoding="utf-8"))["servers"]
    assert set(mcp_servers.keys()) == {"kdenlive-mcp", "blender-mcp", "inkscape"}
    assert mcp_servers["kdenlive-mcp"]["env"]["KDENLIVE_MCP_ALLOWED_ROOTS"] == str(fake_home / "CreativeStudio")

    for subdir in ("kdenlive", "blender", "reaper", "assets", "renders", "social-drafts"):
        assert (fake_home / "CreativeStudio" / subdir).is_dir()
    assert (fake_home / "Videos").is_dir()

    people_files = sorted(p.name for p in (workspace / "people").glob("*.json"))
    assert len(people_files) == 15
    assert (workspace / "brands" / "ulises.yaml").is_file()
    intent_files = sorted(p.name for p in (workspace / "intents").glob("*.json"))
    assert intent_files == [
        "hornero-flagship-launch.json",
        "personal-oss-brand.json",
        "vulpi-vlang-showcase.json",
    ]
    librarian_disk = json.loads((workspace / "people" / "local-librarian.json").read_text(encoding="utf-8"))
    assert librarian_disk["spec"] == "agent-toolkit/person@1"
    assert "harness" not in librarian_disk
    assert "reports_to" not in librarian_disk

    veasel_calls = call_log.read_text(encoding="utf-8").splitlines()
    for studio_id in ("engineering", "creative-studio", "social-studio", "research", "personal-ops"):
        assert f"veasel studios enable {studio_id}" in veasel_calls
    assert (
        f"veasel studios setup creative-studio --creative-root {fake_home}/CreativeStudio --allow-community --apply"
        in veasel_calls
    )
    for global_plugin in ("agent-toolkit-core", "agent-toolkit-agents", "agent-toolkit-craft", "agent-toolkit-forge"):
        assert f"veasel plugins links add --replace --scope global {unified_plugins}/{global_plugin}" in veasel_calls
    assert (
        f"veasel plugins links add --replace --scope project --project creative-social-hub {unified_plugins}/agent-toolkit-creative-studio"
        in veasel_calls
    )
    assert (
        f"veasel plugins links add --replace --scope project --project creative-social-hub --social-only {unified_plugins}/agent-toolkit-social-studio"
        in veasel_calls
    )

    # 2. Live HTTP server test: verifies Bearer auth, social-policy, 3 pinned memories, 14 people,
    #    5 studios, 3 autopilots, and 4 governance budgets (both initial POST and idempotent PUT re-sync).
    recorded = []
    state = {"autopilots": [], "budgets": []}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def _send_json(self, code: int, payload: dict):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/v1/health":
                self._send_json(200, {"healthy": True, "status": "ok"})
                return
            if self.path == "/v1/autopilots":
                self._send_json(200, {"autopilots": state["autopilots"]})
                return
            if self.path == "/v1/governance/budgets":
                self._send_json(200, {"ok": True, "policies": state["budgets"]})
                return
            if self.path.startswith("/v1/intents"):
                recorded.append(("GET", self.path, self.headers.get("Authorization"), {}))
                self._send_json(200, {"intents": []})
                return
            if self.path.startswith("/v1/social/brands"):
                recorded.append(("GET", self.path, self.headers.get("Authorization"), {}))
                self._send_json(200, {"brands": []})
                return
            self.send_response(404)
            self.end_headers()

        def _handle_write(self, method: str):
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            data = json.loads(raw)
            recorded.append((method, self.path, self.headers.get("Authorization"), data))
            if method == "PUT" and self.path.startswith("/v1/people/"):
                self.send_response(404)
                self.end_headers()
                return
            if method == "POST" and self.path == "/v1/autopilots":
                ap_id = f"ap-{len(state['autopilots']) + 1}"
                state["autopilots"].append({"id": ap_id, **data})
                self._send_json(201, {"autopilot": {"id": ap_id, **data}})
                return
            if method == "POST" and self.path == "/v1/governance/budgets":
                pol_id = f"bp-{len(state['budgets']) + 1}"
                state["budgets"].append({"id": pol_id, **data})
                self._send_json(201, {"ok": True, "policy": {"id": pol_id, **data}})
                return
            self._send_json(200, {"ok": True})

        def do_PUT(self):
            self._handle_write("PUT")

        def do_POST(self):
            self._handle_write("POST")

        def do_PATCH(self):
            self._handle_write("PATCH")

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        (data_veasel / "api-token").write_text("test-local-token-only\n", encoding="utf-8")
        live_env = dict(env)
        live_env["VEASEL_PORT"] = str(port)
        live_proc = subprocess.run(
            ["bash", str(script), "--apply-only"],
            env=live_env,
            text=True,
            capture_output=True,
            check=True,
        )
        assert "WARN:" not in live_proc.stderr

        # Second run verifies idempotent PUT updates for autopilots and budgets
        recorded_before_rerun = len(recorded)
        rerun_proc = subprocess.run(
            ["bash", str(script), "--apply-only"],
            env=live_env,
            text=True,
            capture_output=True,
            check=True,
        )
        assert "WARN:" not in rerun_proc.stderr
        rerun_calls = recorded[recorded_before_rerun:]

        # Third run with systemctl stub + mutated mcp-servers.json verifies veasel-serve.service restart
        systemctl_log = tmp_path / "systemctl_calls.log"
        systemctl_stub = fake_bin / "systemctl"
        systemctl_stub.write_text(
            "#!/usr/bin/env bash\n"
            f'printf "systemctl %s\\n" "$*" >> "{systemctl_log}"\n'
            'if [[ "$*" == *"show-environment"* ]]; then\n'
            f'  printf "HOME=%s\\n" "{fake_home}"\n'
            "  exit 0\n"
            "fi\n"
            "exit 0\n",
            encoding="utf-8",
        )
        systemctl_stub.chmod(systemctl_stub.stat().st_mode | stat.S_IXUSR)

        (data_veasel / "mcp-servers.json").write_text(
            json.dumps({"servers": {"kdenlive": {"command": "/usr/local/bin/kdenlive-mcp"}}}),
            encoding="utf-8",
        )
        subprocess.run(["bash", str(script), "--apply-only"], env=live_env, text=True, capture_output=True, check=True)
        sys_calls_1 = systemctl_log.read_text(encoding="utf-8").splitlines()
        assert "systemctl --user restart veasel-serve.service" in sys_calls_1

        # Fourth run with unchanged mcp-servers.json and ui-preset.conf must NOT restart veasel-serve.service
        systemctl_log.unlink()
        subprocess.run(["bash", str(script), "--apply-only"], env=live_env, text=True, capture_output=True, check=True)
        sys_calls_2 = systemctl_log.read_text(encoding="utf-8").splitlines()
        assert "systemctl --user restart veasel-serve.service" not in sys_calls_2

        # Fifth run switching ui_preset in host-profile.json writes drop-in, daemon-reloads, and restarts veasel-serve
        hp_path = config_veasel / "host-profile.json"
        hp_data = json.loads(hp_path.read_text(encoding="utf-8"))
        hp_data["ui_preset"] = "executive"
        hp_path.write_text(json.dumps(hp_data), encoding="utf-8")
        systemctl_log.unlink()
        subprocess.run(["bash", str(script), "--apply-only"], env=live_env, text=True, capture_output=True, check=True)
        dropin_path = fake_home / ".config" / "systemd" / "user" / "veasel-serve.service.d" / "ui-preset.conf"
        assert dropin_path.is_file()
        assert 'Environment="VEASEL_UI_PRESET=executive"' in dropin_path.read_text(encoding="utf-8")
        sys_calls_3 = systemctl_log.read_text(encoding="utf-8").splitlines()
        assert "systemctl --user daemon-reload" in sys_calls_3
        assert "systemctl --user restart veasel-serve.service" in sys_calls_3
    finally:
        server.shutdown()
        server.server_close()

    first_calls = recorded[:recorded_before_rerun]
    assert all(auth == "Bearer test-local-token-only" for _, _, auth, _ in recorded)
    policy_calls = [item for item in first_calls if item[0] == "PUT" and item[1] == "/v1/social-policy"]
    assert len(policy_calls) == 1
    assert policy_calls[0][3]["require_approval"] is True
    memory_calls = [item for item in first_calls if item[0] == "POST" and item[1] == "/v1/projects/creative-social-hub/memories"]
    assert len(memory_calls) == 3
    people_posts = [item for item in first_calls if item[0] == "POST" and item[1].startswith("/v1/people?")]
    assert len(people_posts) == 15
    studio_patches = {item[1]: item[3] for item in first_calls if item[0] == "PATCH" and item[1].startswith("/v1/studios/")}
    assert len(studio_patches) == 5
    assert studio_patches["/v1/studios/creative-studio"]["creative_root"] == str(fake_home / "CreativeStudio")
    assert studio_patches["/v1/studios/creative-studio"]["mcp_refs"] == ["kdenlive-mcp", "blender-mcp"]
    assert studio_patches["/v1/studios/social-studio"]["default_policy"] == "ask"
    ap_posts = [item for item in first_calls if item[0] == "POST" and item[1] == "/v1/autopilots"]
    assert len(ap_posts) == 13
    assert all(
        item[3]["mode"] == "spawn_session"
        and item[3]["timezone"] == "UTC"
        and item[3]["permission_mode"] in ("plan", "accept-edits")
        and item[3]["enabled"] is False
        for item in ap_posts
    )
    ap_by_name = {item[3]["name"]: item[3] for item in ap_posts}
    assert ap_by_name["Veasel Multi-Repo OSS Issue Triage"]["permission_mode"] == "accept-edits"
    assert ap_by_name["Veasel Manifest & Studio Drift Check"]["permission_mode"] == "plan"
    assert ap_by_name["Weekly Repo & CI Health Report"]["permission_mode"] == "plan"
    assert ap_by_name["Release-to-Launch-Pack Draft Generator"]["permission_mode"] == "accept-edits"
    budget_posts = [item for item in first_calls if item[0] == "POST" and item[1] == "/v1/governance/budgets"]
    assert [(b[3]["scope_kind"], b[3]["scope_id"]) for b in budget_posts] == [
        ("org", "ulises"),
        ("team", "engineering"),
        ("team", "creative-social"),
        ("person", "ulises"),
    ]

    assert not any(item[0] == "POST" and item[1] in ("/v1/autopilots", "/v1/governance/budgets") for item in rerun_calls)
    ap_puts = [item for item in rerun_calls if item[0] == "PUT" and item[1].startswith("/v1/autopilots/")]
    assert len(ap_puts) == 13
    budget_puts = [item for item in rerun_calls if item[0] == "PUT" and item[1] == "/v1/governance/budgets"]
    assert len(budget_puts) == 4
    assert all("id" in item[3] for item in budget_puts)

    # 3. Verify jq-only zero-default upgrade path if jq is installed
    if shutil.which("jq"):
        jq_only_bin = tmp_path / "jq-bin"
        jq_only_bin.mkdir()
        for tool in ("bash", "jq", "dirname", "mkdir", "mktemp", "chmod", "mv", "cat"):
            tool_path = shutil.which(tool)
            if tool_path:
                (jq_only_bin / tool).symlink_to(tool_path)
        (jq_only_bin / "veasel").symlink_to(fake_bin / "veasel")
        (data_veasel / "runtime-settings.json").write_text(
            json.dumps(
                {
                    "architect_model": "claude-opus-4-6",
                    "parent_token_budget": 0,
                    "include_legacy_user_skill_roots": False,
                    "editor_model": "keep-me",
                }
            ),
            encoding="utf-8",
        )
        jq_env = dict(env)
        jq_env["PATH"] = str(jq_only_bin)
        subprocess.run(
            [str(jq_only_bin / "bash"), str(script), "--apply-only"],
            env=jq_env,
            text=True,
            capture_output=True,
            check=True,
        )
        jq_rt = json.loads((data_veasel / "runtime-settings.json").read_text(encoding="utf-8"))
        assert jq_rt["architect_model"] == "claude-opus-5-5-high"
        assert jq_rt["editor_model"] == "keep-me"
        assert jq_rt["parent_token_budget"] == 1200000
        assert jq_rt["include_legacy_user_skill_roots"] is True


def test_dots_veasel_sync_three_host_zero_duplication_topology(tmp_path: Path):
    import http.server
    import threading

    script = ROOT / "home/dot_local/bin/executable_dots-veasel-sync"

    def run_host_sync(
        host: str,
        *,
        nanlabs_toolkit: bool,
        seed_stale_creative: bool = False,
        seed_client_overlay: bool = False,
        initial_autopilots: list[dict] | None = None,
    ):
        host_root = tmp_path / host
        fake_home = host_root / "home"
        fake_bin = host_root / "bin"
        config_veasel = fake_home / ".config" / "veasel"
        xdg_data = host_root / "xdg-data"
        data_veasel = xdg_data / "veasel"
        config_veasel.mkdir(parents=True)
        data_veasel.mkdir(parents=True)
        fake_bin.mkdir()

        manifest_text = _render_template(
            "home/dot_config/veasel/veasel.manifest.json.tmpl",
            {
                "chezmoi": {"homeDir": str(fake_home), "hostname": host},
                "hostname": host,
                "nanlabsToolkit": nanlabs_toolkit,
            },
        )
        (config_veasel / "veasel.manifest.json").write_text(manifest_text, encoding="utf-8")
        (config_veasel / "host-profile.json").write_text(
            _render_template(
                "home/dot_config/veasel/host-profile.json.tmpl",
                {"chezmoi": {"hostname": host}, "hostname": host, "personal": True, "ephemeral": False},
            ),
            encoding="utf-8",
        )
        (config_veasel / "people.seed.json").write_text(
            _render_template("home/dot_config/veasel/people.seed.json.tmpl", {"personal": True, "ephemeral": False}),
            encoding="utf-8",
        )
        creative_seed_text = _render_template(
            "home/dot_config/veasel/creative-social-seed.json.tmpl",
            {"hostname": host, "personal": True, "ephemeral": False},
        )
        if creative_seed_text.strip():
            (config_veasel / "creative-social-seed.json").write_text(creative_seed_text, encoding="utf-8")
        elif seed_stale_creative:
            (config_veasel / "creative-social-seed.json").write_text(
                _render_template(
                    "home/dot_config/veasel/creative-social-seed.json.tmpl",
                    {"hostname": "pelicano", "personal": True, "ephemeral": False},
                ),
                encoding="utf-8",
            )

        if seed_client_overlay:
            (data_veasel / "client-engineering.manifest.json").write_text(
                json.dumps({"schema_version": 1, "projects": [{"id": "local-client-demo", "group_id": "client-engineering"}]}),
                encoding="utf-8",
            )

        # Pre-seed an engineering MCP server to verify non-creative hosts do not inject creative MCPs
        (data_veasel / "mcp-servers.json").write_text(
            json.dumps({"servers": {"eng-mcp": {"transport": "stdio", "command": "eng-mcp"}}}),
            encoding="utf-8",
        )

        unified_plugins = xdg_data / "agent-toolkits" / "agent-toolkit" / "plugins"
        for p_name in (
            "agent-toolkit-core",
            "agent-toolkit-agents",
            "agent-toolkit-craft",
            "agent-toolkit-forge",
            "agent-toolkit-creative-studio",
            "agent-toolkit-social-studio",
        ):
            (unified_plugins / p_name).mkdir(parents=True)

        call_log = host_root / "veasel_calls.log"
        _install_fake_cli(fake_bin, "veasel", call_log)

        recorded = []
        state = {"autopilots": list(initial_autopilots or []), "budgets": []}

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                return

            def _send_json(self, code: int, payload: dict):
                body = json.dumps(payload).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == "/v1/health":
                    self._send_json(200, {"healthy": True, "status": "ok"})
                    return
                if self.path == "/v1/autopilots":
                    self._send_json(200, {"autopilots": state["autopilots"]})
                    return
                if self.path == "/v1/governance/budgets":
                    self._send_json(200, {"ok": True, "policies": state["budgets"]})
                    return
                self.send_response(404)
                self.end_headers()

            def _handle_write(self, method: str):
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf-8") if length else "{}"
                data = json.loads(raw)
                recorded.append((method, self.path, data))
                if method == "PUT" and self.path.startswith("/v1/people/"):
                    self.send_response(404)
                    self.end_headers()
                    return
                self._send_json(200, {"ok": True})

            def do_PUT(self):
                self._handle_write("PUT")

            def do_POST(self):
                self._handle_write("POST")

            def do_PATCH(self):
                self._handle_write("PATCH")

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            (data_veasel / "api-token").write_text("test-local-token-only\n", encoding="utf-8")
            env = {
                "HOME": str(fake_home),
                "XDG_CONFIG_HOME": str(fake_home / ".config"),
                "XDG_DATA_HOME": str(xdg_data),
                "PATH": f"{fake_bin}:/usr/bin:/bin",
                "VEASEL_PORT": str(port),
            }
            proc = subprocess.run(
                ["bash", str(script), "--apply-only"],
                env=env,
                text=True,
                capture_output=True,
                check=True,
            )
            assert "WARN:" not in proc.stderr
        finally:
            server.shutdown()
            server.server_close()

        return {
            "home": fake_home,
            "data_veasel": data_veasel,
            "veasel_calls": call_log.read_text(encoding="utf-8").splitlines(),
            "recorded": recorded,
        }

    # 1. colibri (hub): 10 enabled automations, social-studio draft-only, creative-studio disabled, prunes stale creative MCPs
    colibri = run_host_sync("colibri", nanlabs_toolkit=False, seed_stale_creative=True)
    colibri_ap_posts = [d for m, p, d in colibri["recorded"] if m == "POST" and p == "/v1/autopilots"]
    assert len(colibri_ap_posts) == 13
    assert all(ap["enabled"] is True for ap in colibri_ap_posts)
    colibri_studios = {p: d for m, p, d in colibri["recorded"] if m == "PATCH" and p.startswith("/v1/studios/")}
    assert colibri_studios["/v1/studios/engineering"]["enabled"] is True
    assert colibri_studios["/v1/studios/research"]["enabled"] is True
    assert colibri_studios["/v1/studios/personal-ops"]["enabled"] is True
    assert colibri_studios["/v1/studios/social-studio"]["enabled"] is True
    assert colibri_studios["/v1/studios/creative-studio"]["enabled"] is False
    assert "veasel studios disable creative-studio" in colibri["veasel_calls"]
    assert not any("links add" in c and "agent-toolkit-creative-studio" in c for c in colibri["veasel_calls"])
    assert "veasel plugins links remove agent-toolkit-creative-studio" in colibri["veasel_calls"]
    assert any("links add" in c and "agent-toolkit-social-studio" in c for c in colibri["veasel_calls"])
    colibri_mcps = json.loads((colibri["data_veasel"] / "mcp-servers.json").read_text(encoding="utf-8"))["servers"]
    assert set(colibri_mcps.keys()) == {"eng-mcp"}
    assert any(m == "PUT" and p == "/v1/social-policy" for m, p, _ in colibri["recorded"])
    colibri_dropin = colibri["home"] / ".config" / "systemd" / "user" / "veasel-serve.service.d" / "ui-preset.conf"
    assert colibri_dropin.is_file()
    assert 'Environment="VEASEL_UI_PRESET=workshop"' in colibri_dropin.read_text(encoding="utf-8")

    # 2. hornero (work-spoke): 0 personal projects/automations, client-engineering overlay applied,
    #    engineering+research only, no creative/social seeding or creative MCPs, disables stale personal autopilots.
    hornero = run_host_sync(
        "hornero",
        nanlabs_toolkit=True,
        seed_stale_creative=True,
        seed_client_overlay=True,
        initial_autopilots=[
            {"id": "stale-oss", "project_id": "veasel", "name": "Veasel Multi-Repo OSS Issue Triage", "enabled": True},
            {"id": "client-job", "project_id": "local-client-demo", "name": "Client CI Check", "enabled": True},
        ],
    )
    assert f"veasel manifest apply {hornero['data_veasel'] / 'client-engineering.manifest.json'}" in hornero["veasel_calls"]
    assert not (hornero["home"] / "CreativeStudio").exists()
    assert not (hornero["home"] / "Videos").exists()
    hornero_mcps = json.loads((hornero["data_veasel"] / "mcp-servers.json").read_text(encoding="utf-8"))["servers"]
    assert set(hornero_mcps.keys()) == {"eng-mcp"}
    assert "veasel studios enable engineering" in hornero["veasel_calls"]
    assert "veasel studios enable research" in hornero["veasel_calls"]
    assert "veasel studios disable creative-studio" in hornero["veasel_calls"]
    assert "veasel studios disable social-studio" in hornero["veasel_calls"]
    assert not any("links add" in c and "agent-toolkit-creative-studio" in c for c in hornero["veasel_calls"])
    assert not any("links add" in c and "agent-toolkit-social-studio" in c for c in hornero["veasel_calls"])
    assert "veasel plugins links remove agent-toolkit-creative-studio" in hornero["veasel_calls"]
    assert "veasel plugins links remove agent-toolkit-social-studio" in hornero["veasel_calls"]
    assert not any(p == "/v1/social-policy" for _, p, _ in hornero["recorded"])
    assert not any("/memories" in p for _, p, _ in hornero["recorded"])
    hornero_studios = {p: d for m, p, d in hornero["recorded"] if m == "PATCH" and p.startswith("/v1/studios/")}
    assert hornero_studios["/v1/studios/engineering"]["enabled"] is True
    assert hornero_studios["/v1/studios/research"]["enabled"] is True
    assert hornero_studios["/v1/studios/creative-studio"]["enabled"] is False
    assert hornero_studios["/v1/studios/social-studio"]["enabled"] is False
    assert hornero_studios["/v1/studios/personal-ops"]["enabled"] is False
    assert not any(m == "POST" and p == "/v1/autopilots" for m, p, _ in hornero["recorded"])
    ap_puts = [(p, d) for m, p, d in hornero["recorded"] if m == "PUT" and p.startswith("/v1/autopilots/")]
    assert ap_puts == [
        (
            "/v1/autopilots/stale-oss",
            {"project_id": "veasel", "name": "Veasel Multi-Repo OSS Issue Triage", "enabled": False},
        )
    ]
    # Verify People disk records on hornero: 14 files, no top-level "harness" field
    people_dir = hornero["data_veasel"] / "workspace" / "people"
    people_files = sorted(people_dir.glob("*.json"))
    assert len(people_files) == 15
    for pf in people_files:
        rec = json.loads(pf.read_text(encoding="utf-8"))
        assert "harness" not in rec
    hornero_dropin = hornero["home"] / ".config" / "systemd" / "user" / "veasel-serve.service.d" / "ui-preset.conf"
    assert hornero_dropin.is_file()
    assert 'Environment="VEASEL_UI_PRESET=executive"' in hornero_dropin.read_text(encoding="utf-8")
    hornero_res = hornero["home"] / ".config" / "systemd" / "user" / "veasel-serve.service.d" / "resources.conf"
    assert hornero_res.is_file()
    assert "MemoryMax=2G" in hornero_res.read_text(encoding="utf-8")


def test_veasel_m4_files_have_zero_secrets_and_zero_em_dashes():
    checked_files = (
        "home/.chezmoiignore.tmpl",
        "home/dot_config/veasel/host-profile.json.tmpl",
        "home/dot_config/veasel/veasel.manifest.json.tmpl",
        "home/dot_config/veasel/people.seed.json.tmpl",
        "home/dot_config/veasel/creative-social-seed.json.tmpl",
        "home/dot_config/veasel/oss-growth-inventory.json.tmpl",
        "home/dot_config/veasel/brands/ulises.yaml.tmpl",
        "home/dot_config/veasel/intents/hornero-flagship-launch.json.tmpl",
        "home/dot_config/veasel/intents/personal-oss-brand.json.tmpl",
        "home/dot_config/veasel/intents/vulpi-vlang-showcase.json.tmpl",
        "home/dot_local/bin/executable_dots-veasel-sync",
        "home/dot_local/bin/executable_dots-growth-ops",
        "home/dot_local/bin/executable_dots-creative-setup",
        "home/dot_local/bin/executable_vtl-smoke",
        "home/.chezmoiscripts/linux/run_onchange_after_sync-veasel-ecosystem.sh.tmpl",
    )
    secret_patterns = ("sk-" + "ant-", "sk-" + "proj-", "ghp" + "_", "github_pat" + "_", "xoxb" + "-", "AKIA", "AIzaSy")
    for rel in (*checked_files, "tests/test_ai_and_creative_tooling.py"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "\u2014" not in text, f"unexpected em-dash in {rel}"
        if rel != "tests/test_ai_and_creative_tooling.py":
            assert ".ts.net" not in text, f"unexpected tailnet domain in {rel}"
            for pat in secret_patterns:
                assert pat not in text, f"unexpected secret pattern {pat!r} in {rel}"
    for rel in (
        "home/dot_config/veasel/host-profile.json.tmpl",
        "home/dot_config/veasel/veasel.manifest.json.tmpl",
        "home/dot_config/veasel/creative-social-seed.json.tmpl",
        "home/dot_local/bin/executable_dots-veasel-sync",
        "home/dot_local/bin/executable_dots-creative-setup",
    ):
        assert "ollama" not in (ROOT / rel).read_text(encoding="utf-8").lower(), f"unexpected ollama reference in {rel}"


def test_colibri_hub_and_pelicano_remote_templates_and_hornero_isolation(tmp_path):
    tailscale_rel = "home/dot_config/systemd/user/veasel-serve.service.d/tailscale-hub.conf.tmpl"
    hub_bin_rel = "home/dot_local/bin/executable_veasel-hub.tmpl"
    desktop_rel = "home/dot_local/share/applications/veasel-hub-colibri.desktop.tmpl"
    ignore_rel = "home/.chezmoiignore.tmpl"
    sync_script_rel = "home/.chezmoiscripts/linux/run_onchange_after_sync-veasel-ecosystem.sh.tmpl"

    # Zero em-dashes, en-dashes, or hardcoded secrets in new templates
    secret_patterns = ("sk-" + "ant-", "sk-" + "proj-", "ghp" + "_", "github_pat" + "_", "xoxb" + "-", "AKIA", "AIzaSy")
    for rel in (tailscale_rel, hub_bin_rel, desktop_rel):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "\u2014" not in text, f"unexpected em-dash in {rel}"
        assert "\u2013" not in text, f"unexpected en-dash in {rel}"
        for pat in secret_patterns:
            assert pat not in text, f"unexpected secret pattern {pat!r} in {rel}"

    # colibri: gets VEASEL_WEB_DIR drop-in + veasel-hub CLI + web dir mkdir in sync script, NO desktop launcher
    colibri_data = {"hostname": "colibri", "personal": True, "ephemeral": False, "headless": False, "osid": "linux-arch"}
    colibri_dropin = _render_template(tailscale_rel, colibri_data)
    assert 'Environment="VEASEL_SELF_HOSTED=1"' in colibri_dropin
    assert 'Environment="VEASEL_PUBLIC_URL=https://colibri.tail25a61e.ts.net"' in colibri_dropin
    assert 'Environment="VEASEL_WEB_DIR=%h/.local/share/veasel/web"' in colibri_dropin

    colibri_hub_bin = _render_template(hub_bin_rel, colibri_data)
    assert "#!/usr/bin/env bash" in colibri_hub_bin
    assert "https://colibri.tail25a61e.ts.net" in colibri_hub_bin

    assert _render_template(desktop_rel, colibri_data).strip() == ""

    colibri_sync_script = _render_template(sync_script_rel, colibri_data)
    assert 'mkdir -p "${HOME}/.local/share/veasel/web"' in colibri_sync_script
    assert "systemctl --user restart veasel-serve.service" in colibri_sync_script

    colibri_ignore = _render_template(ignore_rel, colibri_data)
    assert "tailscale-hub.conf" not in colibri_ignore
    assert ".local/bin/veasel-hub" not in colibri_ignore
    assert "veasel-hub-colibri.desktop" in colibri_ignore

    # pelicano: gets veasel-hub CLI + desktop launcher with resolved Exec path, NO tailscale-hub drop-in
    pelicano_data = {"hostname": "pelicano", "personal": True, "ephemeral": False, "headless": False, "osid": "linux-arch"}
    assert _render_template(tailscale_rel, pelicano_data).strip() == ""

    pelicano_hub_bin = _render_template(hub_bin_rel, pelicano_data)
    assert "#!/usr/bin/env bash" in pelicano_hub_bin
    assert "veasel auth login --server" in pelicano_hub_bin

    pelicano_desktop = _render_template(desktop_rel, pelicano_data)
    assert "Name=Veasel Hub (Colibri)" in pelicano_desktop
    assert "Comment=Connect to the always-on Veasel Hub on Colibri over Tailscale" in pelicano_desktop
    assert f"Exec={Path.home()}/.local/bin/veasel-hub" in pelicano_desktop
    assert "%h" not in pelicano_desktop
    assert "Icon=veasel-desktop" in pelicano_desktop
    assert "Categories=Development;IDE;" in pelicano_desktop

    pelicano_sync_script = _render_template(sync_script_rel, pelicano_data)
    assert 'mkdir -p "${HOME}/.local/share/veasel/web"' not in pelicano_sync_script
    assert "systemctl --user restart veasel-serve.service" not in pelicano_sync_script

    pelicano_ignore = _render_template(ignore_rel, pelicano_data)
    assert "tailscale-hub.conf" in pelicano_ignore
    assert ".local/bin/veasel-hub" not in pelicano_ignore
    assert "veasel-hub-colibri.desktop" not in pelicano_ignore

    # hornero: 100% isolated (empty output and ignored for all personal hub templates)
    hornero_data = {"hostname": "hornero", "personal": True, "ephemeral": False, "headless": False, "nanlabsToolkit": True, "osid": "linux-arch"}
    assert _render_template(tailscale_rel, hornero_data).strip() == ""
    assert _render_template(hub_bin_rel, hornero_data).strip() == ""
    assert _render_template(desktop_rel, hornero_data).strip() == ""
    hornero_ignore = _render_template(ignore_rel, hornero_data)
    assert "tailscale-hub.conf" in hornero_ignore
    assert ".local/bin/veasel-hub" in hornero_ignore
    assert "veasel-hub-colibri.desktop" in hornero_ignore

    # Also isolated when ephemeral, non-personal, or non-linux
    for data in (
        {"hostname": "colibri", "personal": False, "ephemeral": False},
        {"hostname": "colibri", "personal": True, "ephemeral": True},
        {"hostname": "pelicano", "personal": False, "ephemeral": False},
        {"hostname": "pelicano", "personal": True, "ephemeral": True},
        {"hostname": "pelicano", "personal": True, "ephemeral": False, "chezmoi": {"os": "darwin", "hostname": "pelicano"}},
    ):
        assert _render_template(tailscale_rel, data).strip() == ""
        assert _render_template(hub_bin_rel, data).strip() == ""
        assert _render_template(desktop_rel, data).strip() == ""

    # Validate rendered veasel-hub shell syntax and desktop fallback / --remote detection
    hub_script = tmp_path / "veasel-hub"
    hub_script.write_text(pelicano_hub_bin, encoding="utf-8")
    hub_script.chmod(0o755)
    subprocess.run(["bash", "-n", str(hub_script)], check=True)

    help_res = subprocess.run([str(hub_script), "--help"], text=True, capture_output=True, check=True)
    assert "VEASEL_HUB_URL" in help_res.stdout

    stub_bin = tmp_path / "bin"
    stub_bin.mkdir()
    call_log = tmp_path / "calls.log"
    base_env = {"PATH": f"{stub_bin}:/usr/bin:/bin", "HOME": str(tmp_path), "CALL_LOG": str(call_log)}

    chromium_stub = stub_bin / "chromium"
    chromium_stub.write_text('#!/usr/bin/env bash\nprintf "chromium %s\\n" "$*" >> "$CALL_LOG"\n', encoding="utf-8")
    chromium_stub.chmod(0o755)

    # Without --remote support, desktop falls back to chromium --app=...
    desktop_old = stub_bin / "veasel-desktop"
    desktop_old.write_text('#!/usr/bin/env bash\nif [[ "${1:-}" == "--help" ]]; then echo "Usage: veasel-desktop [--version | --help]"; fi\n', encoding="utf-8")
    desktop_old.chmod(0o755)
    subprocess.run([str(hub_script), "desktop"], env=base_env, text=True, capture_output=True, check=True)
    assert "chromium --app=https://colibri.tail25a61e.ts.net" in call_log.read_text(encoding="utf-8")

    # With --remote support, desktop launches veasel-desktop --remote <url>
    call_log.unlink()
    desktop_new = stub_bin / "veasel-desktop"
    desktop_new.write_text(
        '#!/usr/bin/env bash\nif [[ "${1:-}" == "--help" ]]; then echo "Usage: veasel-desktop [--remote <url>]"; exit 0; fi\n'
        'printf "veasel-desktop %s\\n" "$*" >> "$CALL_LOG"\n',
        encoding="utf-8",
    )
    desktop_new.chmod(0o755)
    subprocess.run([str(hub_script)], env={**base_env, "VEASEL_HUB_URL": "https://hub.example.ts.net/"}, text=True, capture_output=True, check=True)
    assert "veasel-desktop --remote https://hub.example.ts.net" in call_log.read_text(encoding="utf-8")

    # login delegates to veasel auth login --server <url>
    call_log.unlink()
    veasel_stub = stub_bin / "veasel"
    veasel_stub.write_text('#!/usr/bin/env bash\nprintf "veasel %s\\n" "$*" >> "$CALL_LOG"\n', encoding="utf-8")
    veasel_stub.chmod(0o755)
    subprocess.run([str(hub_script), "login", "--remote"], env=base_env, text=True, capture_output=True, check=True)
    assert "veasel auth login --server https://colibri.tail25a61e.ts.net --remote" in call_log.read_text(encoding="utf-8")

    # status uses --until-direct=false and matches short peer name fallback
    call_log.unlink()
    ts_stub = stub_bin / "tailscale"
    ts_stub.write_text(
        '#!/usr/bin/env bash\n'
        'printf "tailscale %s\\n" "$*" >> "$CALL_LOG"\n'
        'if [[ "${1:-}" == "ping" ]]; then exit 1; fi\n'
        'if [[ "${1:-}" == "status" ]]; then echo "100.64.0.10 colibri ulises@ linux -"; exit 0; fi\n',
        encoding="utf-8",
    )
    ts_stub.chmod(0o755)
    curl_stub = stub_bin / "curl"
    curl_stub.write_text('#!/usr/bin/env bash\necho "{\\"healthy\\":true}"\n', encoding="utf-8")
    curl_stub.chmod(0o755)
    status_res = subprocess.run([str(hub_script), "status"], env=base_env, text=True, capture_output=True, check=True)
    assert "--until-direct=false" in call_log.read_text(encoding="utf-8")
    assert "Tailscale: peer present" in status_res.stdout
    assert "Health: ok" in status_res.stdout


def test_dots_veasel_sync_web_dir_extraction_on_hub(tmp_path):
    script = ROOT / "home/dot_local/bin/executable_dots-veasel-sync"
    fake_home = tmp_path / "home"
    fake_bin = tmp_path / "bin"
    config_veasel = fake_home / ".config" / "veasel"
    data_veasel = fake_home / ".local" / "share" / "veasel"
    config_veasel.mkdir(parents=True)
    data_veasel.mkdir(parents=True)
    fake_bin.mkdir(parents=True)

    (config_veasel / "host-profile.json").write_text(
        json.dumps({"hostname": "colibri", "role": "hub", "ui_preset": "workshop"}),
        encoding="utf-8",
    )
    env = {
        "PATH": f"{fake_bin}:/usr/bin:/bin",
        "HOME": str(fake_home),
        "XDG_CONFIG_HOME": str(fake_home / ".config"),
        "XDG_DATA_HOME": str(fake_home / ".local" / "share"),
    }

    # 1. Without --extract-web-dir support, web dir is still created so veasel-serve can start
    desktop_stub = fake_bin / "veasel-desktop"
    desktop_stub.write_text(
        '#!/usr/bin/env bash\nif [[ "${1:-}" == "--help" ]]; then echo "Usage: veasel-desktop [--version | --help]"; fi\n',
        encoding="utf-8",
    )
    desktop_stub.chmod(0o755)
    subprocess.run(["bash", str(script), "--apply-only"], env=env, text=True, capture_output=True, check=True)
    web_dir = data_veasel / "web"
    assert web_dir.is_dir() and not web_dir.is_symlink()

    # 2. With --extract-web-dir support, web dir is populated atomically
    desktop_stub.write_text(
        '#!/usr/bin/env bash\n'
        'if [[ "${1:-}" == "--help" ]]; then echo "Usage: veasel-desktop [--extract-web-dir <path>]"; exit 0; fi\n'
        'if [[ "${1:-}" == "--extract-web-dir" ]]; then\n'
        '  mkdir -p "$2"\n'
        '  printf "<html><body>veasel hub</body></html>\\n" > "$2/index.html"\n'
        '  exit 0\n'
        'fi\n',
        encoding="utf-8",
    )
    desktop_stub.chmod(0o755)
    subprocess.run(["bash", str(script), "--apply-only"], env=env, text=True, capture_output=True, check=True)
    assert "veasel hub" in (web_dir / "index.html").read_text(encoding="utf-8")

    # 3. Failing extraction preserves existing populated web dir
    desktop_stub.write_text(
        '#!/usr/bin/env bash\n'
        'if [[ "${1:-}" == "--help" ]]; then echo "Usage: veasel-desktop [--extract-web-dir <path>]"; exit 0; fi\n'
        'if [[ "${1:-}" == "--extract-web-dir" ]]; then exit 1; fi\n',
        encoding="utf-8",
    )
    desktop_stub.chmod(0o755)
    subprocess.run(["bash", str(script), "--apply-only"], env=env, text=True, capture_output=True, check=True)
    assert "veasel hub" in (web_dir / "index.html").read_text(encoding="utf-8")



