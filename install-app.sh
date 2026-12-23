#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="$HOME/.local/bin"
ICON_BASE="$HOME/.local/share/icons/hicolor"
ICON_DIR="$ICON_BASE/scalable/apps"
DESKTOP_DIR="$HOME/.local/share/applications"

chmod +x "$APP_DIR/mc_launcher.py" "$APP_DIR/mc_gui.py"

mkdir -p "$BIN_DIR" "$ICON_DIR" "$DESKTOP_DIR"

# Usuń stary wpis MC Launcher, jeśli był wcześniej instalowany
rm -f "$DESKTOP_DIR/mc-launcher.desktop" "$ICON_DIR/mc-launcher.svg"

ln -sf "$APP_DIR/mc_launcher.py" "$BIN_DIR/proximv"
ln -sf "$APP_DIR/mc_gui.py" "$BIN_DIR/proximv-launcher"
cp -f "$APP_DIR/icon.svg" "$ICON_DIR/proximv-launcher.svg"

# Wygeneruj też wersje PNG (48/64/128/256), aby każde menu/dock odświeżyło ikonę
if command -v python3 >/dev/null 2>&1; then
    QT_QPA_PLATFORM=offscreen python3 - "$APP_DIR/icon.svg" "$ICON_BASE" <<'PYEOF' || true
import sys
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication

svg_path = sys.argv[1]
base = Path(sys.argv[2])
app = QApplication([])
renderer = QSvgRenderer(svg_path)
if not renderer.isValid():
    sys.exit(1)
for sz in (48, 64, 128, 256):
    out_dir = base / f"{sz}x{sz}" / "apps"
    out_dir.mkdir(parents=True, exist_ok=True)
    pm = QPixmap(sz, sz)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    renderer.render(p)
    p.end()
    pm.save(str(out_dir / "proximv-launcher.png"), "PNG")
PYEOF
fi

cat > "$DESKTOP_DIR/proximv-launcher.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=ProximV Launcher
Comment=Własny launcher Minecraft by Panixyu (tryb offline)
Exec=$BIN_DIR/proximv-launcher
Icon=$ICON_DIR/proximv-launcher.svg
Terminal=false
Categories=Game;
StartupWMClass=proximv-launcher
EOF

chmod +x "$DESKTOP_DIR/proximv-launcher.desktop"

if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "$ICON_BASE" >/dev/null 2>&1 || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$DESKTOP_DIR" >/dev/null 2>&1 || true
fi
if command -v kbuildsycoca6 >/dev/null 2>&1; then
    kbuildsycoca6 --noincremental >/dev/null 2>&1 || true
elif command -v kbuildsycoca5 >/dev/null 2>&1; then
    kbuildsycoca5 --noincremental >/dev/null 2>&1 || true
fi

echo "[OK] Zaktualizowano ProximV Launcher i ikonę w menu aplikacji:"
echo "  - SVG:                    $ICON_DIR/proximv-launcher.svg"
echo "  - PNG:                    48x48, 64x64, 128x128, 256x256"
echo "  - Wpis w menu:            $DESKTOP_DIR/proximv-launcher.desktop"
echo "  - Polecenie GUI:          proximv-launcher"
echo "  - Polecenie terminalowe:  proximv"
