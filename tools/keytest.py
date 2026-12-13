#!/usr/bin/env python3
"""Tiny key tester: shows and logs every key press that reaches the desktop."""
import sys
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk

LOG = sys.argv[1]
open(LOG, "w").close()

win = Gtk.Window(title="Key test - press numpad 1..9, then close")
win.set_default_size(560, 360)
win.set_keep_above(True)
view = Gtk.TextView(editable=False, cursor_visible=False)
view.modify_font(__import__("gi.repository.Pango", fromlist=["Pango"]).FontDescription("Monospace 14"))
buf = view.get_buffer()
buf.set_text("Press numpad 1 2 3 4 5 6 7 8 9 (one by one).\n"
             "Then press the top-row 3 too. Close the window when done.\n\n")
scroll = Gtk.ScrolledWindow()
scroll.add(view)
win.add(scroll)


def on_key(_w, ev):
    name = Gdk.keyval_name(ev.keyval)
    numlock = bool(ev.state & Gdk.ModifierType.MOD2_MASK)
    line = f"{name:<14} keycode={ev.hardware_keycode:<4} numlock={'on' if numlock else 'off'}\n"
    buf.insert(buf.get_end_iter(), line)
    view.scroll_to_iter(buf.get_end_iter(), 0, False, 0, 0)
    with open(LOG, "a") as f:
        f.write(line)
    return True


win.connect("key-press-event", on_key)
win.connect("destroy", Gtk.main_quit)
win.show_all()
win.present()
Gtk.main()
