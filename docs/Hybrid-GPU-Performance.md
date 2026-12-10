# Hybrid GPU & Power Notes

Hybrid GPU routing, PRIME offload defaults, sched-ext/SCX profiles, and power
policies are owned by **[HorneroOS](https://www.horneroos.com)**
(`hornero-config` and `horneroctl`), not by this personal `chezmoi` overlay.

## Current HorneroOS Controls

- Use `horneroctl doctor` to inspect active GPU drivers, Wayland compositor
  health, and power profiles.
- Use `horneroctl mode set <focus|everyday|signal|gaming|studio>` (or Hornero
  Control Center) to switch performance and power behavior cleanly.
- On dual-GPU laptops such as `pelicano` (HorneroOS Studio), keep background
  daemons opt-in (`docker = false`, `codingAgents = false` by default — see
  [pelicano.md](pelicano.md)).

## Historical Reference

Earlier manual NVIDIA/Intel Arch Linux hybrid-GPU tuning notes from the
pre-HorneroOS workstation are archived in
[wiki/Hybrid-GPU-Performance.md](wiki/Hybrid-GPU-Performance.md) and
[wiki/Hardware-nvidia-troubleshooting.md](wiki/Hardware-nvidia-troubleshooting.md).
