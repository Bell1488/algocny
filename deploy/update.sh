#!/usr/bin/env bash
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Run this script with sudo." >&2
  exit 1
fi

cd /opt/algocny
runuser -u algocny -- git pull --ff-only origin main
runuser -u algocny -- npm ci --omit=dev
runuser -u algocny -- npm run build
runuser -u algocny -- npm run check
systemctl restart algocny
systemctl --no-pager --full status algocny
