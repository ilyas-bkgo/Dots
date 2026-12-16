# Dots

My Hyprland desktop: a thin Waybar, animated wallpaper transitions, transparent coverflow pickers, and a themed lockscreen.

Twelve themes: Everforest, Forest Night, Lawson Night, Black Arch, Cyberpunk, JoJo, Gruvbox, Last Call, Underwater, Gachiakuta, One Piece, and Black Clover. Bleach is not included.

## Included

- Hyprland Lua configuration, window animations, keybindings, and theme palettes.
- Four Waybar styles: Floating Islands, Minimal, Tinted Glass, and Accent Rail. Each keeps the network, audio, Bluetooth, display, power, OBS, and taskbar modules.
- Wallpaper and theme pickers rendered over the desktop using GTK 4 layer shell. Arrow keys/A/D or the mouse wheel browse; Enter applies; Escape closes. No footer hints.
- `swww` wallpaper transitions with a `swaybg` fallback, plus persistent wallpaper selection.
- Hyprlock with themed wallpaper, large clock, live seconds, and animated password feedback.
- Kitty, GTK 3/4, Wofi, and application palette templates.
- Theme-aware Fastfetch: Fedora logo, fedora.devlog heading, and colors from the active palette. Run `fastfetch` again after switching themes.
- Current wallpaper collections and per-theme defaults. Lawson Night uses the blue cloud scene; Gruvbox uses `gruvbox1.png`.

## Requirements

This configuration uses **Hyprland's Lua API**, not the older `.conf` format. It was exported from Fedora 44. Monitors use their preferred resolution, automatic placement, and automatic scale, so the same rule works on laptops and desktops. The keyboard defaults to US and French AZERTY layouts; adjust those in `config/hypr/hyprland.lua` if needed. The Fedora helper installs the compositor and desktop packages with DNF.

Install these dependencies through your distribution or their upstream projects:

- Hyprland with Lua configuration support, Hyprlock (tested with 0.9.7), Waybar, Kitty 0.37 or newer for cursor trails, and Wofi.
- Optional Neovim 0.12 or newer and Git. On first launch, Neovim downloads plugins through lazy.nvim.
- Fastfetch 2.68 or newer (`sudo dnf install fastfetch` on Fedora). The wrapper uses the packaged `/usr/bin/fastfetch` or an existing local binary at `~/.local/libexec/fastfetch`. Its generated config is `~/.config/fastfetch/config.jsonc`; use `fastfetch -c another-config.jsonc` for manual overrides.
- Python 3.10+, PyGObject, Pycairo, Pillow; GTK 3/4; `gtk-layer-shell` and **`gtk4-layer-shell`**, including their GObject introspection typelibs.
- [`swww` and `swww-daemon`](https://github.com/LGFae/swww) for animation. `swaybg` is supported as a fallback without transition effects.
- NetworkManager (`nmcli`), BlueZ (`bluetoothctl`), PipeWire/WirePlumber (`wpctl`), `brightnessctl`, `playerctl`, `pactl` (audio panels), `notify-send`.
- `grim`, `slurp`, and `wl-clipboard` for screenshots.
- `xdg-desktop-portal`, the Hyprland portal, GTK portal, and `busctl`.
- Noto Sans, JetBrainsMono Nerd Font, Font Awesome 6 Free/Brands.
- Nautilus, GNOME Calendar, and GNOME Control Center are used by the desktop menu; substitute your preferred applications if needed.

No compiled binaries or user-local shared libraries are committed. `install-fedora.sh` installs `gtk4-layer-shell` system-wide on Fedora. The picker also supports an existing library and typelibs under `~/.local/lib/desktop-layer-shell`.

## Install on Fedora

From a fresh Fedora install, run these commands as your normal user. The helper uses `sudo` for DNF, then installs the dotfiles and selected theme with backups for existing files.

```sh
git clone https://github.com/ilyas-bkgo/Dots.git
cd Dots
./install-fedora.sh --theme underwater
```

The installer includes twelve themes. All twelve themes are ready to select during install or later with **Super+Ctrl+T**. Cycle Waybar styles with **Super+Ctrl+B**. Choose another initial theme by passing its name, for example `./install-fedora.sh --theme everforest`.

To install only the dotfiles on a system that already has the dependencies, use `python3 install.py --theme underwater`; preview paths first with `python3 install.py --dry-run`.

The installer copies files, creates theme links, and renders `@HOME@` placeholders for the destination account. It saves overwritten files under `~/.local/state/dots-backups/<timestamp>-<pid>/`. It does not install packages, start applications, change the current session, or run the application theme updater. On a disposable destination you can test with `python3 install.py --home /tmp/dots-preview`.

The default configuration starts Waybar and restores the selected theme at login. It uses preferred display resolutions and automatic scaling; change the monitor rule only if you want a custom mode or scale. Log out and choose the Hyprland session to use it. Press **Super+K** for the full keybinding guide. Keep only one Waybar startup entry.

The application theme updater writes palettes to supported installed apps (including browser/editor integrations) and may restart Helium to reload its theme. Read `bin/apply-theme-apps.py` before enabling this on a different machine.

## Shortcuts

| Shortcut | Action |
| --- | --- |
| Super+W | Active-theme wallpaper picker |
| Super+Shift+W | All-theme wallpaper library |
| Super+Ctrl+B | Cycle Waybar styles |
| Super+Ctrl+T | Theme picker |
| Super+P / Super+Shift+P | Centered floating / pseudo tiling |
| Super+L | Lock screen |
| Super+Return | Kitty |
| Super+Space | Application launcher |
| Super+K | Keybinding reference |
| Print / Shift+Print | Full-screen / area screenshot |

Theme changes apply to Hyprland, Waybar, lockscreen, Kitty, GTK, Wofi, and supported application palettes. Personal machine-specific recording and launcher shortcuts are omitted so the config works for a new account.

## Repository layout

`config/` contains configuration templates; `bin/` contains executable helpers; `wallpapers/` contains image collections; `theme-wallpapers.json` selects the main image for each theme. Runtime files, backups, caches, browser profiles, and credentials are excluded.

Wallpaper credits and links are kept alongside collections where available. Artwork belongs to its respective creators; source metadata is incomplete for manually downloaded images. No blanket license is granted for third-party artwork.

## Prepare a later update

These files are copies: edits in `~/.config` do not automatically change the repository. Copy intended changes back, replace account-specific paths with `@HOME@`, and check the diff before committing.
