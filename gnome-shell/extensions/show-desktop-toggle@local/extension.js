import Gio from 'gi://Gio';
import Meta from 'gi://Meta';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const IFACE = `<node>
  <interface name="org.local.ShowDesktop">
    <method name="Toggle"/>
  </interface>
</node>`;

export default class ShowDesktopToggle extends Extension {
    enable() {
        this._hidden = [];
        this._dbus = Gio.DBusExportedObject.wrapJSObject(IFACE, this);
        this._dbus.export(Gio.DBus.session, '/org/local/ShowDesktop');
        this._ownerId = Gio.bus_own_name_on_connection(
            Gio.DBus.session, 'org.local.ShowDesktop', Gio.BusNameOwnerFlags.NONE, null, null);
    }

    Toggle() {
        if (this._hidden.length) {
            for (const w of this._hidden) {
                try { w.unminimize(); } catch (e) { /* window was closed meanwhile */ }
            }
            this._hidden = [];
            return;
        }
        const ws = global.workspace_manager.get_active_workspace();
        this._hidden = ws.list_windows().filter(w =>
            !w.minimized && !w.is_skip_taskbar() && w.get_window_type() === Meta.WindowType.NORMAL);
        for (const w of this._hidden)
            w.minimize();
    }

    disable() {
        if (this._ownerId)
            Gio.bus_unown_name(this._ownerId);
        this._dbus?.unexport();
        this._dbus = null;
        this._ownerId = 0;
        this._hidden = [];
    }
}
