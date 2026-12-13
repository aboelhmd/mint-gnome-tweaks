# mint-gnome-tweaks

Small fixes and tools for running **GNOME 46 (Wayland)** on **Linux Mint 22.3**, after moving from Cinnamon.

These were written for one machine. Read a script before you run it, especially anything run with `sudo`.

`@HOME@` in a file means your home directory. Replace it when you copy the file, for example:

```bash
sed "s#@HOME@#$HOME#g" autostart/gnome-tray-extras.desktop > ~/.config/autostart/gnome-tray-extras.desktop
```

## What is here

| Path | What it does |
| --- | --- |
| `bin/gnome-tray-extras.py` | Tray icons: pending updates (green / red), Cloudflare WARP switch, wallpaper control |
| `bin/wallpaper-rotate.py` + `systemd/user/wallpaper-rotate.*` | Random wallpaper from `~/Pictures/Wallpapers` |
| `bin/dnd-schedule.sh` + `systemd/user/dnd-schedule.*` | Do Not Disturb from 23:00 to 08:50 |
| `bin/empty-trash-service.py` + `dbus/` | Makes the dock's "Empty Trash" work when Nemo is used instead of Nautilus |
| `bin/speak-selection.sh` | Read the selected text aloud. **Sends the text to Google's TTS service** |
| `bin/crow-translate-selection.sh`, `bin/crow-ocr-translate.sh` | Crow Translate helpers: selection, and OCR of a screen area (Arabic + English) |
| `gnome-shell/extensions/show-desktop-toggle@local` | D-Bus call that minimizes / restores all windows |
| `gnome-shell/extensions/arabic-super-remap@local` | Lets Super+key shortcuts work in text fields with an Arabic layout |
| `gnome-shell/extensions/lockscreen-clear@local` | Less blur and dimming on the lock screen |
| `gnome-shell/patches/appindicator-left-click.patch` | Left click on a tray icon opens the app |
| `config/keybindings.dconf` | Custom shortcuts |
| `desktop-overrides/` | Run Nemo and File Roller through X11 |
| `kids-logout/` | Logs out chosen accounts when the admin session is unlocked |
| `pin-unlock/` | Unlock the GNOME lock screen with a short PIN |
| `warp/` | Installs Cloudflare WARP from Cloudflare's repository |
| `display-manager/` | Switch between GDM and LightDM |
| `tools/keytest.py` | Shows which key presses reach the desktop: `python3 tools/keytest.py keys.log` |

## Setup notes

### Scripts and user services

```bash
mkdir -p ~/.local/bin ~/.config/systemd/user
cp bin/* ~/.local/bin/
cp systemd/user/* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now wallpaper-rotate.timer dnd-schedule.timer
```

The tray script needs `gir1.2-ayatanaappindicator3-0.1` and the AppIndicator GNOME extension.

### GNOME extensions

Copy a folder to `~/.local/share/gnome-shell/extensions/`, log out and in, then `gnome-extensions enable <uuid>`.

`arabic-super-remap` replaces the shell's input method with an empty one, so input methods that need IBus stop working while it is enabled.

### Left-click patch

Applies to a user copy of Ubuntu's [AppIndicator extension](https://github.com/ubuntu/gnome-shell-extension-appindicator) (GPL-2.0-or-later). Give the copy its own uuid in `metadata.json`, apply the patch inside it with `patch -p1`, and disable the system extension.

### Shortcuts

`dconf load` replaces the list of custom shortcuts, so check your own first.

```bash
sed "s#@HOME@#$HOME#g" config/keybindings.dconf | dconf load /org/gnome/settings-daemon/plugins/media-keys/
```

### kids-logout

Edit `KIDS` and `ADMIN` at the top of `kids-logout.sh`, then run `sudo bash kids-logout/install.sh`. It **ends those sessions without saving**, so unsaved work there is lost. `DRY_RUN=1` only prints what it would do.

### PIN unlock

This changes `/etc/pam.d/gdm-password` and keeps a backup. It reads the PIN hash from `/etc/cinnamon-pin` in `pam_pwdfile` format (`user:hash`, hash made with `mkpasswd`), and needs `libpam-pwdfile`. A PIN is weaker than a password. Keep a root terminal open while you test it.

## License

MIT, see [LICENSE](LICENSE). The exception is `gnome-shell/patches/appindicator-left-click.patch`: it modifies the AppIndicator extension and is GPL-2.0-or-later, like the extension itself.
