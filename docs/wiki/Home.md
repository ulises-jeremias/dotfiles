<p align="center">
  <img src="https://github.com/ulises-jeremias/dotfiles/blob/main/static/header.png?raw=true" alt="HorneroConfig" style="width: 100%;">
</p>

<div align="center">
  <h1>🏠 HorneroConfig - Comprehensive Dotfiles Framework</h1>

[Docs](https://github.com/ulises-jeremias/dotfiles/tree/main/docs) |
[HorneroOS Docs](https://www.horneroos.com/docs) |
[Contributing](https://github.com/ulises-jeremias/dotfiles/blob/main/CONTRIBUTING.md)

</div> <!-- center -->

> [!WARNING]
> **Historical archive:** this wiki preserves an earlier pre-HorneroOS
> workstation setup. Package, installation, and feature details below no longer
> describe the current repository or HorneroOS v0.3.0. For the current personal
> HorneroOS overlay (`hornero`, `colibri`, `pelicano`), start with the
> [repository README](https://github.com/ulises-jeremias/dotfiles) and
> [`docs/README.md`](https://github.com/ulises-jeremias/dotfiles/blob/main/docs/README.md);
> for the operating system itself, see
> [horneroos.com/docs](https://www.horneroos.com/docs).

<div align="center">

[![HorneroOS](https://img.shields.io/badge/HorneroOS-v0.3.0-ffb0ca)](https://www.horneroos.com)
[![AUR hornero-config](https://img.shields.io/aur/version/hornero-config?label=hornero-config)](https://aur.archlinux.org/packages/hornero-config)
[![AUR hornero-shell](https://img.shields.io/aur/version/hornero-shell?label=hornero-shell)](https://aur.archlinux.org/packages/hornero-shell)
[![License: MIT][licensebadge]][licenseurl]

</div>

You might be here looking for (Linux) rice reference or to (full?) replicate my personal
configuration of my favorite Window Managers and several apps as well. ⛄

HorneroConfig is your artisanal toolkit for crafting the perfect digital workspace.
Named after the industrious hornero bird, renowned for its skillful nest-building,
our framework empowers you to construct a robust, functional, and personalized computing environment.

Perfectly suited for a wide array of Desktop Environments and Window Managers,
HorneroConfig thrives across different platforms including [GitHub Codespaces](https://docs.github.com/codespaces/customizing-your-codespace/personalizing-codespaces-for-your-account#dotfiles), [Gitpod](https://www.gitpod.io/docs/config-dotfiles), [VS Code Remote - Containers](https://code.visualstudio.com/docs/remote/containers#_personalizing-with-dotfile-repositories), or even Linux distributions that are not Arch Linux.

Backed by the versatile [Chezmoi](https://www.chezmoi.io/), HorneroConfig stands out as a dotfiles manager
that adapts flexibly to your needs, streamlining machine setup and ensuring consistency across devices.
Embrace the spirit of the hornero, and let HorneroConfig transform your configurations
into a harmonious blend of elegance and efficiency.

## ✨ Key Features

- **🎨 Advanced Appearance Themes**: Switch between beautiful desktop themes instantly
- **🧠 Smart Colors**: Intelligent color adaptation for optimal readability and theme consistency
- **🐚 Quickshell**: Unified QML desktop shell (bar, launcher, dashboard, notifications, AI chat)
- **🎨 Material Design 3**: Intelligent color theming from wallpaper analysis
- **🌊 Hyprland**: Dynamic tiling Wayland compositor with smooth animations
- **📦 Easy Management**: Simple installation and configuration via chezmoi
- **🔧 100+ Scripts**: Comprehensive automation and utility scripts
- **🔄 Automatic Theming**: Seamless wallpaper-to-theme integration
- **🛡️ Security**: Built-in security auditing and hardening tools

Most were written from scratch. Core stack:

- **Compositor** 🌊 [Hyprland](https://hyprland.org) - Dynamic tiling Wayland compositor
- **Desktop Shell** 🐚 [Quickshell](https://quickshell.org) - Unified QML shell (bar, launcher, notifications, dashboard)
- **Launcher Fallback** 🚀 terminal prompt - lightweight rescue launcher
- **Notifications** 🔔 Built into Quickshell (replaces Mako)
- **Terminal Emulators** 🐾 [Kitty](https://sw.kovidgoyal.net/kitty/), [Alacritty](https://alacritty.org/), and [Ghostty](https://ghostty.org/) - choose an installed terminal in Hornero Settings; Hornero Config supplies matching native palettes
- **System monitors and visualizers** 📊 [btop](https://github.com/aristocratos/btop) and [Cava](https://github.com/karlstav/cava) follow the wallpaper-derived Hornero palette; btop samples at a measured 2-second cadence
- **Shell** 🐚 [Zsh](https://zsh.org) with Powerlevel10k prompt
- **Lockscreen** 🔒 [Hyprlock](https://github.com/hyprwm/hyprlock) - Secure lock screen
- **Wallpaper** 🖼️ Quickshell Background + pywal/M3 via `horneroctl wallpaper set`
- **File Manager** 🃏 [Thunar](https://docs.xfce.org/xfce/thunar/start) with customized side pane
- and many more!

![Dotfiles Screen Overview](https://github.com/ulises-jeremias/dotfiles/blob/main/static/screen.png?raw=true)

![Dotfiles Anime Light Theme Overview](https://github.com/ulises-jeremias/dotfiles/blob/main/static/anime.jpeg?raw=true)

![Dotfiles Anime Dark Overview](https://github.com/ulises-jeremias/dotfiles/blob/main/static/anime-girl-screen.png?raw=true)

![Dotfiles Dark Overview](https://github.com/ulises-jeremias/dotfiles/blob/main/static/screen-2.jpg?raw=true)

![Nord Two Lines](https://github.com/ulises-jeremias/dotfiles/blob/main/static/screenshot-nord-two-lines.png?raw=true)

![Launchpad](https://github.com/ulises-jeremias/dotfiles/blob/main/static/screenshot-launchpad.png?raw=true)

## 🚀 Installation & Performance

### Chaotic-AUR Repository

HorneroConfig automatically configures the [Chaotic-AUR](https://aur.chaotic.cx/) repository during installation. This provides:

- **⚡ Precompiled Binaries**: Skip building AUR packages from source
- **🎯 Faster Setup**: Reduce installation time by 50-70%
- **🔄 Regular Updates**: Automatically maintained packages
- **📦 Popular Packages**: Hyprland + Quickshell ecosystem, pamac-aur, auto-cpufreq, and more

The repository is configured automatically by the chezmoi script at:

```text
home/.chezmoiscripts/linux/run_onchange_before_install-000-chaotic-aur.sh.tmpl
```

For more information, visit the [Chaotic-AUR documentation](https://aur.chaotic.cx/docs).

[licensebadge]: https://img.shields.io/badge/License-MIT-blue.svg
[licenseurl]: https://github.com/ulises-jeremias/dotfiles/blob/main/LICENSE
