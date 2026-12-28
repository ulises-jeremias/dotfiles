<p align="center">
  <img src="./static/header.png" alt="HorneroOS Personal Dotfiles" style="width: 100%;">
</p>

<div align="center">

```ocaml
🚀 NEVER SKIP THE README - YOUR HORNEROOS WORKSTATION LAYER STARTS HERE! 🚀
```

<h1>🏠 Ulises’s HorneroOS Dotfiles</h1>
<h3>✨ Personal Chezmoi Overlay for HorneroOS Workstations ✨</h3>

<p><strong>Declarative • Layered • AI-Native • Studio-Ready</strong></p>

[🌐 HorneroOS](https://www.horneroos.com) •
[📖 Docs](docs/README.md) •
[🚀 Quick Start](#-quick-installation) •
[🤖 Coding Agents](docs/AI-Coding-Agents.md) •
[🤝 Contributing](CONTRIBUTING.md)

<p>
  <a href="https://www.horneroos.com">
    <img src="https://img.shields.io/badge/HorneroOS-v0.3.0-ffb0ca?style=for-the-badge&amp;labelColor=191114" alt="Built for HorneroOS v0.3.0"/>
  </a>
  <a href="https://aur.archlinux.org/packages/hornero-config">
    <img src="https://img.shields.io/aur/version/hornero-config?label=AUR%20Config&amp;style=for-the-badge&amp;labelColor=191114&amp;color=e2bdc7" alt="AUR hornero-config version"/>
  </a>
  <a href="https://aur.archlinux.org/packages/hornero-shell">
    <img src="https://img.shields.io/aur/version/hornero-shell?label=AUR%20Shell&amp;style=for-the-badge&amp;labelColor=191114&amp;color=f0bc95" alt="AUR hornero-shell version"/>
  </a>
  <a href="https://github.com/ulises-jeremias/agent-toolkit">
    <img src="https://img.shields.io/badge/Agent%20Toolkit-Plugins-ffb0ca?style=for-the-badge&amp;labelColor=191114" alt="Agent Toolkit Plugins"/>
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-d5c2c6?style=for-the-badge&amp;labelColor=191114" alt="MIT License"/>
  </a>
  <a href="https://github.com/ulises-jeremias/dotfiles/actions/workflows/clone-and-install.yml">
    <img src="https://github.com/ulises-jeremias/dotfiles/actions/workflows/clone-and-install.yml/badge.svg" alt="Clone and Install CI"/>
  </a>
</p>

<p><strong>Looking for the desktop OS?</strong> This repository is Ulises Jeremías’s
personal <code>chezmoi</code> overlay for machines running
<a href="https://www.horneroos.com"><strong>HorneroOS</strong></a> — the historical
origin of the project. The operating system, desktop shell, themes, greeter, and
installer live in the <a href="https://github.com/HorneroOS">HorneroOS organization</a>:
<a href="https://www.horneroos.com">horneroos.com</a> •
<a href="https://github.com/HorneroOS/hornero">hornero</a> •
<a href="https://github.com/HorneroOS/config">config</a> •
<a href="https://github.com/HorneroOS/shell">shell</a> •
<a href="https://github.com/HorneroOS/greeter">greeter</a></p>

<div align="center">
  <a href="https://github.com/ulises-jeremias/dotfiles/tree/x11-openbox-i3wm-xfce4">
    <img src="./static/x11-branch-banner.svg" alt="Looking for X11 with i3, OpenBox, XFCE4? Check our X11 branch!" width="800"/>
  </a>
</div>

<div align="center">
  <a href="https://github.com/ulises-jeremias/dotfiles/tree/wayland-hyprland-waybar-rofi-eww">
    <img src="./static/wayland-legacy-branch-banner.svg" alt="Looking for the classic Wayland stack (Hyprland + Waybar + Rofi + EWW)? Check this branch!" width="800"/>
  </a>
</div>

</div>

---

## 🌟 What Is This Repository?

<img alt="Legacy HorneroConfig collage from the X11 era on the maintainer's personal machine (btop over two themed desktops)" align="right" width="400px" src="./static/collage.png"/>

This repository is the **personal workstation layer** for machines running **[HorneroOS](https://www.horneroos.com)** (and Arch Linux with HorneroOS packages). Named after the industrious hornero bird 🐦, these dotfiles originally grew into HorneroOS itself — today, the operating system owns the desktop stack while this `chezmoi` source stays lean, declarative, and focused strictly on personal tooling.

### ✨ Highlights

🐦 **Built for HorneroOS** — Clean separation between OS packages (`hornero-shell`, `hornero-config`, `hornero-greeter`, `horneroctl-bin`) and personal user configs  
🤖 **AI Coding Agents & Native Plugins** — Interactive `chezmoi init` opt-in installing coding agent CLIs plus `ulises-jeremias/agent-toolkit` plugins (and `nanlabs/agent-toolkit` on `hornero`)  
🎸 **Creative & Music Studio** — REAPER Vocal & Music Studio, `qpwgraph` routing, `dots-guitar-lesson`, `kdenlive-mcp`, `faster-whisper`, and `dots-creative-setup`  
🐚 **Fast, Clean Shell & Dev Stack** — Zsh + Powerlevel10k (zero-output instant prompt), `tmux`, `git`, `ssh`, `fnm` + Node LTS + `pnpm`, and `uv`  
💻 **Multi-Host Fleet Awareness** — Tailored defaults for `hornero`, `colibri`, `pelicano`, and generic workstations via `chezmoi` templates  
🛡️ **Zero Shadow Clutter** — Built-in shadow cleanup (`scripts/cleanup-hornero-shadows.sh`) and 111+ automated contract tests

<br clear="right"/>

---

## 🏗️ Ownership Split: HorneroOS vs. Dotfiles vs. Agent Toolkit

```text
┌──────────────────────────────────────────────────────────────────────────┐
│  L0 / OS Product — github.com/HorneroOS (v0.3.0)                        │
│  hornero-shell · hornero-config · hornero-greeter · horneroctl-bin      │
│  Hyprland/Niri factory · Signal themes & Chromatic · wallpapers · SDDM  │
├──────────────────────────────────────────────────────────────────────────┤
│  L1 / Personal Overlay — ulises-jeremias/dotfiles (this repo)           │
│  zsh/p10k · tmux · git · ssh · fnm/uv · REAPER & Creative Studio        │
│  Coding agent CLIs · personal horneroctl profiles & Veasel seeds        │
├──────────────────────────────────────────────────────────────────────────┤
│  L1.5 / AI Capabilities — agent-toolkit native plugins                  │
│  ulises-jeremias/agent-toolkit (every coding host)                      │
│  nanlabs/agent-toolkit (layered automatically on hostname = hornero)    │
└──────────────────────────────────────────────────────────────────────────┘
```

> [!NOTE]
> Retired repositories (`agentic-workstation` and `agentic-harness`) were folded into this repository (`#412`) and [`ulises-jeremias/agent-toolkit`](https://github.com/ulises-jeremias/agent-toolkit).

---

## 💻 Machine Fleet

`home/.chezmoi.toml.tmpl` adapts defaults cleanly per host while allowing interactive confirmation on `chezmoi init`:

| Hostname                  | Role                                                | `personal` |  `docker`  |       `codingAgents`       | `nanlabsToolkit`  | Notes                                                                                    |
|---------------------------|-----------------------------------------------------|:----------:|:----------:|:--------------------------:|:-----------------:|------------------------------------------------------------------------------------------|
| **`hornero`**             | Primary desktop workstation (personal + NaNLABS)    |   `true`   |   `true`   |     `true` *(prompt)*      | `true` *(prompt)* | Full dev stack, Creative/Music Studio, both `ulises-jeremias` & `nanlabs` agent toolkits |
| **`colibri`**             | Daily laptop workstation                            |   `true`   |   `true`   |     `true` *(prompt)*      |      `false`      | Full dev stack, `ulises-jeremias/agent-toolkit` plugins                                  |
| **`pelicano`**            | HorneroOS Studio live production & streaming laptop |   `true`   |  `false`   |     `false` *(opt-in)*     |      `false`      | Lean event machine ([`docs/pelicano.md`](docs/pelicano.md))                              |
| **Other Arch desktop**    | Interactive generic workstation                     |  `false`   | *(prompt)* | *(prompt, default `true`)* |      `false`      | Prompts cleanly on `chezmoi init`                                                        |
| **Codespaces / E2E / CI** | Ephemeral or headless environment                   |  `false`   |  `false`   |          `false`           |      `false`      | Non-interactive, zero secrets                                                            |

---

## 🚀 Quick Installation

### ⚡ Install on HorneroOS (or Arch Linux + HorneroOS packages)

```bash
git clone https://github.com/ulises-jeremias/dotfiles ~/.dotfiles
~/.dotfiles/install.sh
```

`install.sh` installs `chezmoi` if needed and runs `chezmoi init --apply --source ~/.dotfiles`. During interactive init, `chezmoi` asks whether to install coding agent tools and `ulises-jeremias/agent-toolkit` plugins (and on `hornero`, also `nanlabs/agent-toolkit`).

### 🔄 Updating an Existing Install

```bash
cd ~/.dotfiles && git pull --ff-only origin main
chezmoi apply --source ~/.dotfiles
```

Your local files outside the chezmoi source are untouched; chezmoi applies only managed differences.

### 🧹 Migrating Older Installs (Retiring Hornero Shadows)

If a machine still carries pre-HorneroOS overrides from older revisions:

```bash
yay -S hornero-shell hornero-config hornero-greeter horneroctl-bin
./scripts/cleanup-hornero-shadows.sh --dry-run   # Preview stale shadow cleanup
./scripts/cleanup-hornero-shadows.sh --apply     # Remove retired Hornero shadows cleanly
```

<details>
<summary>🛠 <b>More installation & override options</b></summary>

#### Environment Overrides (Non-Interactive Init)

```bash
HORNERO_CODING_AGENTS=1 HORNERO_NANLABS_TOOLKIT=0 \
  chezmoi init --apply --source ~/.dotfiles
```

#### Native HorneroOS Detection Override

On early preview installs whose `/etc/os-release` still reports `ID=arch`, export `HORNERO_NATIVE=1` during `chezmoi init` so OS-owned bootstrap steps are skipped cleanly.

</details>

---

## 💎 Personal Layers Managed Here

### 🤖 AI Coding Agents & Native Plugins

When `codingAgents` is enabled, `run_onchange_after_install-ai-tools.sh.tmpl` provisions the coding agent CLIs (`agent-toolkit-bin`, `antigravity-cli`, `claude-code`, `github-copilot-cli`, `openai-codex`, `opencode`, `pi-coding-agent-bin`, `rtk-bin`, `veasel-code-bin`, `veasel-desktop-bin`, `herdr`, `muse`, `jira-as`, `confluence-as`) and runs **`dots-ai-toolkits-sync`**:

```bash
dots-ai-toolkits-sync --dry-run        # Preview plugin sync across detected clients
dots-ai-toolkits-sync                  # Sync ulises-jeremias/agent-toolkit plugins
dots-ai-toolkits-sync --with-nanlabs   # Also layer nanlabs/agent-toolkit (automatic on hornero)
```

- **Native plugin marketplaces** (zero duplicate profile-copy overlap): Claude Code, GitHub Copilot CLI, OpenAI Codex CLI, Cursor Agent CLI, and Cursor IDE local plugin copies.
- **CLI profile installs (`agent-toolkit install --tools`)**: strictly scoped to non-marketplace clients (`opencode`, `pi`, `muse-code`, `windsurf`) per upstream `MIGRATION.md`.

> 📖 [Full Coding Agents & Toolkits Guide →](docs/AI-Coding-Agents.md)

### 🎸 Creative & Music Studio

Personal audio and video production workflows layered on top of HorneroOS Studio:

- **REAPER Vocal & Music Studio:** automated routing via `qpwgraph` (`music-studio.qpwgraph`), `pipewire` virtual sinks, NAM/LSP guitar chains, OBS Music Studio scene builder, and `dots-guitar-lesson`.
- **AI Creative Toolchain:** `dots-creative-setup` & `dots-creative-doctor` managing pinned `kdenlive-mcp`, `faster-whisper`, `piper-tts`, `edge-tts`, `scenedetect`, and `yt-dlp`.

> 📖 [Creative Workstation →](docs/Creative-Workstation.md) · [REAPER Vocal Studio →](docs/REAPER-Vocal-Studio.md)

### 🐚 Shell, Terminal & Developer Tooling

- **Zsh + Powerlevel10k** — Modular `~/.zsh/config.d/` drop-ins loading `paths.zsh` first with guarded optional tool checks for zero-output Powerlevel10k instant prompt.
- **Terminal & Multiplexer** — `tmux`, plus HorneroOS-managed `yazi` and terminal (Ghostty / Kitty / Alacritty managed by `hornero-config`).
- **Runtimes & Packaging** — `fnm` (Node LTS + Corepack `pnpm`), `uv`, `git`, `ssh`, `safeeyes`, `clamtk`, and `sss`.

### 🪟 HorneroOS Integration Seams

HorneroOS packages own the Hyprland/Niri factory, Quickshell bar/launcher/dashboard/Control Center, Hornero Signal & Chromatic themes, SDDM/greetd greeters, `yazi` defaults, Python tool pacman reinstall hooks, and `horneroctl`. This repository keeps only clean personal extension points:

- Personal `horneroctl` profiles (e.g. `guitarra-discord-llamada`)
- Personal systemd drop-ins (never overwriting `horneroctl`-owned units)
- Optional local-only `~/.config/hypr/hyprland.lua.d/*-user.lua` hooks when a host needs custom overrides (not tracked here by default)

```bash
horneroctl doctor                                    # Verify HorneroOS health
horneroctl appearance theme set hornero-signal-night # Switch Hornero Signal theme
horneroctl mode set studio                           # focus|everyday|signal|gaming|studio
```

> 📖 [Hornero Signal on this workstation →](docs/Hornero-Signal.md) · [Hornero CLI integration →](docs/Horneroctl.md)

---

## 🎨 Visual Showcase

For current **HorneroOS v0.3.0** screenshots, video clips, and interactive themes, visit **[horneroos.com/showroom](https://www.horneroos.com/showroom)**.

<details>
<summary>🖼️ <b>Historical gallery (X11 era, pre-HorneroOS personal desktop)</b></summary>

> **Legacy captures (X11 era, personal machine).** Kept as project history: these screenshots show the pre-HorneroOS Xorg/picom desktop from before HorneroOS was extracted into its own distribution.

<div align="center">

### 🌙 Dark Theme

<img src="./static/screen.png" alt="Legacy dark theme: btop system monitor and audio visualizer on the X11-era personal desktop" width="800px"/>

### ☀️ Light Theme

<img src="./static/screen-2.jpg" alt="Light Theme" width="800px"/>

### 🚀 Application Launchers

<img src="./static/screenshot-launchpad.png" alt="Application Launcher" width="400px"/> <img src="./static/screenshot-spotlight-dark.png" alt="Spotlight Dark" width="400px"/>

</div>

</details>

---

## 🧪 Testing & Validation

All tests run in isolated temporary `HOME`/`XDG` directories without touching your live desktop:

```bash
pytest -q tests/                             # 111+ contract, template, studio, zsh & AI toolkit tests
bash scripts/verify-delivery.sh              # Verify chezmoi managed file delivery
bash scripts/audit-horneroctl-binds.sh       # Audit Hyprland user bindings against horneroctl
```

<details>
<summary>🎮 <b>Playground VM & Pre-commit</b></summary>

```bash
# Optional Vagrant playground
./bin/play                        # Start VM
./bin/play --provision hyprland   # Provision with Hyprland
./bin/play --remove               # Clean up

# Pre-commit hooks (via uv)
uvx pre-commit run --all-files
```

</details>

> 📖 [Testing Strategy →](docs/Testing-Strategy.md) · [Development Standards →](docs/Development-Standards.md)

---

## 📖 Documentation

### 📚 Active Workstation Documentation

🤖 [**AI Coding Agents & Toolkits**](docs/AI-Coding-Agents.md) — `chezmoi init` prompts, `dots-ai-toolkits-sync`, `ulises-jeremias` & `nanlabs` plugins  
🎸 [**Creative Workstation**](docs/Creative-Workstation.md) — AI media tooling, `dots-creative-setup`, and `dots-creative-doctor`  
🎙️ [**REAPER Vocal & Music Studio**](docs/REAPER-Vocal-Studio.md) — PipeWire routing, `qpwgraph`, guitar tones, and OBS scenes  
🧠 [**Hornero Signal on this Workstation**](docs/Hornero-Signal.md) — What HorneroOS owns vs. personal overrides  
💻 [**pelicano Setup Guide (ES)**](docs/pelicano.md) — HorneroOS Studio live production laptop  
🛠️ [**Hornero CLI Integration**](docs/Horneroctl.md) — Stable `horneroctl` & Hermes boundaries ([Hermes Ownership](docs/Hermes-Ownership.md))  
📚 [**Full Docs Index**](docs/README.md) — Architecture, ADRs, Hyprland Lua notes, security, and testing

### 🌐 Official HorneroOS Product Docs

For OS installation, ISO/QCOW2 downloads, Quickshell, themes, layouts, and shortcuts, use **[horneroos.com/docs](https://www.horneroos.com/docs)**.

> [!NOTE]
> The [`docs/wiki/`](docs/wiki/Home.md) directory is preserved as a **historical archive** of the pre-HorneroOS personal workstation. Do not treat legacy wiki commands as current HorneroOS interfaces.

---

## 🌍 Platform Support

🐦 **HorneroOS / Arch Linux** — Primary target (full workstation overlay + AUR tooling)  
🐧 **Ubuntu / Debian** — Partial (shell/dev configs + Docker fragment)  
☁️ **Cloud Dev** — GitHub Codespaces, VS Code Remote Containers (ephemeral, zero secrets)

---

## 🤝 Contributing

Contributions, bug reports, and improvements are welcome! 🎉 See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`AGENTS.md`](AGENTS.md) for ownership rules and validation commands.

<div align="center">

### 🌟 Contributors

<a href="https://github.com/ulises-jeremias/dotfiles/contributors">
  <img src="https://contrib.rocks/image?repo=ulises-jeremias/dotfiles" alt="Contributors" />
</a>

</div>

---

## 🙏 Credits & Attribution

### Quickshell Desktop Shell

The Hornero desktop shell was originally inspired by [**caelestia-dots/shell**](https://github.com/caelestia-dots/shell) by [@soramanew](https://github.com/soramanew) (GPL-3.0). The shell implementation, attribution, and GPL-3.0 license now live in [HorneroOS/shell](https://github.com/HorneroOS/shell); this repository no longer carries a copy.

---

<div align="center">

### 💝 Show Your Support

⭐ **[Star this repo](https://github.com/ulises-jeremias/dotfiles)** • 🐦 **[Try HorneroOS](https://www.horneroos.com/try)** • 🤝 **[Sponsor](https://github.com/sponsors/ulises-jeremias)**

<br>

**🏠 Ulises’s HorneroOS Dotfiles**  
*Building the perfect personal nest on top of HorneroOS*

<sub>[horneroos.com](https://www.horneroos.com) • [HorneroOS Org](https://github.com/HorneroOS) • [agent-toolkit](https://github.com/ulises-jeremias/agent-toolkit) • [Issues](https://github.com/ulises-jeremias/dotfiles/issues) • Licensed under [MIT License](LICENSE) • Made with ❤️ in Argentina</sub>

</div>
