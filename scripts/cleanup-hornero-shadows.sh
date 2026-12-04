#!/usr/bin/env bash
# Remove stale HorneroOS shadow files and redundant .bak/.pre-refresh clutter
# from a user's home directory so `chezmoi apply` and packaged `hornero-config`
# land on a clean slate.
#
# Safety invariants:
# - Defaults to --dry-run; requires --apply to mutate files.
# - Never creates extra .bak or dotfiles-cleanup-bak-* mirror directories
#   (git history in ~/.dotfiles is the rollback source).
# - Strictly preserves skypiea-backups, REAPER, qpwgraph, PipeWire,
#   guitar-lesson, *-user.lua overlays, shell.json, assistant*/hermes* state,
#   SSH, Git, and bootloader/firmware paths.
#
# Usage:
#   scripts/cleanup-hornero-shadows.sh [--dry-run] [--apply] [--home DIR]
set -euo pipefail

APPLY=0
TARGET_HOME="${HOME}"
HYPR_FACTORY_ENTRYPOINT="${HORNERO_HYPR_FACTORY_ENTRYPOINT:-/etc/xdg/hypr/hyprland.lua}"
SYSTEM_SYSTEMD_DIR="${HORNERO_SYSTEM_SYSTEMD_DIR:-/etc/systemd/system}"

usage() {
	cat <<'EOF'
Usage: cleanup-hornero-shadows.sh [--dry-run] [--apply] [--home DIR]

Options:
  --dry-run    Print planned cleanups without modifying files (default)
  --apply      Remove stale Hornero shadows and redundant .bak/.pre-refresh files
  --home DIR   Target home directory (default: $HOME)
  -h, --help   Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
	case "$1" in
	--dry-run)
		APPLY=0
		shift
		;;
	--apply)
		APPLY=1
		shift
		;;
	--home)
		TARGET_HOME="${2:?--home requires a directory}"
		shift 2
		;;
	-h | --help)
		usage
		exit 0
		;;
	*)
		echo "error: unknown argument: $1" >&2
		usage >&2
		exit 2
		;;
	esac
done

TARGET_HOME="${TARGET_HOME%/}"
if [[ -z $TARGET_HOME || $TARGET_HOME == "/" || $TARGET_HOME == /etc* || $TARGET_HOME == /usr* || $TARGET_HOME == /boot* ]]; then
	echo "error: refusing unsafe target home: '$TARGET_HOME'" >&2
	exit 1
fi
if [[ ! -d $TARGET_HOME || -L $TARGET_HOME ]]; then
	echo "error: target home must be a real directory: '$TARGET_HOME'" >&2
	exit 1
fi

is_preserved_path() {
	local p="$1"
	local base
	base="$(basename "$p")"
	case "$p" in
	*/.local/share/skypiea-backups | */.local/share/skypiea-backups/*) return 0 ;;
	*/.config/REAPER | */.config/REAPER/*) return 0 ;;
	*/.config/qpwgraph | */.config/qpwgraph/*) return 0 ;;
	*/.config/pipewire | */.config/pipewire/*) return 0 ;;
	*/.config/guitar-lesson | */.config/guitar-lesson/*) return 0 ;;
	*/.local/share/reaper-studio | */.local/share/reaper-studio/*) return 0 ;;
	*qpwgraph-music-studio*) return 0 ;;
	*/.config/hypr/hyprland.lua.d/*-user.lua) return 0 ;;
	*/.config/hornero/shell.json) return 0 ;;
	*/.config/hornero/profile-bundles | */.config/hornero/profile-bundles/*) return 0 ;;
	*/.ssh | */.ssh/*) return 0 ;;
	*/.config/git | */.config/git/*) return 0 ;;
	/boot | /boot/* | /etc/* | /usr/*) return 0 ;;
	esac
	case "$base" in
	*assistant* | *hermes*) return 0 ;;
	esac
	return 1
}

removed_count=0
systemd_changed=0

remove_entry() {
	local path="$1"
	if [[ ! -e $path && ! -L $path ]]; then
		return 0
	fi
	if is_preserved_path "$path"; then
		echo "KEEP (protected): $path"
		return 0
	fi
	if [[ $APPLY -eq 0 ]]; then
		echo "[dry-run] would remove: $path"
		removed_count=$((removed_count + 1))
		return 0
	fi
	if [[ -d $path && ! -L $path ]]; then
		rm -rf -- "$path"
	else
		rm -f -- "$path"
	fi
	echo "removed: $path"
	removed_count=$((removed_count + 1))
}

remove_glob_matches() {
	local dir="$1"
	local pattern="$2"
	local match
	[[ -d $dir && ! -L $dir ]] || return 0
	while IFS= read -r -d '' match; do
		remove_entry "$match"
	done < <(find "$dir" -maxdepth 1 \( -type f -o -type l \) -name "$pattern" -print0 | sort -z)
}

prune_empty_dir() {
	local dir="$1"
	[[ -d $dir && ! -L $dir ]] || return 0
	if is_preserved_path "$dir"; then
		return 0
	fi
	if [[ -z "$(find "$dir" -mindepth 1 -maxdepth 1 -print -quit 2>/dev/null || true)" ]]; then
		if [[ $APPLY -eq 0 ]]; then
			echo "[dry-run] would prune empty dir: $dir"
		else
			rmdir -- "$dir"
			echo "pruned empty dir: $dir"
		fi
	fi
}

# 1. Retired Hornero shims & obsolete bin helpers
for f in \
	"$TARGET_HOME/.local/bin/hornero-settings-shim" \
	"$TARGET_HOME/.local/bin/hornero-switcher-shim" \
	"$TARGET_HOME/.local/bin/remove_horneroctl"; do
	remove_entry "$f"
done

# 2. Stale Hornero .desktop launchers shadowing /usr/share/applications/
for f in \
	hornero-clipboard.desktop \
	hornero-config.desktop \
	hornero-keyboard-help.desktop \
	hornero-night-mode.desktop \
	hornero-power-menu.desktop \
	hornero-screenshot.desktop \
	hornero-security.desktop \
	hornero-settings.desktop \
	hornero-theme.desktop \
	hornero-welcome.desktop; do
	remove_entry "$TARGET_HOME/.local/share/applications/$f"
done

# 3. Stale Hornero-owned configs & assets shadowing /etc/xdg or /etc/skel
for f in \
	"$TARGET_HOME/.config/fastfetch/config.jsonc" \
	"$TARGET_HOME/.config/fastfetch/config-pixel.jsonc" \
	"$TARGET_HOME/.config/fastfetch/hornero-emblem.png" \
	"$TARGET_HOME/.config/fastfetch/art" \
	"$TARGET_HOME/.config/btop/btop.conf" \
	"$TARGET_HOME/.config/cava/config" \
	"$TARGET_HOME/.config/fontconfig/fonts.conf" \
	"$TARGET_HOME/.config/handlr/handlr.toml" \
	"$TARGET_HOME/.config/gtk-3.0/settings.ini" \
	"$TARGET_HOME/.gtkrc-2.0" \
	"$TARGET_HOME/.config/Thunar/accels.scm" \
	"$TARGET_HOME/.config/Thunar/renamerc" \
	"$TARGET_HOME/.config/Thunar/uca.xml" \
	"$TARGET_HOME/.config/lxqt/lxqt.conf" \
	"$TARGET_HOME/.config/lxqt/lxqt-config-input.conf" \
	"$TARGET_HOME/.Xresources" \
	"$TARGET_HOME/.xinitrc" \
	"$TARGET_HOME/.xprofile" \
	"$TARGET_HOME/.local/share/fonts/feather.ttf" \
	"$TARGET_HOME/.local/share/fonts/iosevka-nerd-font.ttf" \
	"$TARGET_HOME/.local/share/hornero/wallpapers/README.md"; do
	remove_entry "$f"
done

# 4. Stale Hyprland files (strictly preserving *-user.lua overlays)
for f in \
	"$TARGET_HOME/.config/hypr/hypridle.conf" \
	"$TARGET_HOME/.config/hypr/hyprlock.conf" \
	"$TARGET_HOME/.config/hypr/monitors.conf" \
	"$TARGET_HOME/.config/hypr/workspaces.conf" \
	"$TARGET_HOME/.config/hypr/hyprland.lua.pre-refresh"; do
	remove_entry "$f"
done
remove_glob_matches "$TARGET_HOME/.config/hypr" "hyprland.lua.bak*"

HYPR_FACTORY_SUPPORTS_SPLIT=0
if [[ -f $HYPR_FACTORY_ENTRYPOINT ]] && grep -q 'load_factory(' "$HYPR_FACTORY_ENTRYPOINT"; then
	HYPR_FACTORY_SUPPORTS_SPLIT=1
fi

HYPR_LUAD="$TARGET_HOME/.config/hypr/hyprland.lua.d"
if [[ $HYPR_FACTORY_SUPPORTS_SPLIT -eq 1 ]]; then
	if [[ -d $HYPR_LUAD && ! -L $HYPR_LUAD ]]; then
		while IFS= read -r -d '' lua_file; do
			case "$(basename "$lua_file")" in
			*-user.lua)
				echo "KEEP (user overlay): $lua_file"
				;;
			*.lua | *.bak | *.bak.* | *.pre-refresh)
				remove_entry "$lua_file"
				;;
			esac
		done < <(find "$HYPR_LUAD" -maxdepth 1 \( -type f -o -type l \) -print0 | sort -z)
	fi

	# Always install the split factory/user entrypoint directly so legacy
	# `local here = ... dofile(here .. ...)` entrypoints never remain pointing
	# at removed ~/.config/hypr/hyprland.lua.d/ factory modules.
	USER_HYPR_LUA="$TARGET_HOME/.config/hypr/hyprland.lua"
	if [[ ! -f $USER_HYPR_LUA ]] || ! cmp -s "$USER_HYPR_LUA" "$HYPR_FACTORY_ENTRYPOINT"; then
		if [[ $APPLY -eq 0 ]]; then
			echo "[dry-run] would refresh $USER_HYPR_LUA from $HYPR_FACTORY_ENTRYPOINT"
		else
			mkdir -p "$(dirname "$USER_HYPR_LUA")"
			install -m 0644 -- "$HYPR_FACTORY_ENTRYPOINT" "$USER_HYPR_LUA"
			remove_entry "$TARGET_HOME/.config/hypr/hyprland.lua.pre-refresh"
			remove_glob_matches "$TARGET_HOME/.config/hypr" "hyprland.lua.bak*"
			echo "refreshed: $USER_HYPR_LUA"
		fi
	fi
else
	echo "SKIP (hyprland.lua.d): $HYPR_FACTORY_ENTRYPOINT lacks load_factory(); upgrade hornero-config >= 0.14.0 first."
fi

# 5. Old .bak / .pre-refresh / .pre-flagship.bak Hornero clutter (never touching shell.json or user data)
remove_entry "$TARGET_HOME/.config/hornero/shell.json.pre-flagship.bak"
remove_glob_matches "$TARGET_HOME/.config/hornero" "shell.json.bak*"
for cfg_dir in \
	"$TARGET_HOME/.config/btop" \
	"$TARGET_HOME/.config/cava" \
	"$TARGET_HOME/.config/fastfetch" \
	"$TARGET_HOME/.config/fontconfig" \
	"$TARGET_HOME/.config/handlr" \
	"$TARGET_HOME/.config/gtk-3.0" \
	"$TARGET_HOME/.config/Thunar" \
	"$TARGET_HOME/.config/lxqt"; do
	remove_glob_matches "$cfg_dir" "*.bak"
	remove_glob_matches "$cfg_dir" "*.bak.*"
	remove_glob_matches "$cfg_dir" "*.pre-refresh"
done

# 6. Scratch/leftover Hornero user systemd units & retired colibri-keep-awake.service
# (never touching qpwgraph-music-studio.service; Hornero Shell owns native keep-awake)
USER_SYSTEMD_DIR="$TARGET_HOME/.config/systemd/user"
if [[ -d $USER_SYSTEMD_DIR && ! -L $USER_SYSTEMD_DIR ]]; then
	if [[ -e "$USER_SYSTEMD_DIR/colibri-keep-awake.service" || -L "$USER_SYSTEMD_DIR/colibri-keep-awake.service" ]]; then
		if [[ $APPLY -eq 1 && $TARGET_HOME == "${HOME}" ]] && command -v systemctl >/dev/null 2>&1; then
			systemctl --user disable --now colibri-keep-awake.service 2>/dev/null || true
		fi
		remove_entry "$USER_SYSTEMD_DIR/colibri-keep-awake.service"
		systemd_changed=1
	fi
	while IFS= read -r -d '' wants_link; do
		remove_entry "$wants_link"
		systemd_changed=1
	done < <(find "$USER_SYSTEMD_DIR" -maxdepth 2 -path "$USER_SYSTEMD_DIR/*.wants/colibri-keep-awake.service" \( -type f -o -type l \) -print0 2>/dev/null | sort -z)

	for pat in \
		"hornero-offline-coordinator*.service" \
		"hornero-p33-build*.service" \
		"hornero-shell-fixed.service"; do
		while IFS= read -r -d '' unit_file; do
			remove_entry "$unit_file"
			systemd_changed=1
		done < <(find "$USER_SYSTEMD_DIR" -maxdepth 1 \( -type f -o -type l \) -name "$pat" -print0 | sort -z)
	done
fi

# Retired system-level colibri-keep-awake.service (if present)
if [[ -d $SYSTEM_SYSTEMD_DIR && ! -L $SYSTEM_SYSTEMD_DIR ]]; then
	sys_keep_awake_items=()
	if [[ -e "$SYSTEM_SYSTEMD_DIR/colibri-keep-awake.service" || -L "$SYSTEM_SYSTEMD_DIR/colibri-keep-awake.service" ]]; then
		sys_keep_awake_items+=("$SYSTEM_SYSTEMD_DIR/colibri-keep-awake.service")
	fi
	while IFS= read -r -d '' sys_wants; do
		sys_keep_awake_items+=("$sys_wants")
	done < <(find "$SYSTEM_SYSTEMD_DIR" -maxdepth 2 -path "$SYSTEM_SYSTEMD_DIR/*.wants/colibri-keep-awake.service" \( -type f -o -type l \) -print0 2>/dev/null | sort -z)

	if [[ ${#sys_keep_awake_items[@]} -gt 0 ]]; then
		if [[ $APPLY -eq 0 ]]; then
			for sys_item in "${sys_keep_awake_items[@]}"; do
				echo "[dry-run] would disable/stop/remove system unit: $sys_item"
				removed_count=$((removed_count + 1))
			done
		elif [[ $SYSTEM_SYSTEMD_DIR != /etc/* ]]; then
			for sys_item in "${sys_keep_awake_items[@]}"; do
				rm -f -- "$sys_item"
				echo "removed system unit: $sys_item"
				removed_count=$((removed_count + 1))
			done
		elif [[ $(id -u) -eq 0 ]]; then
			if command -v systemctl >/dev/null 2>&1; then
				systemctl disable --now colibri-keep-awake.service 2>/dev/null || true
			fi
			for sys_item in "${sys_keep_awake_items[@]}"; do
				rm -f -- "$sys_item"
				echo "removed system unit: $sys_item"
				removed_count=$((removed_count + 1))
			done
			if command -v systemctl >/dev/null 2>&1; then
				systemctl daemon-reload 2>/dev/null || true
			fi
		elif sudo -n true 2>/dev/null; then
			if command -v systemctl >/dev/null 2>&1; then
				sudo systemctl disable --now colibri-keep-awake.service 2>/dev/null || true
			fi
			for sys_item in "${sys_keep_awake_items[@]}"; do
				sudo rm -f -- "$sys_item"
				echo "removed system unit: $sys_item"
				removed_count=$((removed_count + 1))
			done
			if command -v systemctl >/dev/null 2>&1; then
				sudo systemctl daemon-reload 2>/dev/null || true
			fi
		else
			echo "note: system unit colibri-keep-awake.service requires root/sudo to remove: sudo systemctl disable --now colibri-keep-awake.service && sudo rm -f ${sys_keep_awake_items[*]} && sudo systemctl daemon-reload" >&2
		fi
	fi
fi

if [[ $APPLY -eq 1 && $systemd_changed -eq 1 && $TARGET_HOME == "${HOME}" ]]; then
	if command -v systemctl >/dev/null 2>&1; then
		systemctl --user daemon-reload 2>/dev/null || true
	fi
fi

# Prune empty Hornero-owned config directories
for d in \
	"$TARGET_HOME/.config/fastfetch" \
	"$TARGET_HOME/.config/fontconfig" \
	"$TARGET_HOME/.config/handlr" \
	"$TARGET_HOME/.config/lxqt"; do
	prune_empty_dir "$d"
done

if [[ $APPLY -eq 0 ]]; then
	echo "Dry-run complete: $removed_count stale item(s) identified. Re-run with --apply to clean."
else
	echo "Cleanup complete: $removed_count stale item(s) removed (zero .bak clutter created)."
fi
