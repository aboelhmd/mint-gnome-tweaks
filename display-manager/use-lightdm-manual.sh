#!/bin/bash
# Set LightDM as the default display manager by hand (run with: sudo bash use-lightdm-manual.sh)
# dpkg-reconfigure -f noninteractive re-reads the current default, so it keeps gdm3.
# Revert: echo /usr/sbin/gdm3 > /etc/X11/default-display-manager
#         ln -sf /lib/systemd/system/gdm3.service /etc/systemd/system/display-manager.service
set -e
test -x /usr/sbin/lightdm
test -f /lib/systemd/system/lightdm.service
echo /usr/sbin/lightdm > /etc/X11/default-display-manager
ln -sf /lib/systemd/system/lightdm.service /etc/systemd/system/display-manager.service
echo "lightdm shared/default-x-display-manager select lightdm" | debconf-set-selections
systemctl daemon-reload
echo "default-display-manager: $(cat /etc/X11/default-display-manager)"
echo "display-manager.service -> $(readlink /etc/systemd/system/display-manager.service)"
