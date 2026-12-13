import St from 'gi://St';
import {Extension, InjectionManager} from 'resource:///org/gnome/shell/extensions/extension.js';
import {UnlockDialog} from 'resource:///org/gnome/shell/ui/unlockDialog.js';

// GNOME's own values are radius 90 and brightness 0.65.
const BLUR_RADIUS = 0;        // 0 = sharp picture; try 20 for a light blur
const BLUR_BRIGHTNESS = 0.85; // 1.0 = no dimming at all

export default class ClearLockScreen extends Extension {
    enable() {
        this._injections = new InjectionManager();
        this._injections.overrideMethod(UnlockDialog.prototype, '_updateBackgroundEffects', () => function () {
            const scale = St.ThemeContext.get_for_stage(global.stage).scale_factor;
            for (const widget of this._backgroundGroup) {
                widget.get_effect('blur')?.set({brightness: BLUR_BRIGHTNESS, radius: BLUR_RADIUS * scale});
            }
        });
    }

    // Stays enabled in the unlock-dialog session mode on purpose: it only changes how the lock screen looks.
    disable() {
        this._injections.clear();
        this._injections = null;
    }
}
