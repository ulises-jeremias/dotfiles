# Workstation Architecture

This personal `chezmoi` source layers Ulises Jeremías’s personal workstation
configuration on top of **[HorneroOS](https://www.horneroos.com)** (`v0.3.0`);
it is not a second implementation of the desktop OS.

```text
HorneroOS/config ── package defaults, Signal & Chromatic themes, Hyprland/Niri factory, wallpapers
         │
         ├── HorneroOS/shell ── Quickshell bars, Launcher, Dashboard, Control Center, OSD
         │
         ├── HorneroOS/greeter ── SDDM & greetd Signal login screens
         │
         └── HorneroOS/hornero ── stable horneroctl CLI and OS capabilities
                         │
                         ├── ulises-jeremias/dotfiles (this repo)
                         │     zsh/p10k · tmux · yazi · git · ssh · fnm/uv
                         │     REAPER & Creative Studio · coding agent CLIs
                         │     minimal Hyprland *-user.lua & horneroctl profiles
                         │
                         └── agent-toolkit native plugins (dots-ai-toolkits-sync)
                               ulises-jeremias/agent-toolkit (coding hosts)
                               nanlabs/agent-toolkit (layered on hornero)
```

## HorneroOS Product Layer

- `hornero-config` owns packaged system defaults, Hyprland/Niri factory
  configs, theme pack metadata, Kitty/Alacritty/Ghostty palettes, fontconfig,
  fastfetch, and product wallpapers under `/usr/share/hornero/wallpapers/`.
- `hornero-shell` owns the Quickshell runtime, layouts, and native QML modules;
  runtime settings live in `~/.config/hornero/shell.json` (never templated by
  `chezmoi`).
- `horneroctl` (`horneroctl-bin`) exposes stable OS and desktop operations.

## Personal Dotfiles Layer (`ulises-jeremias/dotfiles`)

`chezmoi` templates materialize account-level developer tooling, host-aware
defaults (`hornero`, `colibri`, `pelicano`), Creative & Music Studio setups,
and optional coding agent provisioning (`codingAgents`, `nanlabsToolkit`).
Every script is idempotent, scoped to declared targets, and safe to evaluate
with both managed and static configs.

## AI Capabilities Layer (`agent-toolkit`)

Coding agent capabilities are distributed as native marketplace plugins via
`dots-ai-toolkits-sync` (for Claude Code, GitHub Copilot CLI, OpenAI Codex
CLI, Cursor Agent CLI, and Cursor IDE), while `agent-toolkit install --tools`
covers non-marketplace clients (`opencode`, `pi`, `muse-code`, `windsurf`)
without duplicating skills or rules. See [AI Coding Agents](AI-Coding-Agents.md).
