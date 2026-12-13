#!/bin/bash
# Make GDM the default display manager again (run with: sudo bash use-gdm.sh), then reboot.
# Revert to LightDM: bash use-lightdm-manual.sh (same folder).
set -e
test -x /usr/sbin/gdm3
test -f /lib/systemd/system/gdm3.service
echo /usr/sbin/gdm3 > /etc/X11/default-display-manager
ln -sf /lib/systemd/system/gdm3.service /etc/systemd/system/display-manager.service
echo "gdm3 shared/default-x-display-manager select gdm3" | debconf-set-selections
systemctl daemon-reload
echo "default-display-manager: $(cat /etc/X11/default-display-manager)"
echo "display-manager.service -> $(readlink /etc/systemd/system/display-manager.service)"
