# Repository Documentation

This directory documents Ulises Jeremías’s personal `chezmoi` workstation overlay for **[HorneroOS](https://www.horneroos.com)** (`hornero`, `colibri`, and `pelicano`).

It is **not** the canonical user manual for HorneroOS itself — current OS, desktop shell, theme, installer, and `horneroctl` documentation lives at **[horneroos.com/docs](https://www.horneroos.com/docs)**.

## Personal Workstation Guides

- [AI Coding Agents & Toolkits](AI-Coding-Agents.md) — `chezmoi init` prompts, `dots-ai-toolkits-sync`, `ulises-jeremias/agent-toolkit`, and `nanlabs/agent-toolkit` on `hornero`
- [Creative Workstation](Creative-Workstation.md) — AI media tooling, `dots-creative-setup`, and `dots-creative-doctor`
- [REAPER Vocal & Music Studio](REAPER-Vocal-Studio.md) — PipeWire routing, `qpwgraph`, guitar tones, and OBS scene automation
- [pelicano Setup Guide (ES)](pelicano.md) — HorneroOS Studio live production & streaming laptop

## HorneroOS Integration & Ownership

- [Workstation architecture](System-Architecture.md) — Three-tier boundary between HorneroOS, dotfiles, and agent-toolkit
- [Architecture principles](Architecture-Philosophy.md) — Core ownership and declarative design rules
- [Hornero Signal on this workstation](Hornero-Signal.md) — What `hornero-shell` / `hornero-config` own vs. personal extension seams
- [Hornero CLI integration](Horneroctl.md) — Using `horneroctl` without duplicating desktop logic
- [Hermes ownership and migration](Hermes-Ownership.md) — `horneroctl assistant setup` boundaries and systemd drop-ins
- [Hyprland workstation notes](Hyprland-Setup.md) & [Hyprland Lua architecture](Hyprland-Lua-Architecture.md)
- [Appearance and color ownership](Color-Audit.md)
- [Hybrid GPU notes](Hybrid-GPU-Performance.md)
- [Chezmoi migration ledger](Chezmoi-Migration-Ledger.md)

## Engineering & Quality

- [Development standards](Development-Standards.md)
- [Integration patterns](Integration-Patterns.md)
- [Performance guidelines](Performance-Guidelines.md)
- [Security guidelines](Security-Guidelines.md)
- [Testing strategy](Testing-Strategy.md)
- [Architecture Decision Records (`adrs/`)](adrs/README.md)

---

> [!NOTE]
> The [`wiki/`](wiki/Home.md) directory is a **historical archive** of the pre-HorneroOS personal workstation setup. Its legacy commands and paths are not supported HorneroOS interfaces.
