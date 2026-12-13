import Clutter from 'gi://Clutter';
import GObject from 'gi://GObject';

// Cinnamon on Wayland has no compositor-side input method and Super+<Arabic letter> works there inside text
// fields; in GNOME the shell's IBus input method gets every key typed in a focused text field first and
// mutter then skips its shortcuts for the key. Plain xkb typing (US + Arabic) needs no input method, so this
// swaps the shell's one for an inert one while the extension is enabled.
const NullInputMethod = GObject.registerClass(class NullInputMethod extends Clutter.InputMethod {});

export class Handler {
    enable() {
        const backend = Clutter.get_default_backend();
        this._original = backend.get_input_method();
        try {
            backend.set_input_method(null);
        } catch (e) {
            backend.set_input_method(new NullInputMethod());
        }
        log(`arabic-super-remap: input method replaced (was ${this._original})`);
    }

    disable() {
        if (this._original)
            Clutter.get_default_backend().set_input_method(this._original);
        this._original = null;
        log('arabic-super-remap: input method restored');
    }
}
