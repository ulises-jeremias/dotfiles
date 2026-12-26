# Multi-Subscription Model and Thinking-Effort Routing

> Quota-preserving routing policy across all 7 active AI subscriptions and CLIs.
> Machine-readable contract: [`config/model-routing.yaml`](../config/model-routing.yaml).

---

## Core Policy

Frontier quota is finite. Never spend `claude-opus-5-5`, `google/gemini-4-neon`, `openai/gpt-6.2-sol`, or Cursor's third-party frontier pool on routine codegen, formatting, or read-only L1 sweeps.

1. Default daily coding to the `coder` tier at `medium` thinking effort (`claude:sonnet`, `codex:code` / `gpt-6-luna`, `opencode-go/gpt-6-luna`, `copilot:gpt-6-luna`, `muse-spark-1.3`, or Cursor first-party pool).
2. Default lookups, docs, and subagent sweeps to the `economy` tier at `low` thinking effort (`nvidia/z-ai/glm-5.3-flash`, `claude:haiku`, `Gemini 3.8 Flash`, `mai-code-2-flash`, `muse-ember-1.0`).
3. Escalate to the `orchestrator` tier at `high` (or `xhigh` for deep security/root-cause audits) only for architecture, multi-agent coordination, threat modeling, and cross-vendor review.
4. Keep background loops on zero-waste `opencode` free or OpenCode Go coder models with explicit `effort` caps.

---

## Routing Tiers and Effort Levels

| Tier | Effort | Primary Models | Use Cases |
|------|--------|----------------|-----------|
| `economy` | `low` | `nvidia/z-ai/glm-5.3-flash`, `claude:haiku`, `Gemini 3.8 Flash`, `claude-haiku-5.5` | Docs, file discovery, L1 briefings, L2 triage |
| `coder` | `medium` | `claude:sonnet` (`claude-sonnet-5-5`), `codex:gpt-6-luna`, `opencode-go/gpt-6-luna`, `muse-spark-1.3` | Daily coding, bug fixes, tests, L3 maintenance |
| `orchestrator` | `high` / `xhigh` | `claude:opus` (`claude-opus-5-5`), `codex:orchestrate` (`gpt-6.2-sol`), `google/gemini-4-neon`, `openai/gpt-6.1-terra` | Architecture, ADRs, orchestration, security, review |
| `creative` | `medium` | `google/gemini-4-hydrogen`, `claude:sonnet`, `muse-wonder-1.0` | UI/UX flows, multimodal inspection, prose |

### Thinking Effort Guidelines

- `low`: deterministic lookups, doc updates, L1 observation reports, L2 issue assignment/labeling.
- `medium`: standard feature work, test writing, mechanical PRs, L3 Dependabot/maintenance loops.
- `high`: architectural tradeoffs, multi-repo plans, PR review, security review.
- `xhigh`: deep compiler/kernel/concurrency debugging and formal threat modeling (`claude-opus-5-5` or `codex -p deep`).

---

## Subscription Matrix and CLI Invocations

### 1. Claude Max 5x (`claude`)

- Default daily coding: `sonnet` (`claude-sonnet-5-5`, effort `medium`).
- Orchestration, architecture, and security: `opus` (`claude-opus-5-5`, effort `high` or `xhigh`).
- Docs and lookups: `haiku` (`claude-haiku-5-5`, effort `low`).

```bash
# Daily coding (default)
claude --model sonnet --effort medium

# Architecture, orchestration, or security audit
claude --model opus --effort high
claude --model opus --effort xhigh

# Docs and quick lookups
claude --model haiku --effort low
```

### 2. Codex (`codex`)

- Default daily coding: `gpt-6-luna` (`medium`).
- Named `-p` profiles in `~/.codex/<name>.config.toml`:
  - `orchestrate`: `gpt-6.2-sol`, effort `high`
  - `deep`: `gpt-6.2-astra`, effort `xhigh`
  - `review`: `gpt-6.1-terra`, effort `high`
  - `code`: `gpt-6-luna`, effort `medium`
  - `fast`: `gpt-5.6-luna`, effort `low`

```bash
# Daily coding
codex -p code
codex -m gpt-6-luna -c model_reasoning_effort="medium"

# Named profile invocations
codex -p fast         # gpt-5.6-luna (low)
codex -p orchestrate  # gpt-6.2-sol (high)
codex -p review       # gpt-6.1-terra (high)
codex -p deep         # gpt-6.2-astra (xhigh)
```

### 3. OpenCode (`opencode`)

Covers OpenCode Go, NVIDIA NIM Free, GitHub Copilot, Google, Meta, and OpenAI providers:

- **Tier 0 Free (`low`)**: `nvidia/z-ai/glm-5.3-flash`, `nvidia/nvidia/nemotron-3.5-lightning-30b-a3b`, `opencode-go/hy4-flash-free`, `opencode/deepseek-v4.1-flash-free`
- **Tier 1 Coder (`medium`)**: `opencode-go/gpt-6-luna`, `opencode-go/kimi-k3.1-pro`, `opencode-go/deepseek-v4-pro`, `opencode-go/muse-spark-1.3-contributor`
- **Tier 2 Orchestrator (`high`)**: `google/gemini-4-neon`, `openai/gpt-6.2-sol`, `openai/gpt-6.1-terra`, `github-copilot/claude-sonnet-5.5`
- **Tier 3 Creative/Multimodal (`medium`)**: `google/gemini-4-hydrogen`

```bash
# Tier 0 Free sweep
opencode run -m nvidia/z-ai/glm-5.3-flash --variant low "<prompt>"

# Tier 1 Coder implementation
opencode run -m opencode-go/gpt-6-luna --variant medium "<prompt>"

# Tier 2 Orchestrator / review
opencode run -m google/gemini-4-neon --variant high "<prompt>"

# Tier 3 Creative / multimodal
opencode run -m google/gemini-4-hydrogen --variant medium "<prompt>"
```

### 4. GitHub Copilot (`copilot`)

- Default: `gpt-6-luna` (`medium`, `autoTier: balance`).
- Planning: `planModel: claude-sonnet-5.5` (`planEffortLevel: high`).
- Subagents: `claude-haiku-5.5` or `mai-code-2-flash` (`low`).

```bash
# Default balanced session
copilot --model gpt-6-luna

# Planning / review escalation
copilot --model claude-sonnet-5.5

# Fast subagent / lookup
copilot --model claude-haiku-5.5
```

### 5. Muse Code (`muse`)

- Daily coding: `muse-wonder-1.0` (`medium`) and `muse-spark-1.3` (`medium`).
- Deep review and architecture: `muse-wonder-full-1.0` (`high`).
- Fast triage: `muse-ember-1.0` (`low`).

```bash
# Daily coding
muse --model muse-spark-1.3 --effort medium
muse --model muse-wonder-1.0 --effort medium

# Deep review / architecture
muse --model muse-wonder-full-1.0 --effort high

# Fast triage
muse --model muse-ember-1.0 --effort low
```

### 6. Cursor Pro+ (`cursor` / `agent`)

- Daily coding: Cursor first-party pool (`auto` / Composer) plus `gpt-6-luna` / `claude-sonnet-5.5` (`medium`).
- Reserve the third-party frontier pool strictly for Plan mode and architecture.

```bash
# Daily coding on first-party pool
agent --model auto

# Explicit coder model
agent --model gpt-6-luna
```

### 7. Antigravity (`agy`)

- Coordinator/orchestrator: `Gemini 4 Neon (High)`.
- Coding and research subagents: `flash` / `Gemini 4 Hydrogen (Medium)`.
- Trivial sweeps: `Gemini 3.8 Flash (Low)`.

```bash
# Interactive coordinator session (Gemini 4 Neon High)
agy chat

# Delegate coding/research subagents to flash / Gemini 4 Hydrogen (Medium)
# and trivial file sweeps to Gemini 3.8 Flash (Low).
```

---

## Mapping to Loops, Personas, and Packs

### Loops (`loops/*/loop.yaml`)

| Loop | Tier | Runner | Model | Effort |
|------|------|--------|-------|--------|
| `cra-maintenance` | L1 | `opencode` | `nvidia/z-ai/glm-5.3-flash` | `low` |
| `oss-daily-briefing` | L1 | `opencode` | `nvidia/z-ai/glm-5.3-flash` | `low` |
| `oss-triage` | L2 | `opencode` | `opencode-go/gpt-6-luna` | `low` |
| `cna-maintenance` | L3 | `opencode` | `opencode-go/gpt-6-luna` | `medium` |
| `cpa-maintenance` | L3 | `opencode` | `opencode-go/gpt-6-luna` | `medium` |
| `cva-maintenance` | L3 | `opencode` | `opencode-go/gpt-6-luna` | `medium` |
| `oss-pr-monitor` | L3 | `opencode` | `opencode-go/gpt-6-luna` | `medium` |

Override a loop run from the CLI or environment when escalating an incident:

```bash
agent-toolkit loop run oss-triage --runner opencode --model google/gemini-4-neon --effort high
```

### Personas (`personas/*.md`)

Each persona declares `model_tier`, `effort`, and `recommended_models` in its YAML frontmatter (validated by `schemas/persona-frontmatter.schema.json`):

| Persona | `model_tier` | `effort` | `recommended_models` |
|---------|--------------|----------|----------------------|
| `architect` | `orchestrator` | `high` | `claude:opus`, `google/gemini-4-neon`, `openai/gpt-6.2-sol` |
| `implementer` | `coder` | `medium` | `claude:sonnet`, `codex:gpt-6-luna`, `opencode-go/gpt-6-luna`, `muse:muse-spark-1.3` |
| `reviewer` | `orchestrator` | `high` | `openai/gpt-6.1-terra`, `google/gemini-4-neon`, `claude:opus` |
| `researcher` | `economy` | `low` | `nvidia/z-ai/glm-5.3-flash`, `claude:haiku`, `google/gemini-3.8-flash` |
| `writer` | `economy` | `low` | `claude:haiku`, `google/gemini-3.8-flash`, `opencode-go/glm-5.3-flash` |

### Packs (`packs/*.yaml`)

Packs declare an `ai.routing` block pointing to `config/model-routing.yaml` with per-pack tier defaults (`economy`, `coder`, `orchestrator`, `creative`) so switching context keeps model selection consistent.

---

## Cross-Vendor Review Pairings

Review non-trivial changes using a model family different from the author to reduce shared blind spots:

- Code authored with `claude:sonnet`: review with `codex:review` (`gpt-6.1-terra`), `opencode:openai/gpt-6.1-terra`, or `opencode:google/gemini-4-neon`.
- Code authored with `codex:code` (`gpt-6-luna`) or `opencode-go/gpt-6-luna`: review with `claude:opus` or `opencode:google/gemini-4-neon`.
- Code authored with `muse:muse-spark-1.3`: review with `codex:review` or `claude:opus`.
- Code authored with `copilot:gpt-6-luna`: review with `copilot:claude-sonnet-5.5` or `claude:opus`.
