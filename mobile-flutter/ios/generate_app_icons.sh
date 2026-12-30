#!/bin/sh
# Regenerates every iOS AppIcon size from the Kadr brand icon used by the PWA
# (web-backend/assets/icon-512.png). Requires macOS `sips` (built in).
# Run from anywhere:  sh mobile-flutter/ios/generate_app_icons.sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SRC="$SCRIPT_DIR/../../web-backend/assets/icon-512.png"
OUT="$SCRIPT_DIR/Runner/Assets.xcassets/AppIcon.appiconset"

if [ ! -f "$SRC" ]; then
  echo "Source icon not found: $SRC" >&2
  exit 1
fi

# filename:pixels — sizes required by AppIcon.appiconset/Contents.json
for spec in \
  "Icon-App-20x20@1x.png:20" \
  "Icon-App-20x20@2x.png:40" \
  "Icon-App-20x20@3x.png:60" \
  "Icon-App-29x29@1x.png:29" \
  "Icon-App-29x29@2x.png:58" \
  "Icon-App-29x29@3x.png:87" \
  "Icon-App-40x40@1x.png:40" \
  "Icon-App-40x40@2x.png:80" \
  "Icon-App-40x40@3x.png:120" \
  "Icon-App-60x60@2x.png:120" \
  "Icon-App-60x60@3x.png:180" \
  "Icon-App-76x76@1x.png:76" \
  "Icon-App-76x76@2x.png:152" \
  "Icon-App-83.5x83.5@2x.png:167" \
  "Icon-App-1024x1024@1x.png:1024"
do
  name=${spec%%:*}
  px=${spec##*:}
  sips -z "$px" "$px" "$SRC" --out "$OUT/$name" >/dev/null
done

echo "iOS app icons regenerated in $OUT"
