#!/usr/bin/env bash
set -euo pipefail

config_home="${XDG_CONFIG_HOME:-$HOME/.config}"
tools_dir="$(dirname -- "${BASH_SOURCE[0]}")"
state_dir="${XDG_STATE_HOME:-$HOME/.local/state}/theme-switcher"
mkdir -p "$state_dir"
exec 9>"$state_dir/apply-theme-apps.lock"
flock 9

# Read the active theme after acquiring the lock so rapid theme changes coalesce
# to the latest selection instead of applying stale palettes out of order.
theme=$(cat "$config_home/hypr/theme-current" 2>/dev/null || true)
[[ -n "$theme" ]] || exit 0
exec python3 "$tools_dir/apply-theme-apps.py" "$theme" >>"$state_dir/apply-theme-apps.log" 2>&1
