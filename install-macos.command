#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_BUNDLE="$HOME/Applications/ProximV Launcher.app"

echo "================================================"
echo "  ProximV Launcher v7.5.0 by Panixyu (macOS)"
echo "================================================"

if ! command -v python3 >/dev/null 2>&1; then
    echo "[BŁĄD] Nie znaleziono python3. Zainstaluj: brew install python"
    exit 1
fi

echo "[INFO] Instaluję PySide6..."
python3 -m pip install --upgrade pip >/dev/null 2>&1 || true
python3 -m pip install -r "$APP_DIR/requirements.txt"

echo "[INFO] Tworzę paczkę aplikacji: $APP_BUNDLE"
rm -rf "$APP_BUNDLE"
mkdir -p "$APP_BUNDLE/Contents/MacOS" "$APP_BUNDLE/Contents/Resources"

# Wygeneruj icon.png i (jeśli dostępne sips/iconutil) icon.icns
QT_QPA_PLATFORM=offscreen python3 - "$APP_DIR/icon.svg" "$APP_BUNDLE/Contents/Resources/icon.png" <<'PYEOF' || true
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication

app = QApplication([])
r = QSvgRenderer(sys.argv[1])
pm = QPixmap(512, 512)
pm.fill(Qt.GlobalColor.transparent)
p = QPainter(pm)
r.render(p)
p.end()
pm.save(sys.argv[2], "PNG")
PYEOF

if command -v sips >/dev/null 2>&1 && command -v iconutil >/dev/null 2>&1 && [ -f "$APP_BUNDLE/Contents/Resources/icon.png" ]; then
    ICONSET="$APP_BUNDLE/Contents/Resources/ProximV.iconset"
    mkdir -p "$ICONSET"
    for sz in 16 32 64 128 256 512; do
        sips -z "$sz" "$sz" "$APP_BUNDLE/Contents/Resources/icon.png" --out "$ICONSET/icon_${sz}x${sz}.png" >/dev/null 2>&1 || true
    done
    iconutil -c icns "$ICONSET" -o "$APP_BUNDLE/Contents/Resources/ProximV.icns" >/dev/null 2>&1 || true
    rm -rf "$ICONSET"
fi

cat > "$APP_BUNDLE/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>ProximV Launcher</string>
    <key>CFBundleDisplayName</key>
    <string>ProximV Launcher</string>
    <key>CFBundleIdentifier</key>
    <string>pl.panixyu.proximvlauncher</string>
    <key>CFBundleVersion</key>
    <string>7.5.0</string>
    <key>CFBundleShortVersionString</key>
    <string>7.5.0</string>
    <key>CFBundleExecutable</key>
    <string>proximv-launcher</string>
    <key>CFBundleIconFile</key>
    <string>ProximV.icns</string>
    <key>LSMinimumSystemVersion</key>
    <string>11.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
EOF

cat > "$APP_BUNDLE/Contents/MacOS/proximv-launcher" <<EOF
#!/usr/bin/env bash
exec python3 "$APP_DIR/mc_gui.py" "\$@"
EOF
chmod +x "$APP_BUNDLE/Contents/MacOS/proximv-launcher"

echo ""
echo "[OK] Zainstalowano: $APP_BUNDLE"
echo "[INFO] Jeśli nie masz Javy 21, zainstaluj: brew install --cask temurin@21"
