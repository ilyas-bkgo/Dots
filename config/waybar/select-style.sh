#!/usr/bin/env bash
set -euo pipefail

bar_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if (( $# == 0 )); then
    selection=$(printf '%s\n' 'Floating Islands' 'Minimal' 'Tinted Glass' 'Accent Rail' |
        env -u GTK_THEME wofi --dmenu --prompt 'Waybar style' --width 340 --lines 4) || exit 0
else
    selection=$1
fi

case "$selection" in
    --cycle)
        case "$(readlink -- "$bar_dir/style-active" || true)" in
            styles/islands) style=minimal ;;
            styles/minimal) style=glass ;;
            styles/glass) style=rail ;;
            *) style=islands ;;
        esac
        ;;
    'Floating Islands'|islands) style=islands ;;
    'Tinted Glass'|glass) style=glass ;;
    Minimal|minimal) style=minimal ;;
    'Accent Rail'|rail) style=rail ;;
    *) printf 'Choose --cycle, islands, minimal, glass, or rail.\n' >&2; exit 2 ;;
esac

pending=$(mktemp -d -- "$bar_dir/.style.XXXXXX")
trap 'rm -f -- "$pending/link"; rmdir -- "$pending"' EXIT
ln -s -- "styles/$style" "$pending/link"
mv -Tf -- "$pending/link" "$bar_dir/style-active"
pkill -USR2 -u "$UID" -r D,I,R,S,T,t -x waybar || true
