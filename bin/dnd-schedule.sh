#!/bin/bash
# Scheduled Do Not Disturb: ON from 23:00 to 08:50, OFF otherwise.
# GNOME's DND is the key org.gnome.desktop.notifications show-banners (false = DND on).
# It only acts when the wanted state CHANGES, so a manual toggle in between is respected until the next boundary.
START=$((23*60))        # 23:00
END=$((8*60+50))        # 08:50
now=$((10#$(date +%H)*60 + 10#$(date +%M)))
if [ "$now" -ge "$START" ] || [ "$now" -lt "$END" ]; then want=dnd; else want=normal; fi
state="${XDG_RUNTIME_DIR:-/tmp}/dnd-schedule.state"
[ "$(cat "$state" 2>/dev/null)" = "$want" ] && exit 0
if [ "$want" = dnd ]; then gsettings set org.gnome.desktop.notifications show-banners false
else gsettings set org.gnome.desktop.notifications show-banners true; fi
echo "$want" > "$state"
