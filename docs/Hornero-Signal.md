# Hornero Signal on This Workstation

Hornero Signal is the visual language and experience layer shipped by the
**HorneroOS v0.3.0** packages (`hornero-shell 2.2.1`, `hornero-config 0.14.1`,
`horneroctl-bin 1:0.3.1`, `hornero-greeter 1.6.0`, `hornero-greeter-greetd 0.5.0`).
This repository does not implement any part of Hornero Signal — it keeps only
personal extension seams on top of the installed OS packages.

## What HorneroOS Packages Own

| Area                                                                                          | Owner                                                                    | Notes                                                                  |
|-----------------------------------------------------------------------------------------------|--------------------------------------------------------------------------|------------------------------------------------------------------------|
| Themes `hornero-signal-night`, `-day`, `-contrast` + curated theme packs                      | `HorneroOS/config`                                                       | Schema v2 semantic roles + 16-color terminal ramps                     |
| Hornero Chromatic (wallpaper or seed palettes, contrast-gated)                                | `HorneroOS/config`, `HorneroOS/shell`, `horneroctl appearance chromatic` | Theme id `hornero-chromatic`; state under XDG Hornero paths            |
| Layouts, presets, bars, Launcher, Dashboard, Control Center                                   | `HorneroOS/shell`                                                        | Switched in Control Center or via `horneroctl shell preset`            |
| Experience modes (Focus, Everyday, Signal, Gaming, Studio)                                    | `HorneroOS/shell`, `horneroctl mode`                                     | `horneroctl mode set signal`; `mode reset --yes` restores factory      |
| PluginKit 3 extensions & desktop deck                                                         | `HorneroOS/shell`, `HorneroOS/plugins`                                   | Minisign-verified catalog installed via `horneroctl` or Control Center |
| Hyprland Lua factory, `fontconfig`, `fastfetch`, Kitty/Alacritty/Ghostty palettes, wallpapers | `HorneroOS/config`                                                       | Factory files are never duplicated in `~/.dotfiles`                    |
| Typography (IBM Plex Sans, Mono, Sans Condensed)                                              | `ttf-ibm-plex` dependency                                                | Material Symbols and Rubik are retired                                 |

## What This Dotfiles Overlay Keeps

- No default Hyprland `*-user.lua` overrides are tracked in this repo:
  HorneroOS factory `monitors.lua` and `keybindings.lua` apply cleanly out of
  the box, and per-host `*-user.lua` or `window-rules-user.lua` hooks remain
  available under `~/.config/hypr/hyprland.lua.d/` for local customization.
- Personal `horneroctl` profiles under `home/dot_config/hornero/profile-bundles/`
  (for example `guitarra-discord-llamada`).
- Minimal `home/dot_config/gtk-3.0/` user bookmarks; product `fontconfig`,
  `fastfetch`, `kitty`, `yazi`, `copyq`, `veasel/tui-theme`, pacman Python-tool
  hooks, and wallpaper defaults were retired or promoted upstream to
  `hornero-config` (see [Chezmoi Migration Ledger](Chezmoi-Migration-Ledger.md)).

## Personal Preferences: Where They Live

Everything visible is a setting in HorneroOS, not a patch in dotfiles:

| Preference                                          | Mechanism                                                                                                      |
|-----------------------------------------------------|----------------------------------------------------------------------------------------------------------------|
| Theme, contrast, wallpaper-derived palette          | Control Center Appearance, or `horneroctl appearance theme set <id>` / `horneroctl appearance chromatic apply` |
| Layout, bar thickness, density, radii, glow, motion | Control Center; persisted in `~/.config/hornero/shell.json`                                                    |
| Experience mode and per-mode overrides              | Control Center Experience, or `horneroctl mode set <mode>`                                                     |
| Extra Chromatic app targets                         | Manifests in `~/.config/hornero/chromatic/templates.d/`                                                        |
| Keybinds, monitors, window rules                    | `*-user.lua` extension hooks under `~/.config/hypr/hyprland.lua.d/`                                            |

`~/.config/hornero/shell.json` and `~/.local/state/hornero` are live runtime
state written by Hornero Shell. They are deliberately **not** tracked or
templated by `chezmoi` so applies never fight the Shell’s own settings or
migrations.

## Upgrading Existing Workstations

1. Ensure HorneroOS packages are current (`hornero-shell`, `hornero-config`,
   `hornero-greeter`, `horneroctl-bin`).
2. Retire any leftover pre-HorneroOS shadow files cleanly:

   ```bash
   ./scripts/cleanup-hornero-shadows.sh --dry-run
   ./scripts/cleanup-hornero-shadows.sh --apply
   ```

3. Legacy fonts (`ttf-material-symbols-variable-git`, `ttf-rubik-vf`) are no
   longer required by Hornero Signal and can be removed if still present.
