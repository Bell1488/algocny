#!/usr/bin/env bash
set -euo pipefail

cd /opt/algocny
git pull --ff-only origin main
npm ci --omit=dev
npm run build
npm run check
chown -R algocny:algocny /opt/algocny
systemctl restart algocny
systemctl --no-pager --full status algocny
