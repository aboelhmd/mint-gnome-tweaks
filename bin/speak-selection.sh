#!/bin/bash
# Alt+E: read the selected text aloud with Google's TTS, fetched directly from this machine.
# (Crow Translate 3 goes through public Mozhi servers, and Google rate-limits those with HTTP 429.)
# Press again while it is speaking to stop.
if pgrep -x gst-play-1.0 >/dev/null; then pkill -x gst-play-1.0; exit 0; fi
text=$(xclip -o -selection primary 2>/dev/null)
[ -n "$(printf '%s' "$text" | tr -d '[:space:]')" ] || exit 0
if printf '%s' "$text" | grep -qP '[\x{0600}-\x{06FF}]'; then tl=ar; else tl=en; fi
dir=$(mktemp -d); trap 'rm -rf "$dir"' EXIT
# one request per chunk of at most ~180 characters, split at spaces
n=0
while IFS= read -r chunk || [ -n "$chunk" ]; do
  [ -n "$chunk" ] || continue
  n=$((n+1))
  curl -s -m 20 -G "https://translate.google.com/translate_tts" -A "Mozilla/5.0" \
    --data-urlencode "q=$chunk" -d ie=UTF-8 -d tl=$tl -d client=tw-ob -o "$dir/$(printf '%03d' $n).mp3"
done < <(printf '%s' "$text" | tr '\n' ' ' | fold -s -w 180)
ls "$dir"/*.mp3 >/dev/null 2>&1 || { notify-send -a "Speak" "Could not fetch speech from Google"; exit 1; }
gst-play-1.0 -q "$dir"/*.mp3
