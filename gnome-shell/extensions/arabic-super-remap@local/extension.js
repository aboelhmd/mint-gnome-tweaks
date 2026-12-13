import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

// Thin loader: the real logic lives in handler.js and is re-imported (cache-busted) on every Reload call, so
// it can be changed without logging out:
//   gdbus call --session --dest org.local.ArabicSuperRemap --object-path /org/local/ArabicSuperRemap --method org.local.ArabicSuperRemap.Reload
const IFACE = `<node>
  <interface name="org.local.ArabicSuperRemap">
    <method name="Reload"/>
  </interface>
</node>`;

export default class ArabicSuperRemap extends Extension {
    enable() {
        this._handler = null;
        this._dbus = Gio.DBusExportedObject.wrapJSObject(IFACE, this);
        this._dbus.export(Gio.DBus.session, '/org/local/ArabicSuperRemap');
        this._owner = Gio.bus_own_name_on_connection(
            Gio.DBus.session, 'org.local.ArabicSuperRemap', Gio.BusNameOwnerFlags.NONE, null, null);
        this._load();
    }

    async _load() {
        this._unload();
        try {
            const uri = GLib.filename_to_uri(`${this.path}/handler.js`, null);
            const mod = await import(`${uri}?t=${Date.now()}`);
            this._handler = new mod.Handler();
            this._handler.enable();
            log('arabic-super-remap: handler loaded');
        } catch (e) {
            logError(e, 'arabic-super-remap: load failed');
        }
    }

    Reload() {
        this._load();
    }

    _unload() {
        this._handler?.disable();
        this._handler = null;
    }

    disable() {
        this._unload();
        if (this._owner)
            Gio.bus_unown_name(this._owner);
        this._dbus?.unexport();
        this._dbus = null;
        this._owner = 0;
    }
}
