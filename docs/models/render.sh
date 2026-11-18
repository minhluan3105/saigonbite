#!/bin/sh
# Render every SVG in ../diagrams to PNG (2x) with headless Chrome.
D="$(cd "$(dirname "$0")/../diagrams" && pwd)"
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
while read name w h; do
  "$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
    --window-size=$w,$h --screenshot="$D/$name.png" "file://$D/$name.svg" >/dev/null 2>&1 &
done < "$D/sizes.txt"
wait
