#!/usr/bin/python3
"""Set a random desktop wallpaper from ~/Pictures/Wallpapers.

Run by wallpaper-rotate.timer. Change OnCalendar= there to pick how often.
"""
import os
import random
import subprocess
from pathlib import Path

DIRS = [Path.home() / "Pictures" / "Wallpapers"]
EXT = {".jpg", ".jpeg", ".png", ".webp"}
SCHEMA = "org.gnome.desktop.background"

pics = [p for d in DIRS if d.is_dir() for p in d.rglob("*") if p.suffix.lower() in EXT and p.is_file()]
current = subprocess.run(["gsettings", "get", SCHEMA, "picture-uri"], capture_output=True, text=True).stdout.strip().strip("'")
choices = [p.as_uri() for p in pics if p.as_uri() != current]
if choices:
    uri = random.choice(choices)
    for key in ("picture-uri", "picture-uri-dark"):
        subprocess.run(["gsettings", "set", SCHEMA, key, uri], check=True)
    print("wallpaper:", uri)
