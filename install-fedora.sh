#!/usr/bin/env bash
set -euo pipefail

if [[ $(id -u) -eq 0 ]]; then
    echo 'Run this as your normal user; it will use sudo for dnf.' >&2
    exit 2
fi
if [[ ! -r /etc/fedora-release ]]; then
    echo 'This helper installs Fedora RPM packages and only supports Fedora.' >&2
    exit 2
fi
if ! command -v dnf >/dev/null 2>&1; then
    echo 'dnf was not found.' >&2
    exit 2
fi

initial_theme=underwater
while (($#)); do
    case "$1" in
        --theme)
            (($# >= 2)) || { echo 'Usage: install-fedora.sh [--theme NAME]' >&2; exit 2; }
            initial_theme=$2
            shift 2
            ;;
        -h|--help)
            echo 'Usage: install-fedora.sh [--theme NAME]'
            echo 'Installs Fedora desktop dependencies, then installs these dotfiles for the current user.'
            exit 0
            ;;
        *) echo "Unknown argument: $1" >&2; exit 2 ;;
    esac
done

case "$initial_theme" in
    everforest|forest-night|lawson-night|black-arch|cyberpunk|jojo|gruvbox|last-call|underwater|gachiakuta|one-piece|black-clover) ;;
    *) echo "Unknown theme: $initial_theme" >&2; echo 'Choose: everforest, forest-night, lawson-night, black-arch, cyberpunk, jojo, gruvbox, last-call, underwater, gachiakuta, one-piece, black-clover' >&2; exit 2 ;;
esac

sudo dnf install -y \
    hyprland hyprlock waybar kitty wofi \
    java-25-openjdk-devel maven curl \
    gtk-layer-shell gtk4-layer-shell \
    python3 python3-gobject python3-cairo python3-pillow \
    swaybg grim slurp wl-clipboard \
    NetworkManager bluez pipewire-utils playerctl brightnessctl pulseaudio-utils libnotify \
    xdg-desktop-portal xdg-desktop-portal-hyprland xdg-desktop-portal-gtk \
    fastfetch nautilus gnome-calendar gnome-control-center \
    jetbrains-mono-fonts google-noto-sans-fonts fontawesome-fonts-all

repo_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
"$repo_dir/bin/install-jdtls.sh"
python3 "$repo_dir/install.py" --theme "$initial_theme"
cat <<'MESSAGE'
Dotfiles installed with preferred resolution and automatic monitor scaling. Adjust keyboard settings
in ~/.config/hypr/hyprland.lua if needed, then choose Hyprland at the login screen.
MESSAGE
