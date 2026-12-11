#!/usr/bin/env bash
set -euo pipefail

URL_FILE="for_download.txt"
OUTPUT_DIR="high_home_vids"

if [[ ! -f "$URL_FILE" ]]; then
  echo "Error: '$URL_FILE' not found."
  exit 1
fi

mkdir -p "$OUTPUT_DIR"

yt-dlp \
  --cookies-from-browser firefox \
  --batch-file "$URL_FILE" \
  --ignore-errors \
  --merge-output-format mp4 \
  --output "$OUTPUT_DIR/%(extractor)s_%(id)s_%(title).50s.%(ext)s"
