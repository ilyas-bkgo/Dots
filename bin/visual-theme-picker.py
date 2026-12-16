#!/usr/bin/python3
"""Visual, keyboard-driven theme and wallpaper carousel for Hyprland."""
from __future__ import annotations

import os
import math
import time
import hashlib
import json
import cairo
import subprocess
import sys
from pathlib import Path

# Layer shell must load before GTK/Wayland initializes.
from ctypes import CDLL
layer_lib = Path.home() / ".local/lib/desktop-layer-shell"
if str(layer_lib) not in os.environ.get("LD_LIBRARY_PATH", "").split(":"):
    os.environ["LD_LIBRARY_PATH"] = str(layer_lib) + ":" + os.environ.get("LD_LIBRARY_PATH", "")
    os.environ["GI_TYPELIB_PATH"] = str(layer_lib / "girepository-1.0") + ":" + os.environ.get("GI_TYPELIB_PATH", "")
    os.execv(sys.executable, [sys.executable, *sys.argv])
CDLL(str(layer_lib / "libgtk4-layer-shell.so.0"))
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Gtk4LayerShell", "1.0")
from gi.repository import Gdk, Gio, Gtk, GLib, Gtk4LayerShell as LayerShell
from PIL import Image, ImageOps

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
CACHE = Path(os.environ.get("XDG_CACHE_HOME", HOME / ".cache")) / "visual-theme-picker"
THEME_ROOT = CONFIG / "hypr" / "themes"
WALLPAPER_ROOT = HOME / ".local" / "share" / "wallpapers"


def load_theme_registry() -> dict[str, dict[str, str]]:
    registry = {}
    for line in (THEME_ROOT / "themes.tsv").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        theme, label, ide_display, ide_plugin, spotify = line.split("\t")
        registry[theme] = {"label": label, "ide_display": ide_display, "ide_plugin": ide_plugin, "spotify": spotify}
    return registry


THEME_REGISTRY = load_theme_registry()
THEMES = tuple(THEME_REGISTRY)
PALETTES = {}
for theme in THEMES:
    palette = json.loads((THEME_ROOT / theme / "app-palette.json").read_text())
    PALETTES[theme] = (palette["bg"], palette["accent"], palette["fg"])
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".avif"}

CSS = b"""
window.desktop-coverflow, window.desktop-coverflow > * {
    background: transparent;
    box-shadow: none;
}
"""


def thumb_for(path: Path) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    target = CACHE / f"{int(hashlib.sha256(str(path.resolve()).encode()).hexdigest()[:16], 16):x}.jpg"
    try:
        if target.exists() and target.stat().st_mtime >= path.stat().st_mtime:
            return target
        with Image.open(path) as source:
            source = ImageOps.exif_transpose(source).convert("RGB")
            width, height = source.size
            ratio = 16 / 9
            if width / height > ratio:
                crop_width = int(height * ratio)
                left = (width - crop_width) // 2
                source = source.crop((left, 0, left + crop_width, height))
            else:
                crop_height = int(width / ratio)
                top = (height - crop_height) // 2
                source = source.crop((0, top, width, top + crop_height))
            source.thumbnail((960, 540), Image.Resampling.LANCZOS)
            source.save(target, "JPEG", quality=84, optimize=True)
        return target
    except Exception:
        return path


def image_files(*folders: Path) -> list[Path]:
    """List supported images from shallow folders, de-duplicating symlink aliases."""
    images: dict[Path, Path] = {}
    for folder in folders:
        try:
            entries = folder.iterdir()
            for path in entries:
                if path.suffix.lower() not in EXTENSIONS:
                    continue
                try:
                    resolved = path.resolve(strict=True)
                    if resolved.is_file():
                        images.setdefault(resolved, path)
                except (OSError, RuntimeError):
                    # Ignore broken links and files removed while the picker starts.
                    continue
        except OSError:
            continue
    return sorted(images.values(), key=lambda path: (path.name.casefold(), str(path).casefold()))


def theme_preview(theme: str) -> Path | None:
    folder = THEME_ROOT / theme
    candidates = sorted(p for p in folder.glob("preview*") if p.suffix.lower() in EXTENSIONS)
    candidates += [folder / "wallpaper.jpg", folder / "wallpaper.png", folder / "wallpaper.webp"]
    candidates += image_files(folder / "backgrounds", WALLPAPER_ROOT / theme)
    return next((p for p in candidates if p.is_file()), None)


def current_theme() -> str:
    try:
        value = (CONFIG / "hypr" / "theme-current").read_text().strip()
        return value if value in THEMES else THEMES[0]
    except OSError:
        return THEMES[0]


class Carousel(Gtk.Application):
    def __init__(self, mode: str):
        super().__init__(application_id="local.hypr.visual-theme-picker", flags=Gio.ApplicationFlags.NON_UNIQUE)
        self.mode = mode
        self.theme = current_theme()
        self.items: list[tuple[str, Path, str]] = []
        if mode == "themes":
            for theme in THEMES:
                preview = theme_preview(theme)
                if preview:
                    self.items.append((theme, preview, THEME_REGISTRY[theme]["label"]))
            try:
                self.index = next(i for i, item in enumerate(self.items) if item[0] == self.theme)
            except StopIteration:
                self.index = 0
        else:
            if mode == "wallpapers":
                groups = [(self.theme, THEME_ROOT / self.theme / "backgrounds"), (self.theme, WALLPAPER_ROOT / self.theme)]
            else:
                groups = []
                try:
                    wallpaper_dirs = sorted((p for p in WALLPAPER_ROOT.iterdir() if p.is_dir()), key=lambda p: p.name.casefold())
                except OSError:
                    wallpaper_dirs = []
                for folder in wallpaper_dirs:
                    groups.extend(((folder.name, THEME_ROOT / folder.name / "backgrounds"), (folder.name, folder)))
                known = {name for name, _folder in groups}
                try:
                    theme_dirs = sorted((p for p in THEME_ROOT.iterdir() if p.is_dir()), key=lambda p: p.name.casefold())
                except OSError:
                    theme_dirs = []
                for folder in theme_dirs:
                    backgrounds = folder / "backgrounds"
                    if folder.name not in known and backgrounds.is_dir():
                        groups.append((folder.name, backgrounds))

            active = None
            for link in (CONFIG / "hypr" / "wallpaper-active", CONFIG / "hypr" / "current-wallpaper"):
                try:
                    candidate = Path(link.read_text().strip()) if link.name == "current-wallpaper" else link.resolve()
                    if candidate.is_file():
                        active = candidate.resolve()
                        break
                except (OSError, RuntimeError):
                    pass

            folders = tuple(folder for _name, folder in groups)
            paths = image_files(*folders)
            def owner(path: Path) -> str:
                parent = path.parent.resolve()
                return next((name for name, folder in groups if folder.resolve() == parent), self.theme)
            paths.sort(key=lambda path: (owner(path).casefold(), path.name.casefold(), str(path).casefold()))
            for path in paths:
                theme_name = owner(path)
                label = path.stem if mode == "wallpapers" else f"{THEME_REGISTRY.get(theme_name, {}).get('label', theme_name.replace('-', ' ').title())} — {path.stem}"
                self.items.append((theme_name, path, label))
            self.index = next((i for i, item in enumerate(self.items) if active and item[1].resolve() == active), 0)

    def do_activate(self):
        if not self.items:
            self.quit(); return
        self.position = float(self.index)
        self.start_position = self.position
        self.target = self.position
        self.started = 0
        self.surfaces = {}
        self.window = Gtk.ApplicationWindow(application=self)
        self.window.set_title("Desktop Coverflow")
        self.window.set_decorated(False)
        LayerShell.init_for_window(self.window)
        LayerShell.set_namespace(self.window, "desktop-coverflow")
        LayerShell.set_layer(self.window, LayerShell.Layer.OVERLAY)
        LayerShell.set_keyboard_mode(self.window, LayerShell.KeyboardMode.EXCLUSIVE)
        LayerShell.set_exclusive_zone(self.window, 0)
        for edge in (LayerShell.Edge.TOP, LayerShell.Edge.BOTTOM, LayerShell.Edge.LEFT, LayerShell.Edge.RIGHT):
            LayerShell.set_anchor(self.window, edge, True)
        self.window.add_css_class("desktop-coverflow")
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.opened = time.monotonic()
        self.closing = None
        self.pending_command = None
        self.reveal = 0.0
        self.window.set_opacity(0.0)
        self.canvas = Gtk.DrawingArea()
        self.canvas.set_draw_func(self.draw)
        self.window.set_child(self.canvas)
        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self.on_key)
        self.window.add_controller(keys)
        click = Gtk.GestureClick()
        click.connect("released", self.clicked)
        self.canvas.add_controller(click)
        scroll = Gtk.EventControllerScroll.new(Gtk.EventControllerScrollFlags.VERTICAL | Gtk.EventControllerScrollFlags.HORIZONTAL)
        scroll.connect("scroll", self.scrolled)
        self.canvas.add_controller(scroll)
        self.canvas.add_tick_callback(self.tick)
        self.window.present()

    def surface(self, path):
        key = str(path)
        if key not in self.surfaces:
            target = thumb_for(path).with_suffix(".png")
            if not target.exists() or target.stat().st_mtime < path.stat().st_mtime:
                with Image.open(thumb_for(path)) as img:
                    img.convert("RGB").save(target)
            self.surfaces[key] = cairo.ImageSurface.create_from_png(str(target))
        return self.surfaces[key]

    def paint_image(self, cr, path, x, y, w, h, alpha=1):
        surface = self.surface(path)
        sw, sh = surface.get_width(), surface.get_height()
        scale = max(w/sw, h/sh)
        cr.save(); cr.rectangle(x,y,w,h); cr.clip()
        cr.translate(x+(w-sw*scale)/2, y+(h-sh*scale)/2)
        cr.scale(scale,scale); cr.set_source_surface(surface,0,0); cr.paint_with_alpha(alpha); cr.restore()

    def draw(self, area, cr, width, height):
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0); cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        cr.set_source_rgba(.02, .02, .04, .22); cr.paint()
        scale = .96 + .04 * self.reveal
        cr.translate(width/2, height/2)
        cr.scale(scale, scale)
        cr.translate(-width/2, -height/2)
        cw, ch = width*.50, height*.52
        cy = height*.47
        # Paint distant cards first, with compressed sides and overlapping edges.
        visible = min(9, len(self.items))
        for offset in sorted(range(-(visible//2), visible-visible//2), key=lambda n: -abs(n+self.target-self.position)):
            relative = offset+self.target-self.position
            index = (int(self.target)+offset) % len(self.items)
            if abs(relative)>4: continue
            distance=abs(relative)
            scale=max(.65,1-distance*.12)
            w=cw*(1 if distance<.05 else max(.28,1-distance*.48))*scale
            h=ch*scale
            x=width/2 + relative*width*.19-w/2; y=cy-h/2
            # Dim opaque previews so desktop windows cannot bleed through them.
            cr.set_source_rgb(.06, .06, .08)
            cr.rectangle(x, y, w, h); cr.fill()
            self.paint_image(cr, self.items[index][1], x, y, w, h)
            cr.set_source_rgba(0, 0, 0, min(.65, distance*.16))
            cr.rectangle(x, y, w, h); cr.fill()
            if distance<.5:
                color=PALETTES.get(self.items[index][0], PALETTES.get(self.theme, ("", "#d79921")))[1]
                rgb=tuple(int(color[i:i+2],16)/255 for i in (1,3,5))
                cr.set_source_rgb(*rgb); cr.set_line_width(3); cr.rectangle(x,y,w,h); cr.stroke()
        cr.select_font_face("Noto Sans",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(30); cr.set_source_rgb(.93,.91,.86)
        label=self.items[self.index][2].replace('-', ' ').title()
        ext=cr.text_extents(label); cr.move_to((width-ext.width)/2,cy+ch/2+55); cr.show_text(label)

    def tick(self, widget, clock):
        now = time.monotonic()
        progress = min(1, max(0, (now-self.started)/.32))
        self.position = self.start_position+(self.target-self.start_position)*(1-(1-progress)**3)
        if self.closing is not None:
            phase = min(1, (now-self.closing)/.18)
            self.reveal = (1-phase)**2
            if phase >= 1:
                if self.pending_command:
                    subprocess.Popen(self.pending_command, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.quit()
                return False
        else:
            phase = min(1, (now-self.opened)/.25)
            self.reveal = 1-(1-phase)**3
        self.window.set_opacity(self.reveal)
        if phase < 1 or progress < 1:
            self.canvas.queue_draw()
        return True

    def dismiss(self, command=None):
        if self.closing is None:
            self.pending_command = command
            self.closing = time.monotonic()
            self.canvas.queue_draw()

    def move(self, delta):
        if len(self.items)<2: return
        self.start_position=self.position
        self.target+=delta
        self.index=int(self.target)%len(self.items)
        self.started=time.monotonic(); self.canvas.queue_draw()

    def clicked(self, gesture, count, x, y):
        width, height = self.canvas.get_width(), self.canvas.get_height()
        if not width or not height:
            return

        # draw() scales around the canvas center while the picker animates. Undo
        # that transform so hit testing follows the cards the user sees.
        scale = .96 + .04 * self.reveal
        x = (x - width / 2) / scale + width / 2
        y = (y - height / 2) / scale + height / 2
        cw, ch = width * .50, height * .52
        cy = height * .47
        visible = min(9, len(self.items))
        offsets = range(-(visible // 2), visible - visible // 2)
        picked = None
        # Match draw() order: nearer cards are painted last and receive clicks
        # where cards overlap.
        for offset in sorted(offsets, key=lambda n: -abs(n + self.target - self.position)):
            relative = offset + self.target - self.position
            if abs(relative) > 4:
                continue
            distance = abs(relative)
            card_scale = max(.65, 1 - distance * .12)
            card_width = cw * (1 if distance < .05 else max(.28, 1 - distance * .48)) * card_scale
            card_height = ch * card_scale
            left = width / 2 + relative * width * .19 - card_width / 2
            top = cy - card_height / 2
            if left <= x <= left + card_width and top <= y <= top + card_height:
                picked = offset

        if picked is None:
            return
        if picked == 0:
            self.apply()
        else:
            self.move(picked)

    def scrolled(self, controller, dx, dy):
        self.move(1 if (dy or dx)>0 else -1); return True

    def on_key(self, _controller, keyval, _keycode, _state):
        if keyval in (Gdk.KEY_Left, Gdk.KEY_a): self.move(-1); return True
        if keyval in (Gdk.KEY_Right, Gdk.KEY_d): self.move(1); return True
        if keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter, Gdk.KEY_space): self.apply(); return True
        if keyval == Gdk.KEY_Escape: self.dismiss(); return True
        return False

    def apply(self):
        name, path, _label = self.items[self.index]
        if self.mode == "themes":
            command = [str(Path(__file__).with_name("switch-theme.sh")), name]
        else:
            command = [str(HOME / ".local/bin/everforest-wallpaper"), "--apply", str(path)]
        self.dismiss(command)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in {"themes", "wallpapers", "library"}:
        raise SystemExit("Usage: visual-theme-picker.py themes|wallpapers|library")
    app = Carousel(sys.argv[1])
    raise SystemExit(app.run(None))


if __name__ == "__main__":
    main()
