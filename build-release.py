#!/usr/bin/env python3
"""Buduje samodzielną aplikację ProximV Launcher za pomocą PyInstaller.

Obsługuje bieżący system operacyjny:
- Linux:   dist/ProximV-Launcher
- Windows: dist/ProximV-Launcher.exe
- macOS:   dist/ProximV Launcher.app

Użycie:
    pip install pyinstaller PySide6
    python3 build-release.py
"""

from __future__ import annotations

import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ICON_SVG = ROOT / "icon.svg"


def generate_platform_icon() -> Path | None:
    try:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QImage, QPainter
        from PySide6.QtSvg import QSvgRenderer
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance() or QApplication([])
        renderer = QSvgRenderer(str(ICON_SVG))
        if not renderer.isValid():
            return None
        img = QImage(256, 256, QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)
        p = QPainter(img)
        renderer.render(p)
        p.end()

        sys_name = platform.system().lower()
        if sys_name.startswith("win"):
            out = ROOT / "build" / "icon.ico"
            out.parent.mkdir(parents=True, exist_ok=True)
            img.save(str(out), "ICO")
            return out
        if sys_name == "darwin":
            png = ROOT / "build" / "icon.png"
            png.parent.mkdir(parents=True, exist_ok=True)
            img.save(str(png), "PNG")
            iconset = ROOT / "build" / "ProximV.iconset"
            iconset.mkdir(parents=True, exist_ok=True)
            for sz in (16, 32, 64, 128, 256):
                scaled = img.scaled(sz, sz, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                scaled.save(str(iconset / f"icon_{sz}x{sz}.png"), "PNG")
            icns = ROOT / "build" / "ProximV.icns"
            subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(icns)], check=False)
            return icns if icns.exists() else png
        out = ROOT / "build" / "icon.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(str(out), "PNG")
        return out
    except Exception as e:
        print(f"[UWAGA] Nie udało się wygenerować ikony: {e}")
        return None


def main() -> int:
    sys_name = platform.system().lower()
    sep = ";" if sys_name.startswith("win") else ":"
    icon_path = generate_platform_icon()

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name", "ProximV Launcher" if sys_name == "darwin" else "ProximV-Launcher",
        "--add-data", f"{ICON_SVG}{sep}.",
        "--add-data", f"{ROOT / 'mc_launcher.py'}{sep}.",
    ]
    if sys_name != "darwin":
        cmd.append("--onefile")
    if icon_path:
        cmd.extend(["--icon", str(icon_path)])
    cmd.append(str(ROOT / "mc_gui.py"))

    print("[INFO] Uruchamiam PyInstaller:")
    print(" ", " ".join(cmd))
    return subprocess.call(cmd, cwd=str(ROOT))


if __name__ == "__main__":
    raise SystemExit(main())
