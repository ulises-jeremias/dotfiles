# Ulises's 10-Point Unified Veasel & Studios Quickstart Guide

Practical reference for operating unified **Veasel** (`0.170.0-next.0+`), **Agent Toolkit** (`1.52.0`), **HorneroOS** (`horneroctl studio`), and declarative Veasel workspace config (`~/.config/veasel/` + `~/.local/share/veasel/workspace/`) across `colibri`, `pelicano`, and `hornero`. For full step-by-step journeys across all workflows, see `veasel/docs/guides/README.md`.

---

## 1. Enable Studios live (zero env vars, zero restart)

Default coding mode stays lightweight: when `creative-studio` and `social-studio` are disabled, Veasel starts zero media indexers, zero creative MCP servers, and zero social loops. Enable or disable any studio live across all surfaces:

- **Desktop (Vulpi):** Open **Projects** (`/projects`) as your unified hub, or open **Studios** (`/studios`, or `Ctrl+K` -> `Studios`) and toggle `creative-studio` or `social-studio`. Creative & Social tabs inside every 8-tab **Project Workbench** (`/projects/:id`) activate immediately (deep links `/creative` and `/social` remain supported).
- **TUI (`veasel-tui`):** Run `/projects`, `/attention`, `/studios`, `/doctor`, or `/intents` in the composer (or `Ctrl+P`) to inspect projects, triage approvals, and toggle studio profiles.
- **CLI (`veasel`):**

  ```bash
  veasel studios list
  veasel studios enable creative-studio
  veasel studios enable social-studio
  ```

Studio state persists atomically in SQLite (`store.v`) and `<workspace>/studios/<id>.json`.

## 2. Run Doctor (`veasel studios doctor` & `dots-creative-doctor`)

Before starting a production, probe host binaries, MCP bridges, HorneroOS PipeWire/GPU health, and vendored pixel-art tooling:

```bash
# Veasel Studio Doctor (delegates OS/PipeWire/hardware checks to horneroctl studio doctor --json)
veasel studios doctor creative-studio
veasel studios doctor social-studio --json

# Workstation & dotfiles Doctor (checks pinned uv tools, Kdenlive/Blender/GIMP/Krita/OBS/REAPER, creative-transcribe, pxl.js)
dots-creative-doctor
dots-creative-doctor --verify
```

- **TUI:** Run `/doctor` or `/doctor social-studio`.
- **Desktop:** Click **Run Doctor** inside `/studios`, then use **Guided Setup** (`veasel studios setup creative-studio --creative-root ~/Videos --allow-community --apply`) only when you explicitly approve community plugins (`agent-toolkit-creative-studio`) or tool installs. Veasel never runs silent `sudo`.

## 3. Start Durable People & World Studio

Durable collaborators live in `~/.local/share/veasel/workspace/people/<id>.json` (`agent-toolkit/person@1`), seeded declaratively from `~/.config/veasel/people.seed.json` via `dots-veasel-sync`:

- **Creative & Social Team:** `creative-director`, `community-manager`, `video-editor`, `motion-designer`, `audio-engineer`, `visual-designer`, `media-qa-reviewer`.
- **Start a real session:** Open **People** (`/people` in Desktop, **Project Workbench -> People**, or `/studios` -> People in TUI) and click **Start**. Veasel spawns a canonical `PersonSession` (`POST /v1/people/:id/start`) bound to `preferred_provider`, `preferred_model`, `skills`, `mcp_servers`, and `budget`. Adaptive `/teamwork` chooses between `single_direct`, `single_agent_multi_role`, `subagent_team`, and `full_teamwork` according to task scope.
- **Truthful World presence & Dual Visual Register:** Open `/world` and switch to **Creative & Social Studio** (`4`). Workstations (`Director's Desk`, `Edit Suite`, `Motion & Sound Booth`, `Social Dispatch Desk`) show characters **only** while a real `PersonSession` or `/teamwork` run is active. Idle People stay in the roster. Toggle between `Workshop` (Atelier portraits + World) and `Executive` (geometric role emblems, `/world` hidden from the primary rail) in **Theme Studio** or `Ctrl+K` -> `Toggle visual register`. `dots-veasel-sync` defaults `colibri`/`pelicano` to `VEASEL_UI_PRESET=workshop` and `hornero` to `VEASEL_UI_PRESET=executive`.

## 4. Creative Studio Lifecycle & Native Apps

Creative projects follow the 11-stage `project.json` (`schema: 2`, auto-migrating v1) lifecycle inside **Project Workbench -> Creative** (`/projects/:id?tab=creative` or `/creative`) and via `creative_project.py`:

`brief -> research -> brand -> script -> capture -> edit -> revision -> render -> qa -> delivery -> archive`

- **Native editable formats first:** `.kdenlive` (Kdenlive/MLT), `.blend` (Blender), `.svg` (Inkscape), `.xcf` (GIMP), `.kra` (Krita), `.rpp` (REAPER), `.aup3` (Audacity). Sources in `sources/` are SHA-256 verified and never overwritten; edits stay in `edit/` and exports in `export/`.
- **In-app preview & native launch:** Preview videos, audio waveforms, images, and `.srt`/`.ass` subtitles in `/creative`. Click **Open in Native App** to launch allowlisted project files directly via hardened `desktop.open_path` (`SEC-01`).
- **Pixel art (`.px.js`):** Edit `.px.js` DSL files in `/code` (never passed to `desktop.open_path`), render via vendored `skills/design/pxl-pixel-art/bin/pxl.js` (Node `>= 22.18`), and inspect PNG/sprite sheets in `/creative`.
- **Transcription (`faster-whisper`):** Always pre-decode audio to 16 kHz mono PCM WAV via `ffmpeg` (`creative-transcribe` / `creative_project.py transcribe`) to avoid `PyAV >= 15` crashes on Python 3.14. No transcript means no captions claim.

## 5. Flagship HorneroOS & Creative Asset Discovery

Your public flagship projects are registered in `~/.config/veasel/veasel.manifest.json` (`HorneroOS`, `Vulpi`, `Vlang Science`, `Veasel`, `Agent Toolkit`, `Create Awesome App`, and `Creative & Social Studio Hub`):

- **Flagship trailer root:** `~/Videos/hornero-flagship-trailer/` (uses official HorneroOS SVG/brand assets from `HorneroOS/{config,shell,website}` and `horneroctl studio` captures; outputs `16:9` master, `1080x1920` vertical short, social cut, layered thumbnail, `.kdenlive`, `.blend`, `project.json`, `qa/`, and `REPRO.md`).
- **Asset discovery:** `/creative` indexes explicitly enabled `discovery_roots` into `store.v` SQLite FTS5 (`creative_assets`) with SHA-256 deduplication, thumbnail cache, origin repo/URL provenance, and rights tags (`first-party-oss`, `authorized-capture`, `cc-licensed`, `unverified-hold`). Zero background watchers run when Creative Studio is off.

## 6. Social Studio: Draft-Only, YouTube Tier-1 & X `xurl` Pay-Per-Use

Social Studio supports **YouTube Data API v3** as a Tier-1 channel (resumable uploads, metadata edits, comment/feedback ingest, and quota-honest polling under explicit approval gates) alongside **X (`xurl`)** and **GitHub Discussions**:

X retired legacy Free/Basic ($200/mo)/Pro ($5,000/mo) tiers for new signups and moved to **Pay-Per-Use prepaid credits** in the X Developer Console. Consumer **X Premium / Basic subscriptions do NOT grant X Developer API v2 access**.

- **Draft-Only (`$0` API spend):** Works out of the box with no credentials or credits. Drafts, brand linting, allowlist filtering, calendar planning, Review Inbox, and 1-click export run offline.
- **Guided YouTube & X connection:** Connect YouTube OAuth (`POST /v1/social/youtube/connect`) or `xdevplatform/xurl` OAuth 2.0 PKCE loopback auth (`POST /v1/social/x/connect`). Tokens stay in OS keychain (`secret_store.v`) or `~/.xurl/auth.yml`, never in `brands/*.yaml` or LLM prompts.
- **Pre-flight cost & safety:** Social Studio estimates X Pay-Per-Use credit costs before API execution (notably ~$0.015 text post vs ~$0.200 post with URL, ~$0.005/post read) and tracks YouTube quota units honestly. Account identity comes strictly from verified endpoints (`/2/users/me` / `channels?mine=true`) or stays `Unverified / Draft-Only`. `auto_reply_enabled` is hard-locked `false` by default.

## 7. Personal Brand (`brands/ulises.yaml`) & Public Allowlist

Your editorial profile lives at `~/.local/share/veasel/workspace/brands/ulises.yaml` (`agent-toolkit/social-brand@1`, sourced from `~/.config/veasel/brands/ulises.yaml`):

- **Voice & languages:** Technical, direct, concise, artifact-grounded (`en` primary for international devs; `es-AR` natural Rioplatense/LatAm technical Spanish when appropriate).
- **Deterministic pre-publish linter:** Rejects generic AI hype (`delve`, `game-changer`, `revolutionize`, `tapestry`, `unlock the power`, `seamless`, etc.) and enforces **zero em dashes (`\u2014`) and zero `--` em-dash substitutes** in personal social copy. Every technical or benchmark claim requires an artifact citation (`repo_file`, `commit_sha`, `pr_url`, `release_tag`, `test_output`, `benchmark_artifact`).
- **Fail-closed public allowlist:** Only repositories marked `public_visibility: true` and `social_allowlist: true` in `projects.yaml` and `brands/ulises.yaml` enter Social Studio. `nanlabs/*`, `skypiea*`, `Skypiea-Home`, `.audit-private`, and private client workspaces are blocked at the filesystem and API filter layers before any LLM prompt.

## 8. Unified Mission Control Attention, Intents & Feedback Loop

Manage long-lived priorities and approvals in `~/.local/share/veasel/workspace/intents/*.json` (sourced from `~/.config/veasel/intents/`), Desktop (`/mission-control` Attention tab & **Project Workbench -> Feedback / Social**), or TUI (`/attention` & `/intents`):

- **Unified Attention inbox (`GET /v1/attention`):** Aggregates pending edit/shell/MCP approvals, social review drafts, external community feedback escalations, lease alerts, and paused loops in one prioritized queue.
- **Feedback-to-Engineering loop:** Triage ingested GitHub Discussions, YouTube comments, or X mentions inside **Feedback** (`/v1/feedback/*`) and promote verified items directly into project Goals (`goals.v` supports both Git worktree goals and non-git project goals).

- **Natural-language diffs:** Propose intent edits in Focus or `/intents` (`POST /v1/intents/parse-diff`), review the structured diff, and apply (`POST /v1/intents/:id/apply-diff`). Guardrails fail closed if an NL diff tries to weaken `public_source_allowlist`, enable `auto_reply_enabled`, disable `review_required`, or raise budget caps.
- **Review Inbox & idempotency:** Every social item moves through `draft -> review_pending -> approved -> scheduled -> publishing -> published | cancelled | failed`. Duplicate content hashes are blocked within the active window, each item carries a deterministic `idempotency_key`, and mid-flight cancellation enters `uncertain` for API reconciliation instead of blind retry.

## 9. Bounded Continuous Loops & Global Pause Kill-Switch

Continuous loops share host-local SQLite (`XDG_DATA_HOME/veasel/`) while coordinating multi-machine ownership via workspace `<workspace>/loops/<id>/lease.json` (`O_CREAT|O_EXCL` atomic lock, monotonic `fencing_token`, PID + `proc_start_ticks` reuse guard):

- **Offline & sleep safety:** Forward wall-clock sleep jumps (`wall_delta - monotonic_delta > max_skew`) and backward NTP jumps immediately fence stale leases and mark missed social slots `missed_window` instead of burst-replaying posts.
- **Global & per-account kill-switches:** Checked synchronously immediately before any loop step or external API write:

  ```bash
  # Pause all social publishing and loops immediately (or toggle Pause All in Desktop /social)
  curl -sS -X POST http://127.0.0.1:4097/v1/social/pause -H "Authorization: Bearer $VEASEL_TOKEN"
  ```

## 10. Non-Destructive Upgrade, Repair, Uninstall & Verification

All setup and teardown operations preserve `~/.config/veasel/`, `~/.local/share/veasel/workspace/{people,brands,intents}`, `~/Videos/`, native `.kdenlive`/`.blend`/`.xcf`/`.kra`/`.svg`/`.rpp` files, and `project.json`:

```bash
# Re-apply declarative Veasel host profile, manifest, UI preset, seeds, and studios
dots-veasel-sync --apply-only

# Upgrade or repair creative workstation links & MCP wiring
dots-creative-setup --verify
dots-creative-setup --repair

# Non-destructive disable/uninstall (stops MCP children/loops, removes managed MCP entries, keeps all user data)
veasel studios uninstall creative-studio
dots-creative-setup --uninstall
```
