#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$HOME/.local/share/applications"
DESKTOP_FILE="${APP_DIR}/red-roblox-handler.desktop"

mkdir -p "$APP_DIR"

cat <<EOF > "$DESKTOP_FILE"
[Desktop Entry]
Version=1.0
Type=Application
Terminal=false
Name=Red Roblox Handler
Exec="${SCRIPT_DIR}/start.sh" --uri %u
Icon=${SCRIPT_DIR}/assets/icon.png
MimeType=x-scheme-handler/roblox-player;x-scheme-handler/roblox;
EOF

chmod +x "${SCRIPT_DIR}/start.sh"
update-desktop-database "$APP_DIR" || true
xdg-mime default red-roblox-handler.desktop x-scheme-handler/roblox-player || true
xdg-mime default red-roblox-handler.desktop x-scheme-handler/roblox || true

echo "Desktop entry created and URI schemes registered: ${SCRIPT_DIR}/start.sh"
