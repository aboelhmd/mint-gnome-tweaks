#!/usr/bin/env python3
"""Top-bar indicators for the GNOME session: pending updates, Cloudflare WARP switch, wallpaper control."""
import os
import shutil
import subprocess

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("AyatanaAppIndicator3", "0.1")
from gi.repository import Gtk, GLib  # noqa: E402
from gi.repository import AyatanaAppIndicator3 as AI  # noqa: E402

HOME = os.path.expanduser("~")
ICON_DIR = f"{HOME}/.cache/gnome-tray-extras/icons"
UPDATE_POLL_SECONDS = 600
WARP_PROXY_PORT = 40000

def run(cmd, timeout=120):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout
    except Exception:
        return 1, ""


def notify(title, body, icon, app="Update Manager"):
    subprocess.Popen(["notify-send", "-a", app, "-i", icon, title, body])


def open_update_manager(*_):
    subprocess.Popen(["mintupdate"])


def menu_item(label, callback=None, sensitive=True):
    item = Gtk.MenuItem(label=label)
    item.set_sensitive(sensitive)
    if callback:
        item.connect("activate", callback)
    item.show()
    return item


class UpdateIndicator:
    def __init__(self):
        self.last_count = None
        self.write_icons()
        self.ind = AI.Indicator.new_with_path(
            "mint-updates-gnome", "mint-update-ok", AI.IndicatorCategory.SYSTEM_SERVICES, ICON_DIR
        )
        self.ind.set_attention_icon_full("mint-update-available", "Updates available")
        self.ind.set_status(AI.IndicatorStatus.ACTIVE)
        self.ind.set_title("Update Manager")
        self.menu = Gtk.Menu()
        self.info = menu_item("Checking for updates...", sensitive=False)
        self.menu.append(self.info)
        open_item = menu_item("Open Update Manager", open_update_manager)
        self.menu.append(open_item)
        self.menu.append(menu_item("Check now", lambda *_: self.refresh()))
        self.menu.show_all()
        self.ind.set_menu(self.menu)
        # Ayatana indicators have no "Activate"; the shell extension maps a left click to this secondary action
        self.ind.set_secondary_activate_target(open_item)
        GLib.timeout_add_seconds(120, self._first)
        GLib.timeout_add_seconds(UPDATE_POLL_SECONDS, self.refresh)

    @staticmethod
    def write_icons():
        """Green tick = up to date, red arrow = updates available, grey ! = check failed."""
        os.makedirs(ICON_DIR, exist_ok=True)
        head = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
        white = 'fill="none" stroke="#ffffff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"'
        icons = {
            "mint-update-ok": ("#22c55e", f'<path d="M9 16.5 L14 21.5 L23.5 11" {white}/>'),
            "mint-update-available": ("#ef4444", f'<path d="M16 8 V22 M10 16.5 L16 22.5 L22 16.5" {white}/>'),
            "mint-update-error": ("#6b7280", '<rect x="14.2" y="8" width="3.6" height="11" rx="1.8" fill="#ffffff"/>'
                                             '<circle cx="16" cy="23.5" r="2.1" fill="#ffffff"/>'),
        }
        for name, (colour, shape) in icons.items():
            with open(os.path.join(ICON_DIR, name + ".svg"), "w") as f:
                f.write(f'{head}<circle cx="16" cy="16" r="14.5" fill="{colour}"/>{shape}</svg>')

    def _first(self):
        self.refresh()
        return False

    def blacklist_args(self):
        # Update Manager's own blacklist lives in dconf; mintupdate-cli only reads /etc/mintupdate.blacklist
        rc, out = run(["dconf", "read", "/com/linuxmint/updates/blacklisted-packages"], timeout=10)
        try:
            items = eval(out.strip(), {"__builtins__": {}}) if out.strip() else []  # list literal from dconf
        except Exception:
            items = []
        return ["-i", ",".join(items)] if items else []

    def refresh(self):
        rc, out = run(["mintupdate-cli"] + self.blacklist_args() + ["list"])
        if rc != 0:
            self.ind.set_icon_full("mint-update-error", "Update check failed")
            self.ind.set_status(AI.IndicatorStatus.ACTIVE)
            self.info.set_label("Could not check for updates")
            return True
        rows = [line.split() for line in out.splitlines() if line.strip()]
        # Flatpak apps (e.g. Obsidian) are not covered by mintupdate-cli, so ask flatpak too
        fp_rc, fp_out = run(["flatpak", "remote-ls", "--updates", "--columns=application"], timeout=90)
        fp_apps = [line.strip() for line in fp_out.splitlines() if line.strip()] if fp_rc == 0 else []
        count = len(rows) + len(fp_apps)
        if count:
            self.ind.set_status(AI.IndicatorStatus.ATTENTION)
            self.ind.set_label(str(count), "99")
            self.info.set_label(f"{count} update(s) available ({len(rows)} system, {len(fp_apps)} Flatpak)")
            # no popup on purpose: the red tray icon and its count are the only update signal
        else:
            self.ind.set_icon_full("mint-update-ok", "Up to date")
            self.ind.set_status(AI.IndicatorStatus.ACTIVE)
            self.ind.set_label("", "")
            self.info.set_label("System is up to date")
        self.last_count = count
        return True


class WarpIndicator:
    """One-click Cloudflare WARP switch. Hidden until warp-cli is installed.

    Orange = connected, grey = off, amber = connecting.
    """

    def __init__(self):
        os.makedirs(ICON_DIR, exist_ok=True)
        for name, colour in (("warp-on", "#f6821f"), ("warp-off", "#6b7280"), ("warp-wait", "#eab308")):
            with open(os.path.join(ICON_DIR, name + ".svg"), "w") as f:
                f.write('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
                        f'<rect x="1" y="1" width="30" height="30" rx="9" fill="{colour}"/>'
                        '<path d="M6.5 10 L11 23 L16 13 L21 23 L25.5 10" fill="none" stroke="#ffffff" '
                        'stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
        self.state = "off"
        self.ind = AI.Indicator.new_with_path(
            "warp-toggle", "warp-off", AI.IndicatorCategory.SYSTEM_SERVICES, ICON_DIR
        )
        self.ind.set_title("Cloudflare WARP")
        self.menu = Gtk.Menu()
        self.line = menu_item("WARP: ...", sensitive=False)
        self.menu.append(self.line)
        self.item = menu_item("Connect WARP", self.toggle)
        self.menu.append(self.item)
        self.menu.show_all()
        self.ind.set_menu(self.menu)
        self.ind.set_secondary_activate_target(self.item)
        self.refresh()
        GLib.timeout_add_seconds(10, self.refresh)

    def refresh(self):
        if not shutil.which("warp-cli"):
            self.ind.set_status(AI.IndicatorStatus.PASSIVE)
            return True
        rc, out = run(["warp-cli", "status"], timeout=10)
        if "Disconnected" in out or rc != 0:
            self.state, label = "off", "WARP: off"
        elif "Connecting" in out:
            self.state, label = "wait", "WARP: connecting..."
        elif "Connected" in out:
            self.state, label = "on", "WARP: connected"
        else:
            self.state, label = "off", "WARP: not ready"
        self.ind.set_icon_full("warp-" + self.state, label)
        self.line.set_label(label)
        self.item.set_label("Connect WARP" if self.state == "off" else "Disconnect WARP")
        self.ind.set_status(AI.IndicatorStatus.ACTIVE)
        self.sync_proxy()
        return True

    def sync_proxy(self):
        """WARP runs in proxy mode (SOCKS5 on 127.0.0.1:40000); only this user's desktop proxy points at it.

        Connected -> this user's apps use WARP. Off -> back to a direct connection. Other users keep their own
        settings, so they are not routed through WARP.
        """
        def get(schema, key):
            return run(["gsettings", "get", schema, key], timeout=5)[1].strip()

        def put(schema, key, value):
            run(["gsettings", "set", schema, key, value], timeout=5)

        base = "org.gnome.system.proxy"
        mode = get(base, "mode")
        ours = (mode == "'manual'" and get(base + ".socks", "host") == "'127.0.0.1'"
                and get(base + ".socks", "port") == str(WARP_PROXY_PORT))
        if self.state == "on" and not ours and mode == "'none'":
            put(base + ".socks", "host", "127.0.0.1")
            put(base + ".socks", "port", str(WARP_PROXY_PORT))
            put(base, "mode", "manual")
        elif self.state == "off" and ours:
            put(base, "mode", "none")

    def toggle(self, *_):
        action = "connect" if self.state == "off" else "disconnect"
        rc, out = run(["warp-cli", action], timeout=20)
        if rc != 0:
            notify("WARP " + action + " failed", out.strip()[:200] or "Run 'warp-cli status' in a terminal",
                   "dialog-error", app="Cloudflare WARP")
        # the connection takes a moment: look again shortly (one-shot timers)
        for delay in (1, 4):
            GLib.timeout_add_seconds(delay, lambda: self.refresh() and False)


class WallpaperIndicator:
    """Controls wallpaper-rotate.timer (on/off, how often) and how the picture is fitted to the screens."""

    TIMER = "wallpaper-rotate.timer"
    TIMER_FILE = f"{HOME}/.config/systemd/user/wallpaper-rotate.timer"
    INTERVALS = (("Every 15 minutes", "*:0/15"), ("Every 30 minutes", "*:0/30"), ("Every hour", "hourly"),
                 ("Every 3 hours", "*-*-* 0/3:00:00"), ("Every day", "daily"))
    FITS = (("Zoom (fill and crop)", "zoom"), ("Fit (whole picture)", "scaled"), ("Span both screens", "spanned"),
            ("Stretch", "stretched"), ("Centre", "centered"), ("Tile", "wallpaper"))

    def __init__(self):
        os.makedirs(ICON_DIR, exist_ok=True)
        with open(os.path.join(ICON_DIR, "wallpaper-tray.svg"), "w") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
                    '<rect x="2" y="5" width="28" height="22" rx="4" fill="none" stroke="#ffffff" stroke-width="2.6"/>'
                    '<circle cx="21.5" cy="12" r="2.8" fill="#ffffff"/>'
                    '<path d="M5 24 L12.5 14 L18 21 L21 18 L27 24 Z" fill="#ffffff"/></svg>')
        self.syncing = False
        self.ind = AI.Indicator.new_with_path(
            "wallpaper-tray", "wallpaper-tray", AI.IndicatorCategory.APPLICATION_STATUS, ICON_DIR
        )
        self.ind.set_status(AI.IndicatorStatus.ACTIVE)
        self.ind.set_title("Wallpaper")
        self.menu = Gtk.Menu()
        self.auto = Gtk.CheckMenuItem(label="Change automatically")
        self.auto.connect("toggled", self.on_auto)
        self.menu.append(self.auto)
        self.menu.append(menu_item("Next wallpaper now", self.next_now))
        self.menu.append(Gtk.SeparatorMenuItem())
        self.intervals = self.radio_menu("How often", self.INTERVALS, self.on_interval)
        self.fits = self.radio_menu("Picture position", self.FITS, self.on_fit)
        self.menu.append(Gtk.SeparatorMenuItem())
        self.menu.append(menu_item("Open my wallpapers folder", self.open_folder))
        self.menu.show_all()
        self.ind.set_menu(self.menu)
        self.sync()
        GLib.timeout_add_seconds(15, self.sync)

    def radio_menu(self, title, options, handler):
        parent = Gtk.MenuItem(label=title)
        sub = Gtk.Menu()
        items, first = {}, None
        for label, value in options:
            item = Gtk.RadioMenuItem.new_with_label_from_widget(first, label)
            first = first or item
            item.connect("toggled", handler, value)
            sub.append(item)
            items[value] = item
        parent.set_submenu(sub)
        self.menu.append(parent)
        return items

    def timer_calendar(self):
        try:
            with open(self.TIMER_FILE) as f:
                for line in f:
                    if line.startswith("OnCalendar="):
                        return line.strip().split("=", 1)[1]
        except OSError:
            pass
        return ""

    def sync(self):
        """Show the real current state (it may have been changed from a terminal or Settings)."""
        self.syncing = True
        try:
            self.auto.set_active(run(["systemctl", "--user", "is-active", self.TIMER], timeout=10)[0] == 0)
            calendar = self.timer_calendar()
            if calendar in self.intervals:
                self.intervals[calendar].set_active(True)
            fit = run(["gsettings", "get", "org.gnome.desktop.background", "picture-options"], timeout=5)[1]
            fit = fit.strip().strip("'")
            if fit in self.fits:
                self.fits[fit].set_active(True)
        finally:
            self.syncing = False
        return True

    def on_auto(self, item):
        if self.syncing:
            return
        action = "enable" if item.get_active() else "disable"
        run(["systemctl", "--user", action, "--now", self.TIMER], timeout=30)

    def on_interval(self, item, calendar):
        if self.syncing or not item.get_active():
            return
        with open(self.TIMER_FILE) as f:
            lines = f.read().split("\n")
        lines = [f"OnCalendar={calendar}" if l.startswith("OnCalendar=") else
                 "Description=Change the desktop wallpaper automatically" if l.startswith("Description=") else l
                 for l in lines]
        with open(self.TIMER_FILE, "w") as f:
            f.write("\n".join(lines))
        run(["systemctl", "--user", "daemon-reload"], timeout=30)
        if self.auto.get_active():
            run(["systemctl", "--user", "restart", self.TIMER], timeout=30)

    def on_fit(self, item, value):
        if self.syncing or not item.get_active():
            return
        run(["gsettings", "set", "org.gnome.desktop.background", "picture-options", value], timeout=5)

    def next_now(self, *_):
        subprocess.Popen(["systemctl", "--user", "start", "wallpaper-rotate.service"])

    def open_folder(self, *_):
        folder = f"{HOME}/Pictures/Wallpapers"
        os.makedirs(folder, exist_ok=True)
        subprocess.Popen(["xdg-open", folder])


if __name__ == "__main__":
    UpdateIndicator()
    WarpIndicator()
    WallpaperIndicator()
    Gtk.main()
