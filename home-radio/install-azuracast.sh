#!/usr/bin/env bash
# Installs AzuraCast (from this repo's docker.sh) into ~/yappy-radio for home use.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${YAPPY_RADIO_DIR:-$HOME/yappy-radio}"
command -v docker >/dev/null || { echo "Install Docker first: https://docs.docker.com/get-docker/"; exit 1; }
mkdir -p "$DEST"
cp "$REPO/docker.sh" "$DEST/docker.sh"
chmod +x "$DEST/docker.sh"
cd "$DEST"
./docker.sh install
IP="$(hostname -I 2>/dev/null | awk '{print $1}')"
echo
echo "Done. Open http://${IP:-localhost} to create the admin account and the Yappyverse Radio station."
echo "Then: Station > Profile > Edit > turn off 'Enable Public Pages'. Don't forward router ports."
