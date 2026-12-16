# Creative Workstation

Personal machine provisioning for AI-assisted creative production (video,
motion, image, audio) with Agent Toolkit Creative Studio on Arch Linux /
HorneroOS.

**Layering:** `~/.dotfiles` installs personal media CLI utilities and pinned
Python creative tools on personal desktop hosts (`personal=true`, Arch Linux,
non-ephemeral, non-headless). HorneroOS Studio owns base creative desktop apps
(`kdenlive`, `blender`, `ffmpeg`, `gimp`, `krita`, `inkscape`, `obs-studio`),
and [agent-toolkit](https://github.com/ulises-jeremias/agent-toolkit) owns
Creative Studio skills, MCP registry entries, and workflows.

## Provisioned tooling

1. **Arch CLI media utilities** (`run_onchange_before_install-packages.sh.tmpl`):
   `mlt`, `sox`, `espeak-ng`, `wf-recorder`, `imagemagick`, `fluidsynth`
   (alongside `reaper`, `pipewire-jack`, `qpwgraph`).
2. **Pinned Python creative tools** (`run_onchange_after_install-creative-ai-tools.sh.tmpl`):
   - `mcp-kdenlive==0.3.0` (`kdenlive-mcp`)
   - `edge-tts==7.4.1` (`edge-tts`)
   - `scenedetect==0.7.3` (`scenedetect`)
   - `yt-dlp==2026.11.23` (`yt-dlp`)
   - `piper-tts==1.8.0` (`piper`)
   - `faster-whisper==1.2.1` (isolated `uv` venv + `~/.local/bin/creative-transcribe`
     executing `~/.local/share/creative-tools/creative-transcribe.py`)

## Setup, repair, & non-destructive uninstall (`dots-creative-setup`)

Run `dots-creative-setup` anytime to idempotently ensure Python tools, update
the Creative Studio plugin checkout, link it into Veasel, and wire `kdenlive`
MCP across detected harnesses (never runs silent `sudo`):

```bash
dots-creative-setup --dry-run                 # preview without touching files
dots-creative-setup --verify                  # apply + run dots-creative-doctor --verify
dots-creative-setup --repair                  # re-verify/repair wrapper, links, and MCP wiring
dots-creative-setup --uninstall               # remove studio MCP wiring & plugin links (preserves ~/.ai-workspace, ~/Videos, project.json, brands/, intents/)
dots-creative-setup --allowed-roots ~/Videos  # restrict KDENLIVE_MCP_ALLOWED_ROOTS
dots-creative-setup --rollback                # restore latest .bak-<timestamp> backups
```

## Diagnose & verify (`dots-creative-doctor`)

Checks `kdenlive`, `melt`, `ffmpeg`, `ffprobe`, `blender`, `inkscape`, `gimp`,
`krita`, `obs`, `reaper`, `audacity`, `uvx`, `kdenlive-mcp`, `blender-mcp`,
`horneroctl studio doctor --json`, vendored `pxl` via `agent-toolkit` (with
Node >= 22.18), optional `xurl`, and `creative-transcribe` (`faster-whisper` +
`ffmpeg` 16 kHz WAV pre-decode helper):

```bash
dots-creative-doctor          # human report (tools, packages, encoders, MCP wiring, horneroctl, pxl)
dots-creative-doctor --json   # machine-readable report
dots-creative-doctor --verify # verifies live kdenlive-mcp handshake + video encoder
kdenlive-mcp diagnose         # deep check from the MCP server itself
```

## Resource safety

Creative renders and local transcription are heavy. Bound long jobs explicitly:

```bash
systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 \
  horneroctl studio jobs submit --adapter melt-render \
  --input edit.kdenlive --output final.mp4 --execute --yes
```

## Multi-machine portability & cross-host safety (Scenario J)

- **Host-adaptive provisioning:** `chezmoi` templates gate creative tooling on
  `osid == "linux-arch"`, `personal == true`, `not .ephemeral`, and `not .headless`,
  while `dots-creative-doctor` probes `h264_nvenc` vs `libx264` dynamically per host
  with zero hardcoded GPU assumptions and zero secrets stored in git.
- **User state preservation:** Installing, upgrading, `--repair`, and `--uninstall`
  never overwrite or delete `~/.ai-workspace` (`people/`, `projects/`, `brands/`,
  `intents/`, `studios/`, `projects.yaml`) or `~/Videos`.
- **SQLite locality & cross-host lease fencing:** Veasel's runtime SQLite database
  (`XDG_DATA_HOME/veasel/`) remains strictly host-local so syncing `~/.ai-workspace`
  never corrupts WAL files. Continuous loop execution across hosts sharing
  `~/.ai-workspace` coordinates via atomic `loops/<id>/lease.json` with `O_CREAT|O_EXCL`
  lock files and monotonically increasing `fencing_token` values.
