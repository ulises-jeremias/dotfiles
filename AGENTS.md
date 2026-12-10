# Contributor & Agent Guide

This repository is Ulises Jeremías’s personal `chezmoi` workstation overlay for
machines running **[HorneroOS](https://www.horneroos.com)** (`hornero`,
`colibri`, `pelicano`) and Arch Linux with HorneroOS packages. It is **not**
the source of HorneroOS system packages, Shell behavior, or theme-pack
metadata; those belong to the [`HorneroOS`](https://github.com/HorneroOS)
organization.

## Core rules

- Prefer declarative `chezmoi` files for personal configuration (`zsh`, `tmux`,
  `yazi`, `git`, `ssh`, `REAPER`/`qpwgraph`, Creative Studio, coding agent CLIs).
- Use `horneroctl` for supported Hornero desktop operations. Do not add a
  second desktop script framework or compatibility layer here.
- Keep Hornero desktop configs, themes, fonts, fastfetch, Kitty defaults,
  portals, `.desktop` launchers, repositories, power/scheduler packages, and
  product wallpapers in `HorneroOS` packages (`hornero-config`, `hornero-shell`,
  `hornero-greeter`, `hornero-greeter-greetd`, `horneroctl-bin`). This
  repository manages only personal non-Hornero configs and minimal
  `*-user.lua` / `horneroctl` profile extension hooks.
- Keep AI coding agent capabilities delivered via native plugin marketplaces
  (`dots-ai-toolkits-sync`: `ulises-jeremias/agent-toolkit` everywhere when
  `codingAgents = true`, plus `nanlabs/agent-toolkit` on `hornero`), reserving
  `agent-toolkit install --tools` strictly for non-marketplace clients
  (`opencode`, `pi`, `muse-code`, `windsurf`).
- Guard optional template keys (such as `codingAgents`, `nanlabsToolkit`, `e2e`)
  with `hasKey` so hand-maintained static `dotfiles.toml` files and CI
  `static-config.toml` always render cleanly.
- Never run `chezmoi apply` against the live host account during automated tests.
- Run `scripts/cleanup-hornero-shadows.sh` (`--dry-run` by default, `--apply`
  to execute) when retiring stale Hornero shadows on an existing machine.
- Keep historical workstation notes in `docs/wiki/` clearly identified as
  historical; they do not define current HorneroOS contracts.
- Never commit credentials, private keys, personal host secrets, or generated
  caches.

## Validation

Run the test suite and contract checks using isolated temporary `HOME` and XDG
directories:

```bash
pytest -q tests/
bash scripts/audit-horneroctl-binds.sh
bash scripts/verify-delivery.sh
```

Render modified `.tmpl` files against both managed-host and static chezmoi
configs (see `.github/workflows/clone-and-install.yml`).

## Product & Ecosystem References

- [HorneroOS](https://www.horneroos.com) · [GitHub Org](https://github.com/HorneroOS)
- [HorneroOS/hornero](https://github.com/HorneroOS/hornero) · [config](https://github.com/HorneroOS/config) · [shell](https://github.com/HorneroOS/shell) · [greeter](https://github.com/HorneroOS/greeter)
- [User documentation](https://www.horneroos.com/docs)
- [ulises-jeremias/agent-toolkit](https://github.com/ulises-jeremias/agent-toolkit) · [nanlabs/agent-toolkit](https://github.com/nanlabs/agent-toolkit)
