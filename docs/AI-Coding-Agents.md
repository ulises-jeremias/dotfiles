# AI Coding Agents & Agent Toolkit Plugins

This repository provisions personal coding agent CLIs and synchronizes native plugin bundles from [`ulises-jeremias/agent-toolkit`](https://github.com/ulises-jeremias/agent-toolkit) — and, on the `hornero` workstation, also layers [`nanlabs/agent-toolkit`](https://github.com/nanlabs/agent-toolkit).

---

## Interactive `chezmoi init` Configuration

`home/.chezmoi.toml.tmpl` exposes two boolean feature flags under `[data]`:

| Key              | Purpose                                                                                |     `hornero`     |     `colibri`     |     `pelicano`     | Other Arch desktop | E2E / Ephemeral |
|------------------|----------------------------------------------------------------------------------------|:-----------------:|:-----------------:|:------------------:|:------------------:|:---------------:|
| `codingAgents`   | Install coding agent CLIs + `ulises-jeremias/agent-toolkit` plugins                    | `true` *(prompt)* | `true` *(prompt)* | `false` *(prompt)* | `true` *(prompt)*  |     `false`     |
| `nanlabsToolkit` | Also install `nanlabs/agent-toolkit` plugins (only offered when `codingAgents = true`) | `true` *(prompt)* |      `false`      |      `false`       |      `false`       |     `false`     |

### Non-Interactive Overrides

```bash
HORNERO_CODING_AGENTS=1 HORNERO_NANLABS_TOOLKIT=1 \
  chezmoi init --apply --source ~/.dotfiles
```

Static hand-maintained `dotfiles.toml` files that omit `codingAgents` or `nanlabsToolkit` fall back cleanly: personal non-ephemeral desktops enable `codingAgents`, and `hostname = "hornero"` enables `nanlabsToolkit`.

---

## Provisioned Coding Agent CLIs

When `codingAgents = true` on Arch Linux / HorneroOS (`run_onchange_after_install-ai-tools.sh.tmpl`):

- **AUR packages (`yay -S --noconfirm --needed`):**
  - `agent-toolkit-bin` (native V CLI)
  - `antigravity-cli` (`agy`)
  - `claude-code`
  - `github-copilot-cli`
  - `openai-codex`
  - `opencode`
  - `pi-coding-agent-bin`
  - `rtk-bin`
  - `veasel-code-bin`
  - `veasel-desktop-bin` *(non-headless desktop hosts)*
- **Python & companion CLIs:** `jira-as` and `confluence-as` (`uv tool install --upgrade`), `herdr` (+ `opencode` integration), `muse`, and `rtk init --global`.

---

## Native Plugin Sync (`dots-ai-toolkits-sync`)

Installed at `~/.local/bin/dots-ai-toolkits-sync` and invoked automatically by `run_onchange_after_install-ai-tools.sh.tmpl` whenever the script changes.

```bash
dots-ai-toolkits-sync --dry-run        # Preview planned commands with zero changes
dots-ai-toolkits-sync                  # Sync ulises-jeremias/agent-toolkit
dots-ai-toolkits-sync --with-nanlabs   # Sync both ulises-jeremias and nanlabs toolkits
dots-ai-toolkits-sync --no-cursor-local # Skip copying local Cursor IDE plugins
```

### Strategy: Native Plugins vs. Profile Copy (Zero Duplicates)

Per `ulises-jeremias/agent-toolkit`'s `docs/MIGRATION.md`, mixing native plugin marketplaces with profile-copy installs on the same client causes duplicate skills and rules. `dots-ai-toolkits-sync` separates them cleanly:

| Client                                          | Delivery Method                                                                                   | Toolkits Synced                                                                                                   |
|-------------------------------------------------|---------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------|
| **Claude Code (`claude`)**                      | `claude plugin marketplace add/update` + `claude plugin install --scope user --yes`               | `agent-toolkit` (`core`, `agents`, `forge`, `craft`) + on `hornero`: `nanlabs-agent-toolkit` (all 10 `nanlabs-*`) |
| **GitHub Copilot CLI (`copilot`)**              | `copilot plugin marketplace add/update` + `copilot plugin install`                                | `agent-toolkit` (`<plugin>@agent-toolkit`) + on `hornero`: `nanlabs/agent-toolkit:plugins/<plugin>`               |
| **OpenAI Codex CLI (`codex`)**                  | `codex plugin marketplace add/upgrade` + `codex plugin add`                                       | `agent-toolkit` + on `hornero`: `nanlabs-agent-toolkit`                                                           |
| **Cursor Agent CLI (`agent` / `cursor-agent`)** | `plugin marketplace add/update` *(install individual plugins via `/plugin`)*                      | `agent-toolkit` + on `hornero`: `nanlabs-agent-toolkit`                                                           |
| **Cursor IDE (`~/.cursor`)**                    | Shallow mirror in `~/.local/share/agent-toolkits/` copied into `~/.cursor/plugins/local/<plugin>` | `agent-toolkit` + on `hornero`: `nanlabs-agent-toolkit`                                                           |
| **OpenCode, Pi, Muse Code, Windsurf**           | `agent-toolkit install --tools <detected_subset>`                                                 | Non-marketplace clients only (never `claude-code` or `cursor`)                                                    |

### Selected Plugin Sets

- **`ulises-jeremias/agent-toolkit` (`agent-toolkit`):** `agent-toolkit-core`, `agent-toolkit-agents`, `agent-toolkit-forge`, `agent-toolkit-craft`. *(Experimental `agent-toolkit-complete` is intentionally excluded by default.)*
- **`nanlabs/agent-toolkit` (`nanlabs-agent-toolkit`, `hornero` only):** `nanlabs-core`, `nanlabs-data`, `nanlabs-delivery`, `nanlabs-design`, `nanlabs-forge`, `nanlabs-integrations`, `nanlabs-ops`, `nanlabs-tooling`, `nanlabs-workflow`, `nanlabs-agents`.

Both marketplaces use distinct namespaces (`agent-toolkit` vs. `nanlabs-agent-toolkit`), so they coexist cleanly on `hornero` without collisions.

---

## Veasel 3-Host Topology & Visual Register (`dots-veasel-sync`)

`dots-veasel-sync` applies `~/.config/veasel/host-profile.json`, `~/.config/veasel/veasel.manifest.json`, People seeds, Studios, plugin links, budgets, and the `veasel-serve.service.d/ui-preset.conf` systemd drop-in (`VEASEL_UI_PRESET`) with zero cross-host schedule duplication:

| Host | Role | Projects & Automations | Studios | Visual Register (`VEASEL_UI_PRESET`) |
|---|---|---|---|---|
| `colibri` | `hub` | 7 personal/OSS projects, 10 scheduled automations (`enabled = true`) | `engineering`, `research`, `personal-ops`, `social-studio` | `workshop` |
| `pelicano` | `spoke-runner` | 7 personal/OSS projects, 10 automations (`enabled = false`, manual trigger only) | All 5 studios including GPU `creative-studio` + creative MCPs | `workshop` |
| `hornero` | `work-spoke` | `client-engineering` (`nanlabs` + local private overlay), 0 personal projects/automations | `engineering`, `research` only (`nanlabs_isolated = true`) | `executive` |
