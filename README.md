# Dots

A personal Hyprland setup with 12 selectable themes, four Waybar layouts, animated wallpaper changes, and visual theme and wallpaper pickers.

![Black Clover desktop with Waybar](screenshots/themes/black-clover.jpg)

## Themes

Use **Super+Ctrl+T** to browse and apply a theme. The selected theme updates Hyprland, Waybar, Kitty, GTK, Wofi, the lock screen, and supported app colors.

<table>
<tr>
<td><img src="screenshots/themes/black-arch.jpg" alt="Black Arch theme" width="320"><br><b>Black Arch</b></td>
<td><img src="screenshots/themes/black-clover.jpg" alt="Black Clover theme" width="320"><br><b>Black Clover</b></td>
<td><img src="screenshots/themes/cyberpunk.jpg" alt="Cyberpunk theme" width="320"><br><b>Cyberpunk</b></td>
</tr>
<tr>
<td><img src="screenshots/themes/everforest.jpg" alt="Everforest theme" width="320"><br><b>Everforest</b></td>
<td><img src="screenshots/themes/forest-night.jpg" alt="Forest Night theme" width="320"><br><b>Forest Night</b></td>
<td><img src="screenshots/themes/gachiakuta.jpg" alt="Gachiakuta theme" width="320"><br><b>Gachiakuta</b></td>
</tr>
<tr>
<td><img src="screenshots/themes/gruvbox.jpg" alt="Gruvbox theme" width="320"><br><b>Gruvbox</b></td>
<td><img src="screenshots/themes/jojo.jpg" alt="JoJo theme" width="320"><br><b>JoJo</b></td>
<td><img src="screenshots/themes/last-call.jpg" alt="Last Call theme" width="320"><br><b>Last Call</b></td>
</tr>
<tr>
<td><img src="screenshots/themes/lawson-night.jpg" alt="Lawson Night theme" width="320"><br><b>Lawson Night</b></td>
<td><img src="screenshots/themes/one-piece.jpg" alt="One Piece theme" width="320"><br><b>One Piece</b></td>
<td><img src="screenshots/themes/underwater.jpg" alt="Underwater theme" width="320"><br><b>Underwater</b></td>
</tr>
</table>

## Waybar styles

Cycle layouts with **Super+Ctrl+B**. The style selection is kept when you change themes.

<table>
<tr>
<td><img src="screenshots/waybar/glass.jpg" alt="Tinted Glass Waybar" width="480"><br><b>Tinted Glass</b></td>
<td><img src="screenshots/waybar/islands.jpg" alt="Floating Islands Waybar" width="480"><br><b>Floating Islands</b></td>
</tr>
<tr>
<td><img src="screenshots/waybar/minimal.jpg" alt="Minimal Waybar" width="480"><br><b>Minimal</b></td>
<td><img src="screenshots/waybar/rail.jpg" alt="Accent Rail Waybar" width="480"><br><b>Accent Rail</b></td>
</tr>
</table>

## Pickers and Neovim

**Super+Ctrl+T** opens the theme picker. **Super+W** opens wallpapers for the current theme; **Super+Shift+W** browses the full wallpaper library, including images added under `~/.local/share/wallpapers`.

<table>
<tr>
<td><img src="screenshots/theme-picker.jpg" alt="Theme coverflow picker" width="480"><br><b>Theme picker</b></td>
<td><img src="screenshots/wallpaper-picker.jpg" alt="Wallpaper coverflow picker" width="480"><br><b>Wallpaper library</b></td>
</tr>
</table>

Neovim with a Python file open in the IDMS project.

![Neovim showing a Python file, project browser, and teal theme](screenshots/neovim-idms.jpg)

## Install

On Fedora, clone the repository and run the installer. It installs the desktop packages and dotfiles, and backs up files it replaces.

```sh
git clone https://github.com/ilyas-bkgo/Dots.git
cd Dots
./install-fedora.sh --theme one-piece
```

Choose any theme by name: `black-arch`, `black-clover`, `cyberpunk`, `everforest`, `forest-night`, `gachiakuta`, `gruvbox`, `jojo`, `last-call`, `lawson-night`, `one-piece`, or `underwater`.

If the required packages are already installed, use `python3 install.py --theme one-piece`. To preview where files would go, add `--dry-run`. Existing files are saved under `~/.local/state/dots-backups/`.

## Useful shortcuts

| Shortcut | Action |
| --- | --- |
| Super+W | Current theme wallpapers |
| Super+Shift+W | Full wallpaper library |
| Super+Ctrl+T | Theme picker |
| Super+Ctrl+B | Cycle Waybar style |
| Super+L | Lock screen |
| Super+Return | Open Kitty |
| Super+Space | Application launcher |
| Super+K | Show keybinding guide |
| Print / Shift+Print | Full-screen / selected-area screenshot |

## Notes

- This setup uses Hyprland's Lua configuration API. It was prepared for Fedora, with US and French AZERTY keyboard layouts; adjust `config/hypr/hyprland.lua` for your system.
- The Waybar includes network, audio, Bluetooth, display, power, OBS, and taskbar controls.
- Neovim and Fastfetch are optional. Neovim installs its plugins the first time it starts. Java support uses Eclipse JDTLS and JDK 25 or newer. The Fedora installer installs the JDK and Maven, then downloads a checksum-verified JDTLS milestone. On an existing Fedora setup, run `sudo dnf install java-25-openjdk-devel maven curl`, then `bash bin/install-jdtls.sh`. Maven and Gradle project wrappers are detected automatically.
- Wallpaper credits and source links are included with collections where available. Third-party artwork remains the property of its creators.

Configuration templates are in `config/`, helper scripts are in `bin/`, and bundled wallpapers are in `wallpapers/`.
