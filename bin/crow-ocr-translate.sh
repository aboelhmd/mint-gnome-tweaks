#!/bin/bash
# Alt+R: pick a screen area (GNOME's own selector), OCR it with tesseract, put the text in the primary
# selection and let Crow Translate translate it. Crow's built-in area picker shows a grey screen on Wayland.
command -v tesseract >/dev/null || { notify-send -a "Crow OCR" "tesseract is not installed" "sudo apt install tesseract-ocr"; exit 1; }
f=$(mktemp --suffix=.png)
trap 'rm -f "$f"' EXIT
gnome-screenshot -a -f "$f" || exit 0
[ -s "$f" ] || exit 0
text=$(TESSDATA_PREFIX="$HOME/Documents/tessdata-4.1.0" tesseract "$f" - -l ara+eng 2>/dev/null)
if [ -z "$(printf '%s' "$text" | tr -d '[:space:]')" ]; then
  notify-send -a "Crow OCR" "No text found in the selected area"
  exit 0
fi
printf '%s' "$text" | xclip -selection primary -i
"$HOME/.local/bin/crow-translate-selection.sh"
