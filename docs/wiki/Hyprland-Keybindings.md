# Hyprland Keybindings

Reference and conflict-resolution record for the HorneroOS Hyprland keybindings
and historical `.dotfiles` (i3 + hyprlang + Lua) shortcuts.

> [!NOTE]
> Factory HorneroOS bindings live in `HorneroOS/config`
> (`desktop/hypr/hyprland.lua.d/keybindings.lua`, installed to
> `/etc/xdg/hypr/hyprland.lua.d/keybindings.lua`). Optional local-only overrides
> can be placed in `~/.config/hypr/hyprland.lua.d/keybindings-user.lua` (no
> default override is tracked in `~/.dotfiles`). Managed GUI remaps live in
> `~/.config/hypr/hornero-keybinds.lua`.
> See also the [HorneroOS shortcut guide](https://horneroos.com/docs/desktop/shortcuts/).

## Historical Integration & Conflict Decisions

Historical bindings from `.dotfiles` (`fe01731d` i3, `8a8c23fc` / `52780595~1`
hyprlang, and `b2aaff10~1` Lua) were evaluated against HorneroOS `keybindings.lua`
case by case:

| Historical Combo             | Historical Action                                     | Current HorneroOS State                                                                       | Conflict | Decision & Rationale                                                                                                                                                                                                                                                                                                                                                                                                                    |
|------------------------------|-------------------------------------------------------|-----------------------------------------------------------------------------------------------|----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `Super+KP_1..9,0`            | Switch to workspace 1–10 (numpad)                     | Missing in factory `keybindings.lua`                                                          | No       | **Integrated** via XKB level-0 keysyms `KP_End..KP_Insert` (`KP_End`..`KP_Prior`, `KP_Insert`). Under Hyprland `0.57` with `numlock_by_default = true` and `resolve_binds_by_sym = false`, `KP_1..KP_0` do not match keycode lookup, whereas `KP_End..KP_Insert` match regardless of NumLock or `Shift`, work in `hyprctl binds -j` and `horneroctl hardware keyboard rebind list`, and leave `Super+1..0` intact for workspace badges. |
| `Super+Shift+KP_1..9,0`      | Move window to workspace 1–10 (numpad)                | Missing                                                                                       | No       | **Integrated** (`Super+Shift+KP_End..KP_Insert` -> `hl.dsp.window.move({ workspace = "1".."10" })`).                                                                                                                                                                                                                                                                                                                                    |
| `Super+Ctrl+Shift+KP_1..9,0` | Move window silently to workspace 1–10 (numpad)       | Missing                                                                                       | No       | **Integrated** (`Super+Ctrl+Shift+KP_End..KP_Insert` -> `hl.dsp.window.move({ workspace = "1".."10", follow = false })`).                                                                                                                                                                                                                                                                                                               |
| `Super+Alt+Left` / `Right`   | Previous / next workspace                             | Unbound (`Super+Alt+H/L` are scrolling column moves)                                          | No       | **Integrated** (`hl.dsp.focus({ workspace = "e-1" })` / `"e+1"`), providing arrow-key workspace stepping alongside `Super+Tab` / `Super+Shift+Tab`.                                                                                                                                                                                                                                                                                     |
| `Super+Ctrl+Left` / `Right`  | `next-workspace` (i3)                                 | `Super+Ctrl+Left/Right/Up/Down` = direct resize                                               | Yes      | **Kept HorneroOS**: direct window resizing on `Super+Ctrl+Arrows/HJKL` is canonical in HorneroOS.                                                                                                                                                                                                                                                                                                                                       |
| `Super+L`                    | `movefocus, r` (`52780595~1`) and `lock` (`8a8c23fc`) | `Super+L` = Lock screen (`horneroctl shell ipc -- call lock lock`)                            | Yes      | **Kept HorneroOS**: `Super+L` is canonical lock across HorneroOS & Niri; duplicate focus-right caused both actions to fire (`HorneroOS/config#167`). Focus right remains `Super+Right`.                                                                                                                                                                                                                                                 |
| `Super+O`                    | `horneroctl apps toggle dashboard --yes`              | Factory: `scrolloverview:overview, toggle`                                                    | Yes      | **Kept HorneroOS**: factory `Super+O` toggles `scrolloverview` and `Super+D` opens Dashboard; the redundant personal `keybindings-user.lua` override was removed from `~/.dotfiles`.                                                                                                                                                                                                                                                       |
| `Super+Ctrl+P`               | Dashboard / polybar toggle                            | Unbound (`Super+D` is Dashboard)                                                              | No       | **Rejected**: `Super+D` is the canonical HorneroOS Dashboard shortcut; avoid duplicate alias clutter.                                                                                                                                                                                                                                                                                                                                   |
| `Super+V`                    | `horneroctl capture clipboard`                        | `hornero-clipboard`                                                                           | Yes      | **Kept HorneroOS**: `hornero-clipboard` wraps Hornero Shell clipboard with CLI fallback (`HorneroOS/config#202`).                                                                                                                                                                                                                                                                                                                       |
| `Super+Shift+G`              | Interactive gaps (`gaps-interactive.sh`)              | In-process `helpers.gaps_interactive()`                                                       | No       | **Kept & Hardened**: runs in-process without blocking `os.execute` / `io.popen`.                                                                                                                                                                                                                                                                                                                                                        |
| `Super+Shift+F`              | Smart float (`smart-float.sh`)                        | In-process `helpers.smart_float()`                                                            | No       | **Kept & Fixed**: uses logical scaled monitor dimensions, explicit fullscreen unset and `"set"`/`"unset"` float dispatch (`hl.dispatch`), and non-blocking `hl.notification.create` / `hl.exec_cmd` notifications without `os.execute` or `io.popen`.                                                                                                                                                                                   |
| `Super+Z` / `Super+Shift+Z`  | i3 scratchpad show / move                             | `Super+S` / `Super+Shift+S` (`special:magic`)                                                 | Replaced | **Kept HorneroOS**: `Super+S` / `Super+Shift+S` is canonical HorneroOS scratchpad.                                                                                                                                                                                                                                                                                                                                                      |
| `Super+Shift+C`              | i3 config reload                                      | `Super+Shift+R` (`hyprctl reload`)                                                            | Replaced | **Kept HorneroOS**: `Super+Shift+R` is canonical Hyprland reload.                                                                                                                                                                                                                                                                                                                                                                       |

## Applications and Utilities

| Keybinding             | Function                                                                          |
|------------------------|-----------------------------------------------------------------------------------|
| `Super+Return`         | Terminal (`exo-open --launch TerminalEmulator`)                                   |
| `Super+T`              | Terminal                                                                          |
| `Ctrl+Space`           | Application launcher (`horneroctl apps launch`)                                   |
| `Super+V`              | Clipboard manager (`hornero-clipboard`)                                           |
| `Super+?` or `Super+/` | Keyboard shortcuts help overlay (`horneroctl hardware keyboard keys`)             |
| `Super+D`              | Dashboard (Quickshell IPC `drawers toggle dashboard`)                             |
| `Super+Shift+B`        | Shell layout picker (Quickshell IPC `drawers toggle layoutPicker`)                |
| `Super+N`              | Notification center (Quickshell IPC `drawers toggle sidebar`)                     |
| `Alt+Shift+Tab`        | Task switcher (`horneroctl apps switcher prev --yes`)                             |
| `Alt+Tab`              | Task switcher (`horneroctl apps switcher next --yes`)                             |
| `Super+E`              | Yazi in a new window from the configured terminal                                 |
| `Super+F`              | GUI file manager (`exo-open --launch FileManager`)                                |
| `Super+W`              | Web browser (`exo-open --launch WebBrowser`)                                      |
| `Print`                | Screenshot of the current screen (`horneroctl capture screenshot --yes`)          |
| `Shift+Print`          | Screenshot with region selection (`horneroctl capture screenshot --region --yes`) |

## Window Management

| Keybinding           | Function                                                    |
|----------------------|-------------------------------------------------------------|
| `Super+Shift+Q`      | Close focused window                                        |
| `Alt+Q`              | Close focused window                                        |
| `Alt+F4`             | Close focused window                                        |
| `Super+Shift+F`      | Smart floating (toggle + center + proportional resize)      |
| `Super+Ctrl+C`       | Center floating window                                      |
| `Super+M`            | Toggle fullscreen                                           |
| `Super+Shift+M`      | Toggle maximize (fullscreen, mode 1)                        |
| `Super+Shift+Space`  | Focus toggle (floating <-> tiled / last)                    |
| `Super+Space`        | Toggle tiling/floating                                      |
| `Super+P`            | Focus next in group (`hl.dsp.group.next()`)                 |
| `Super+C`            | Focus previous in group (`hl.dsp.group.prev()`)             |
| `Super+U`            | Promote focused window to its own column (scrolling layout) |
| `Super+'`            | Toggle focus fit mode (center <-> fit)                      |
| `Super+Shift+P`      | Pin window to all workspaces                                |
| `Super+Ctrl+W`       | Toggle layout profile (scrolling <-> dwindle)               |
| `Super+Ctrl+Shift+W` | Force scrolling profile                                     |
| `Super+Ctrl+Alt+W`   | Force dwindle profile                                       |

## Window Focus

| Keybinding         | Function                                               |
|--------------------|--------------------------------------------------------|
| `Super+H` / `Left` | Focus window left                                      |
| `Super+J` / `Down` | Focus window down                                      |
| `Super+K` / `Up`   | Focus window up                                        |
| `Super+Right`      | Focus window right (kept separate from `Super+L` lock) |

## Window Movement

| Keybinding                            | Function          |
|---------------------------------------|-------------------|
| `Super+Shift+H` / `Super+Shift+Left`  | Move window left  |
| `Super+Shift+J` / `Super+Shift+Down`  | Move window down  |
| `Super+Shift+K` / `Super+Shift+Up`    | Move window up    |
| `Super+Shift+L` / `Super+Shift+Right` | Move window right |

## Window Resizing

| Keybinding               | Function             |
|--------------------------|----------------------|
| `Super+R`                | Enter resize mode    |
| `Super+Ctrl+H` / `Left`  | Resize shrink width  |
| `Super+Ctrl+J` / `Down`  | Resize grow height   |
| `Super+Ctrl+K` / `Up`    | Resize shrink height |
| `Super+Ctrl+L` / `Right` | Resize grow width    |

## Workspace Navigation

| Keybinding                           | Function                                                                                       |
|--------------------------------------|------------------------------------------------------------------------------------------------|
| `Super+1-9,0`                        | Switch to workspace 1–10                                                                       |
| `Super+KP_End..KP_Insert`            | Switch to workspace 1–10 (numpad 1–0, NumLock-invariant)                                       |
| `Super+Tab` / `Super+Alt+Right`      | Next workspace (`e+1`)                                                                         |
| `Super+Shift+Tab` / `Super+Alt+Left` | Previous workspace (`e-1`)                                                                     |
| `Super+Mouse Wheel Down/Up`          | Next / previous workspace (`e+1` / `e-1`)                                                      |
| `Super+O`                            | Toggle ScrollOverview (factory; `Super+D` opens Dashboard)                                     |

## Window to Workspace

| Keybinding                           | Function                                     |
|--------------------------------------|----------------------------------------------|
| `Super+Shift+1-9,0`                  | Move window to workspace 1–10                |
| `Super+Shift+KP_End..KP_Insert`      | Move window to workspace 1–10 (numpad 1–0)   |
| `Super+Ctrl+Shift+1-9,0`             | Move window silently (no switch)             |
| `Super+Ctrl+Shift+KP_End..KP_Insert` | Move window silently (numpad 1–0, no switch) |

## Scratchpad (Special Workspace)

| Keybinding      | Function                           |
|-----------------|------------------------------------|
| `Super+S`       | Toggle special workspace (`magic`) |
| `Super+Shift+S` | Move window to special workspace   |

## Scrolling Layout (Niri-style)

| Keybinding                                | Function                                     |
|-------------------------------------------|----------------------------------------------|
| `Super+Alt+H`                             | Move layout viewport one column to the left  |
| `Super+Alt+L`                             | Move layout viewport one column to the right |
| `Super+Alt+,`                             | Swap active column with left neighbor        |
| `Super+Alt+.`                             | Swap active column with right neighbor       |
| `Super+Alt+-` / `Super+Alt+=`             | Decrease/increase column width preset        |
| `Super+Alt+Shift+-` / `Super+Alt+Shift+=` | Fine resize column width                     |
| `Super+Alt+F`                             | Fit active column into view                  |
| `Super+Alt+Shift+F`                       | Fit visible columns into view                |

## Group Management

| Keybinding      | Function                       |
|-----------------|--------------------------------|
| `Super+G`       | Toggle group                   |
| `Super+,`       | Focus previous member in group |
| `Super+.`       | Focus next member in group     |
| `Super+Shift+O` | Lock/unlock active group       |

## Gaps Control

| Keybinding      | Function                                                   |
|-----------------|------------------------------------------------------------|
| `Super+Shift+G` | Interactive gaps adjustment (`helpers.gaps_interactive()`) |

## System Controls

| Keybinding      | Function                                               |
|-----------------|--------------------------------------------------------|
| `Super+Ctrl+B`  | Toggle Bar (Quickshell)                                |
| `Super+X`       | Power menu (session drawer via `horneroctl shell ipc`) |
| `Super+L`       | Lock screen (Quickshell IPC lock)                      |
| `Super+Shift+R` | Reload Hyprland configuration                          |
| `Super+Shift+E` | Exit Hyprland                                          |

## Media, Volume, and Brightness Controls

| Keybinding                             | Function               |
|----------------------------------------|------------------------|
| `XF86AudioPlay` / `Pause`              | Play/pause media       |
| `XF86AudioNext` / `Prev` / `Stop`      | Next / previous / stop |
| `XF86AudioRaiseVolume` / `LowerVolume` | Volume +5% / -5%       |
| `XF86AudioMute` / `MicMute`            | Toggle mute / mic mute |
| `XF86MonBrightnessUp` / `Down`         | Brightness +10% / -10% |
| `Shift+XF86MonBrightnessUp` / `Down`   | Brightness +1% / -1%   |

## Mouse Bindings

| Action              | Function      |
|---------------------|---------------|
| `Super+Left Click`  | Move window   |
| `Super+Right Click` | Resize window |

## Special Modes

### Resize Mode (`Super+R`)

- `H` / `Left` - Shrink width
- `J` / `Down` - Grow height
- `K` / `Up` - Shrink height
- `L` / `Right` - Grow width
- `Escape` / `Return` - Exit resize mode

## Configuration Files

- Factory bindings: `/etc/xdg/hypr/hyprland.lua.d/keybindings.lua`
- Optional local overrides: `~/.config/hypr/hyprland.lua.d/keybindings-user.lua` (not tracked in `~/.dotfiles`)
- Managed GUI remaps: `~/.config/hypr/hornero-keybinds.lua`
