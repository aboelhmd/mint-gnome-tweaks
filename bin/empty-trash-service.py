#!/usr/bin/env python3
"""Minimal stand-in for org.gnome.Nautilus.FileOperations2.EmptyTrash.

dash-to-dock's "Empty Trash" menu entry calls that D-Bus method on org.gnome.Nautilus, but this system
uses Nemo (Nautilus is not installed), so the call failed with ServiceUnknown. This service is started on
demand by D-Bus (see ~/.local/share/dbus-1/services/org.gnome.Nautilus.service), asks for confirmation
with zenity, runs `gio trash --empty`, and exits after a short idle time.
Remove the .service file to go back to the old behaviour.
"""
import subprocess
import gi
gi.require_version('Gio', '2.0')
from gi.repository import Gio, GLib

XML = """
<node>
  <interface name="org.gnome.Nautilus.FileOperations2">
    <method name="EmptyTrash">
      <arg type="b" name="ask_confirmation" direction="in"/>
      <arg type="a{sv}" name="platform_data" direction="in"/>
    </method>
  </interface>
</node>
"""

loop = GLib.MainLoop()
idle_id = None


def arm_idle():
    global idle_id
    if idle_id:
        GLib.source_remove(idle_id)
    idle_id = GLib.timeout_add_seconds(20, lambda: (loop.quit(), False)[1])


def on_call(conn, sender, path, iface, method, params, invocation):
    if method == 'EmptyTrash':
        ask = params.unpack()[0]
        invocation.return_value(None)  # reply at once; the dock does not wait for the work
        if ask:
            ok = subprocess.run(
                ['zenity', '--question', '--title=Empty Trash',
                 '--text=Permanently delete all items in the Trash?\nThis cannot be undone.',
                 '--ok-label=Empty Trash', '--cancel-label=Cancel', '--icon-name=user-trash-full'],
            ).returncode == 0
            if not ok:
                arm_idle()
                return
        subprocess.run(['gio', 'trash', '--empty'])
    arm_idle()


def on_bus(conn, name):
    node = Gio.DBusNodeInfo.new_for_xml(XML)
    conn.register_object('/org/gnome/Nautilus/FileOperations2', node.interfaces[0],
                         on_call, None, None)


Gio.bus_own_name(Gio.BusType.SESSION, 'org.gnome.Nautilus', Gio.BusNameOwnerFlags.NONE,
                 on_bus, None, lambda *a: loop.quit())
arm_idle()
loop.run()
