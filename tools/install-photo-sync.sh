#!/bin/bash
# Sets up the favorite-pet-photo sync on this Mac. Run once from the repo:  bash tools/install-photo-sync.sh
# Re-running is safe. To turn it off:  bash tools/install-photo-sync.sh --uninstall
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="$HOME/Library/Application Support/zhixin-photo-sync"
LABEL="com.itszhixinwang.photo-sync"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG="$HOME/Library/Logs/zhixin-photo-sync.log"

if [[ "${1:-}" == "--uninstall" ]]; then
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"; echo "Photo sync turned off."; exit 0
fi

mkdir -p "$HOME_DIR" "$HOME/Library/LaunchAgents"
python3 -m venv "$HOME_DIR/venv"
"$HOME_DIR/venv/bin/pip" install -q --upgrade pip osxphotos pillow pillow-heif
PY="$HOME_DIR/venv/bin/python3"

cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>$REPO/tools/sync_pet_favorites.py</string></array>
  <key>StartInterval</key><integer>1800</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
</dict></plist>
PL
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"

echo "Installed. It checks your Favorites every 30 minutes; log: $LOG"
echo "Preview what it would publish:  \"$PY\" \"$REPO/tools/sync_pet_favorites.py\" --dry-run"
echo "macOS must allow it to read Photos: System Settings > Privacy & Security > Full Disk Access > + , then add:"
echo "  $(readlink -f "$PY" 2>/dev/null || python3 -c 'import os,sys;print(os.path.realpath(sys.argv[1]))' "$PY")"
