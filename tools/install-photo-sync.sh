#!/bin/bash
# Sets up the favorite-pet-photo sync on this Mac. Run from the repo:
#   bash tools/install-photo-sync.sh            set up, then show a preview (publishes nothing)
#   bash tools/install-photo-sync.sh --start    turn on the 30-minute background sync
#   bash tools/install-photo-sync.sh --stop     turn it off
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="$HOME/Library/Application Support/zhixin-photo-sync"
LABEL="com.itszhixinwang.photo-sync"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG="$HOME/Library/Logs/zhixin-photo-sync.log"
PY="$HOME_DIR/venv/bin/python3"

case "${1:-}" in
  --stop|--uninstall)
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    rm -f "$PLIST"; echo "Photo sync turned off."; exit 0 ;;
  --start)
    [[ -x "$PY" ]] || { echo "Run the setup first: bash tools/install-photo-sync.sh"; exit 1; }
    mkdir -p "$HOME/Library/LaunchAgents"
    cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>$REPO/tools/sync_pet_favorites.py</string></array>
  <key>StartInterval</key><integer>1800</integer>
  <key>StandardOutPath</key><string>$LOG</string>
  <key>StandardErrorPath</key><string>$LOG</string>
</dict></plist>
PL
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST"
    echo "Photo sync is on: it checks your Favorites every 30 minutes. Log: $LOG"; exit 0 ;;
esac

# osxphotos needs Python 3.10 or newer; macOS's built-in python3 is 3.9.
BASE=""
for c in python3.13 python3.12 python3.11 python3.10 /opt/homebrew/bin/python3 /usr/local/bin/python3 "$HOME/.local/bin/python3.12" python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then BASE="$c"; break; fi
done
if [[ -z "$BASE" ]]; then
  echo "Needs Python 3.10 or newer (this Mac's python3 is $(python3 -V 2>&1))."
  echo "Easiest, no admin password:  curl -LsSf https://astral.sh/uv/install.sh | sh && ~/.local/bin/uv python install 3.12 --default"
  exit 1
fi
mkdir -p "$HOME_DIR"
rm -rf "$HOME_DIR/venv"
"$BASE" -m venv "$HOME_DIR/venv"
"$HOME_DIR/venv/bin/pip" install -q --upgrade pip osxphotos pillow pillow-heif

git -C "$REPO" push --dry-run -q origin HEAD:main 2>/dev/null \
  || echo "Note: this Mac can't push to GitHub yet. Sign in first (for example: gh auth login), or the sync can't update the site."

echo "Set up. macOS must let it read Photos: System Settings > Privacy & Security > Full Disk Access > +, then add:"
echo "  $("$PY" -c 'import os,sys; print(os.path.realpath(sys.executable))')"
echo
echo "Preview (publishes nothing):"
"$PY" "$REPO/tools/sync_pet_favorites.py" --dry-run || true
echo
echo "When the preview looks right, turn it on with:  bash tools/install-photo-sync.sh --start"
