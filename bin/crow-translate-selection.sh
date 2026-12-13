#!/bin/bash
# Alt+Z: translate the selection with Crow Translate, then fix its window size (it keeps growing by itself).
gdbus call --session --dest org.kde.CrowTranslate --object-path /org/kde/CrowTranslate/MainWindow \
  --method org.kde.CrowTranslate.MainWindow.translateSelection >/dev/null
for _ in $(seq 1 20); do
  sleep 0.25
  id=$(wmctrl -l | awk '/Crow Translate$/{print $1; exit}')
  if [ -n "$id" ]; then wmctrl -i -r "$id" -e 0,-1,-1,520,420; break; fi
done
