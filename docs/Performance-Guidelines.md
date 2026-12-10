# Performance Guidelines

Keep this personal workstation overlay fast at login and bounded during tool
setup.

- **Zero-output shell startup:** Keep `~/.zshrc` and `~/.zsh/config.d/*.zsh`
  free of console I/O so Powerlevel10k instant prompt activates cleanly (guarded
  by `tests/test_zsh_startup_clean.py`).
- **Prefer packaged HorneroOS services** over duplicate background daemons;
  HorneroOS packages (`hornero-shell`, `hornero-config`, `horneroctl-bin`) own
  compositor, shell, power, and theme runtime behavior.
- **No heavy work inside `chezmoi` templates:** Never generate wallpaper
  palettes or trigger network requests during template rendering.
- **Keep optional services opt-in per host:** Event/production machines like
  `pelicano` default `docker = false` and `codingAgents = false` so nothing
  unneeded runs in the background.
- **Bound heavy creative or build jobs explicitly:** Use `systemd-run --user
  --scope -p MemoryMax=... -p MemorySwapMax=0` for heavy local renders,
  transcription, or compiler jobs (especially on 15 GiB RAM laptops like
  `colibri`).

When investigating a desktop shell or compositor performance regression, use
`horneroctl doctor` and [HorneroOS/qa](https://github.com/HorneroOS/qa)
evidence rather than patching system state from dotfiles.
