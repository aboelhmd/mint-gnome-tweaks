#!/bin/bash
# Run with: sudo bash install.sh
set -e
d=$(dirname "$(readlink -f "$0")")
install -m 755 "$d/kids-logout.sh" /usr/local/bin/kids-logout.sh
install -m 644 "$d/kids-logout.service" /etc/systemd/system/kids-logout.service
install -m 644 "$d/kids-logout.timer" /etc/systemd/system/kids-logout.timer
systemctl daemon-reload
systemctl enable --now kids-logout.timer
systemctl list-timers kids-logout.timer --no-pager
