#!/usr/bin/env python3
"""Check registered Hyprland themes, required files, wallpapers, and links."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config"))
THEME_ROOT = CONFIG / "hypr" / "themes"
WALLPAPER_ROOT = HOME / ".local" / "share" / "wallpapers"
REGISTRY = THEME_ROOT / "themes.tsv"
EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".avif"}
REQUIRED = {
    "app-palette.json", "hyprland.lua", "hyprlock.conf", "waybar.css", "kitty.conf",
    "gtk.css", "gtk4.css", "wofi.css", "wofi-wallpaper.css", "nvim.lua",
}
PALETTE_KEYS = {"bg", "surface", "surface2", "fg", "muted", "accent", "accent2", "green", "yellow", "red", "purple"}


def load_registry() -> dict[str, list[str]]:
    entries = {}
    for line_number, line in enumerate(REGISTRY.read_text().splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.split("\t")
        if len(fields) != 5:
            raise ValueError(f"{REGISTRY}:{line_number}: expected 5 tab-separated fields")
        theme_id = fields[0]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", theme_id):
            raise ValueError(f"{REGISTRY}:{line_number}: invalid theme id {theme_id!r}")
        if theme_id in entries:
            raise ValueError(f"{REGISTRY}:{line_number}: duplicate theme id {theme_id!r}")
        entries[theme_id] = fields
    return entries


def check_theme(theme_id: str) -> list[str]:
    errors = []
    directory = THEME_ROOT / theme_id
    if not directory.is_dir():
        return [f"{theme_id}: theme directory is missing"]
    missing = sorted(name for name in REQUIRED if not (directory / name).is_file())
    if missing:
        errors.append(f"{theme_id}: missing theme files: {', '.join(missing)}")
    try:
        palette = json.loads((directory / "app-palette.json").read_text())
        absent = sorted(PALETTE_KEYS - palette.keys())
        if absent:
            errors.append(f"{theme_id}: palette keys missing: {', '.join(absent)}")
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"{theme_id}: app-palette.json is invalid: {error}")
    for path in directory.rglob("*"):
        if path.is_symlink() and not path.exists():
            errors.append(f"{theme_id}: broken link: {path.relative_to(directory)} -> {path.readlink()}")
    backgrounds = directory / "backgrounds"
    default_wallpaper = any((directory / f"wallpaper{suffix}").is_file() for suffix in (".png", ".jpg", ".jpeg", ".webp", ".avif"))
    shared = WALLPAPER_ROOT / theme_id
    has_shared = shared.is_dir() and any(p.is_file() and p.suffix.lower() in EXTENSIONS for p in shared.iterdir())
    has_background = backgrounds.is_dir() and any(p.is_file() and p.suffix.lower() in EXTENSIONS for p in backgrounds.iterdir())
    if not (default_wallpaper or has_shared or has_background):
        errors.append(f"{theme_id}: no readable wallpapers found")
    return errors


def main() -> int:
    try:
        registry = load_registry()
    except (OSError, ValueError) as error:
        print(f"Theme registry error: {error}", file=sys.stderr)
        return 1
    selected = sys.argv[1:]
    if not selected:
        on_disk = {folder.name for folder in THEME_ROOT.iterdir() if folder.is_dir() and (folder / "app-palette.json").is_file()}
        unregistered = sorted(on_disk - registry.keys())
        if unregistered:
            print(f"Unregistered theme directories: {', '.join(unregistered)}", file=sys.stderr)
            return 1
    unknown = [name for name in selected if name not in registry]
    if unknown:
        print(f"Unknown theme id(s): {', '.join(unknown)}", file=sys.stderr)
        return 2
    theme_ids = selected or list(registry)
    errors = [error for theme_id in theme_ids for error in check_theme(theme_id)]
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print(f"Theme check passed for {len(theme_ids)} theme(s). Firefox files are intentionally not required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
