# Testing Strategy

Validate the declarative `chezmoi` source without modifying the developer’s
account or running graphical session. Tests run against isolated temporary
`HOME` and `XDG` directories.

## Automated Local & CI Checks

```bash
# Full pytest suite (111+ tests: ownership contracts, chezmoi init/template
# rendering, AI toolkits sync, Creative Studio, REAPER/PipeWire, zsh startup)
pytest -q tests/

# Source & binding integrity helpers
bash scripts/verify-delivery.sh
bash scripts/audit-horneroctl-binds.sh
bash scripts/check-shell-contract.sh
bash scripts/test-shell-layout-consistency.sh
```

## Static-Config Template Compatibility

Hand-maintained host configs (such as `~/.config/chezmoi/dotfiles.toml`) may
omit newer init keys (`e2e`, `codingAgents`, `nanlabsToolkit`). CI
(`.github/workflows/clone-and-install.yml`) renders every script under
`home/.chezmoiscripts/**/*.tmpl` against a minimal `static-config.toml` so
missing-key regressions fail CI instead of breaking real applies.

## Product Acceptance

Authoritative HorneroOS desktop, Shell, CLI, installer, and graphical
acceptance suites live in [HorneroOS/qa](https://github.com/HorneroOS/qa).
Never run `chezmoi apply` against a live host as part of automated validation.
