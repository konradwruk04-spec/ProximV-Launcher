#!/usr/bin/env python3
"""ProximV Launcher v5.0 — nowoczesna aplikacja desktopowa (PySide6 / Qt6).

Nowości v5.0:
- Pełna przebudowa wizualna: tło z poświatą ambient + siatką kropek, dynamiczne ikony SVG,
  górny pasek nagłówka, zgrupowany panel boczny, bento dashboard bez pustych stref
- Ulepszony render postaci/skina 3D na izometrycznym podeście (środek lekko po prawej)
  + klikalne pole zmiany skina .png (64x64 / 64x32)
- Kafelki statystyk z ikonami, Szybkie akcje 2x2 i podgląd ostatnich logów na ekranie Graj
- Galeria 8 motywów z podglądem na żywo, animacje UI, konta offline, profile Vanilla/Fabric,
  Modrinth, światy z backupem ZIP, ping serwera SLP, presety JVM, GameMode i MangoHud
"""

from __future__ import annotations

import hashlib
import math
import os
import random
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from PySide6.QtCore import QByteArray, QEasingCurve, QPointF, QRectF, QSize, Qt, QThread, QTimer, QUrl, QVariantAnimation, Signal
from PySide6.QtGui import (
    QColor,
    QCursor,
    QDesktopServices,
    QFont,
    QIcon,
    QImage,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
    QShortcut,
    QSyntaxHighlighter,
    QTextCharFormat,
    QTextCursor,
    QTransform,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QStackedWidget,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import mc_launcher as core  # noqa: E402

ICON_PATH = SCRIPT_DIR / "icon.svg"

THEMES: dict[str, dict[str, str]] = {
    "aurora": {
        "name": "Aurora Violet",
        "desc": "Głęboki fiolet i różowa zorza polarna.",
        "bg": "#07060d", "sidebar": "#0b0915", "card": "#131024", "card_alt": "#1b1633",
        "border": "#272045", "border_hi": "#4c3b85", "input": "#0a0814",
        "text": "#f5f3ff", "muted": "#948ab8",
        "accent": "#8b5cf6", "accent_hover": "#a78bfa", "accent2": "#ec4899",
        "accent_soft": "#241845", "accent_text": "#c4b5fd", "btn_fg": "#ffffff",
        "hero1": "#160e31", "hero2": "#24103c", "hero3": "#090612",
    },
    "emerald": {
        "name": "Emerald Prism",
        "desc": "Szmaragd Minecrafta z cyjanowym blaskiem.",
        "bg": "#060b0d", "sidebar": "#091014", "card": "#0f181f", "card_alt": "#15232d",
        "border": "#1b2c36", "border_hi": "#2e4d5e", "input": "#070d11",
        "text": "#ecfdf5", "muted": "#7d99a6",
        "accent": "#22c55e", "accent_hover": "#4ade80", "accent2": "#06b6d4",
        "accent_soft": "#0e2d22", "accent_text": "#4ade80", "btn_fg": "#04140b",
        "hero1": "#08201b", "hero2": "#0a2930", "hero3": "#050a0d",
    },
    "arctic": {
        "name": "Arctic Sapphire",
        "desc": "Lodowaty błękit i głęboki granat.",
        "bg": "#050911", "sidebar": "#080e18", "card": "#0e1727", "card_alt": "#15233a",
        "border": "#1c2e4a", "border_hi": "#305080", "input": "#060b14",
        "text": "#edf6ff", "muted": "#7e98b8",
        "accent": "#38bdf8", "accent_hover": "#7dd3fc", "accent2": "#6366f1",
        "accent_soft": "#0e2742", "accent_text": "#7dd3fc", "btn_fg": "#041320",
        "hero1": "#081a30", "hero2": "#101e42", "hero3": "#050911",
    },
    "crimson": {
        "name": "Crimson Nether",
        "desc": "Wulkaniczny grafit, rubin i żar lawy.",
        "bg": "#0c0608", "sidebar": "#12090c", "card": "#1c0f14", "card_alt": "#29151e",
        "border": "#3c1f29", "border_hi": "#693144", "input": "#0e0709",
        "text": "#fff1f2", "muted": "#b08693",
        "accent": "#f43f5e", "accent_hover": "#fb7185", "accent2": "#f59e0b",
        "accent_soft": "#36111d", "accent_text": "#fda4af", "btn_fg": "#ffffff",
        "hero1": "#2e0c18", "hero2": "#2f170f", "hero3": "#0b0507",
    },
    "solar": {
        "name": "Solar Gold",
        "desc": "Czarny karbon ze złotem i zachodem słońca.",
        "bg": "#0b0906", "sidebar": "#110e08", "card": "#1a150c", "card_alt": "#261e12",
        "border": "#382c1a", "border_hi": "#614b2a", "input": "#0d0a06",
        "text": "#fefce8", "muted": "#ab9b7e",
        "accent": "#f59e0b", "accent_hover": "#fbbf24", "accent2": "#f97316",
        "accent_soft": "#33240c", "accent_text": "#fcd34d", "btn_fg": "#1a1002",
        "hero1": "#291c08", "hero2": "#2f170b", "hero3": "#0a0805",
    },
    "sakura": {
        "name": "Sakura Dusk",
        "desc": "Kwitnąca wiśnia, śliwka i brzoskwinia.",
        "bg": "#0c080f", "sidebar": "#120c17", "card": "#1c1323", "card_alt": "#271b31",
        "border": "#3a2645", "border_hi": "#613f73", "input": "#0e0912",
        "text": "#fdf2f8", "muted": "#ac8db5",
        "accent": "#f472b6", "accent_hover": "#f9a8d4", "accent2": "#fb923c",
        "accent_soft": "#38182e", "accent_text": "#f9a8d4", "btn_fg": "#1f0715",
        "hero1": "#2b1126", "hero2": "#301824", "hero3": "#0c070f",
    },
    "lime": {
        "name": "Cyber Lime",
        "desc": "Matowa czerń i neonowa limonka.",
        "bg": "#060906", "sidebar": "#090e09", "card": "#101910", "card_alt": "#162416",
        "border": "#213621", "border_hi": "#365936", "input": "#070c07",
        "text": "#f0fdf4", "muted": "#7f9e81",
        "accent": "#84cc16", "accent_hover": "#a3e635", "accent2": "#10b981",
        "accent_soft": "#1c320c", "accent_text": "#bef264", "btn_fg": "#0b1403",
        "hero1": "#122209", "hero2": "#0a241a", "hero3": "#050906",
    },
    "nord": {
        "name": "Nord Frost",
        "desc": "Stonowany arktyczny łupek inspirowany Nord.",
        "bg": "#1e222a", "sidebar": "#232832", "card": "#2b313e", "card_alt": "#343c4c",
        "border": "#3b4252", "border_hi": "#4e5970", "input": "#212630",
        "text": "#eceff4", "muted": "#9aa6ba",
        "accent": "#88c0d0", "accent_hover": "#9ed3e2", "accent2": "#81a1c1",
        "accent_soft": "#2c3f4f", "accent_text": "#a3dce8", "btn_fg": "#182028",
        "hero1": "#2e3440", "hero2": "#253447", "hero3": "#1d2129",
    },
    "midnight": {
        "name": "Midnight Glass",
        "desc": "Ciemny karbon, elektryczny cyjan i ametystowe refleksy.",
        "bg": "#05070e", "sidebar": "#070a14", "card": "#0d1324", "card_alt": "#141e38",
        "border": "#1e2a4a", "border_hi": "#334d82", "input": "#060912",
        "text": "#f0f6ff", "muted": "#8298c4",
        "accent": "#22d3ee", "accent_hover": "#67e8f9", "accent2": "#8b5cf6",
        "accent_soft": "#0e2438", "accent_text": "#67e8f9", "btn_fg": "#031318",
        "hero1": "#08142b", "hero2": "#181038", "hero3": "#05070e",
    },
    "obsidian": {
        "name": "Obsidian Ember",
        "desc": "Głęboki obsydian z miedzianym żarem i szampanem.",
        "bg": "#080606", "sidebar": "#0d0909", "card": "#171110", "card_alt": "#221816",
        "border": "#33221f", "border_hi": "#5c3b34", "input": "#0a0707",
        "text": "#fff7f2", "muted": "#a88d84",
        "accent": "#fb7185", "accent_hover": "#fda4af", "accent2": "#f59e0b",
        "accent_soft": "#30161a", "accent_text": "#fecdd3", "btn_fg": "#1c070a",
        "hero1": "#261014", "hero2": "#2b190d", "hero3": "#080606",
    },
    "tokyo": {
        "name": "Tokyo Night",
        "desc": "Nocny indygo, neonowy błękit i lawendowe światła miasta.",
        "bg": "#0f111a", "sidebar": "#131622", "card": "#191d2e", "card_alt": "#222740",
        "border": "#2a304d", "border_hi": "#414c78", "input": "#111420",
        "text": "#e4e8ff", "muted": "#8892b8",
        "accent": "#7aa2f7", "accent_hover": "#a0bdff", "accent2": "#bb9af7",
        "accent_soft": "#222c4d", "accent_text": "#b8ceff", "btn_fg": "#0b1020",
        "hero1": "#171c36", "hero2": "#221b3d", "hero3": "#0f111a",
    },
    "synthwave": {
        "name": "Synthwave Dusk",
        "desc": "Retro-futurystyczna magenta, turkus i zachód słońca.",
        "bg": "#0a0614", "sidebar": "#0f091d", "card": "#1a1030", "card_alt": "#241642",
        "border": "#362061", "border_hi": "#5f36a6", "input": "#0d081a",
        "text": "#fdf4ff", "muted": "#a88fd1",
        "accent": "#f43f8e", "accent_hover": "#ff6fae", "accent2": "#22d3ee",
        "accent_soft": "#33143d", "accent_text": "#ff9ed0", "btn_fg": "#ffffff",
        "hero1": "#2a0c3a", "hero2": "#122444", "hero3": "#0a0614",
    },
}

ACCENT_PRESETS = [
    ("#8b5cf6", "Ametyst"),
    ("#22c55e", "Szmaragd"),
    ("#38bdf8", "Diament"),
    ("#f472b6", "Sakura"),
    ("#f59e0b", "Złoto"),
    ("#f43f5e", "Karmazyn"),
]

# Dynamiczne wektorowe ikony (Lucide-style 24x24)
SVG_PATHS: dict[str, str] = {
    "play": '<polygon points="6 4 20 12 6 20 6 4" fill="{c}" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>',
    "users": '<circle cx="9" cy="8" r="3.5" fill="none" stroke="{c}" stroke-width="2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/><path d="M16 5a3 3 0 0 1 0 6M19 14c1.8.8 3 2.6 3 5" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/>',
    "layers": '<polygon points="12 3 21 8 12 13 3 8 12 3" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/><polyline points="3 12.5 12 17.5 21 12.5" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><polyline points="3 17 12 22 21 17" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "puzzle": '<path d="M12 2l2.4 4.8L20 7.6l-4 3.9.9 5.5L12 14.4 7.1 17l.9-5.5-4-3.9 5.6-.8L12 2z" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/>',
    "globe": '<circle cx="12" cy="12" r="9" fill="none" stroke="{c}" stroke-width="2"/><ellipse cx="12" cy="12" rx="4" ry="9" fill="none" stroke="{c}" stroke-width="1.7"/><line x1="3" y1="12" x2="21" y2="12" stroke="{c}" stroke-width="1.7"/>',
    "palette": '<path d="M12 3a9 9 0 0 0 0 18h1.5a2.5 2.5 0 0 0 0-5H12a1.5 1.5 0 0 1 0-3h4a5 5 0 0 0 0-10z" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/><circle cx="7.5" cy="11" r="1.2" fill="{c}"/><circle cx="10.5" cy="7.5" r="1.2" fill="{c}"/><circle cx="15" cy="7.5" r="1.2" fill="{c}"/>',
    "terminal": '<polyline points="5 7 11 12 5 17" fill="none" stroke="{c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/><line x1="12" y1="18" x2="19" y2="18" stroke="{c}" stroke-width="2.1" stroke-linecap="round"/>',
    "settings": '<circle cx="12" cy="12" r="3" fill="none" stroke="{c}" stroke-width="2"/><path d="M19.4 15a1.6 1.6 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.6 1.6 0 0 0-1.8-.3 1.6 1.6 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.6 1.6 0 0 0-1-1.5 1.6 1.6 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.6 1.6 0 0 0 .3-1.8 1.6 1.6 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.6 1.6 0 0 0 1.5-1 1.6 1.6 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.6 1.6 0 0 0 1.8.3H9a1.6 1.6 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.6 1.6 0 0 0 1 1.5 1.6 1.6 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.6 1.6 0 0 0-.3 1.8V9a1.6 1.6 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.6 1.6 0 0 0-1.5 1z" fill="none" stroke="{c}" stroke-width="1.6"/>',
    "cpu": '<rect x="6" y="6" width="12" height="12" rx="2" fill="none" stroke="{c}" stroke-width="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1" fill="{c}"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>',
    "clock": '<circle cx="12" cy="12" r="9" fill="none" stroke="{c}" stroke-width="2"/><polyline points="12 7 12 12 15.5 14" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "cube": '<path d="M12 2.5l8.5 4.8v9.4L12 21.5 3.5 16.7V7.3L12 2.5z" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/><polyline points="3.5 7.3 12 12.1 20.5 7.3" fill="none" stroke="{c}" stroke-width="1.8"/><line x1="12" y1="12.1" x2="12" y2="21.5" stroke="{c}" stroke-width="1.8"/>',
    "folder": '<path d="M3 6.5A2 2 0 0 1 5 4.5h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-11z" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/>',
    "shirt": '<path d="M16 4l4 3-2 4-2-1.5V20H8V9.5L6 11 4 7l4-3c1 1.6 2.5 2.3 4 2.3S15 5.6 16 4z" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/>',
    "sparkles": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16z" fill="{c}"/>',
    "download": '<path d="M12 4v11M7.5 11l4.5 4.5 4.5-4.5M5 19.5h14" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "wifi": '<path d="M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0M12 19.5h.01" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/>',
    "discord": '<path d="M20.317 4.37a19.79 19.79 0 0 0-4.885-1.515.074.074 0 0 0-.079.037c-.21.375-.444.864-.608 1.25a18.27 18.27 0 0 0-5.487 0 12.64 12.64 0 0 0-.617-1.25.077.077 0 0 0-.079-.037A19.74 19.74 0 0 0 3.677 4.37a.07.07 0 0 0-.032.027C.533 9.046-.32 13.58.099 18.057a.082.082 0 0 0 .031.057 19.9 19.9 0 0 0 5.993 3.03.078.078 0 0 0 .084-.028c.462-.63.874-1.295 1.226-1.994a.076.076 0 0 0-.041-.106 13.1 13.1 0 0 1-1.872-.892.077.077 0 0 1-.008-.128 10.2 10.2 0 0 0 .372-.292.074.074 0 0 1 .077-.01c3.928 1.793 8.18 1.793 12.062 0a.074.074 0 0 1 .078.01c.12.098.246.198.373.292a.077.077 0 0 1-.006.127 12.3 12.3 0 0 1-1.873.892.077.077 0 0 0-.041.107c.36.698.772 1.362 1.225 1.993a.076.076 0 0 0 .084.028 19.84 19.84 0 0 0 6.002-3.03.077.077 0 0 0 .032-.054c.5-5.177-.838-9.674-3.549-13.66a.061.061 0 0 0-.031-.028zM8.02 15.33c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.956-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.956 2.418-2.157 2.418zm7.975 0c-1.183 0-2.157-1.085-2.157-2.419 0-1.333.955-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.333-.946 2.418-2.157 2.418z" fill="{c}"/>',
    "trash": '<polyline points="4 7 20 7" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M6 7l1 13a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1l1-13" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/>',
    "crown": '<path d="M3 7l4.5 4L12 5l4.5 6L21 7l-2 11H5L3 7z" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/><line x1="5" y1="20" x2="19" y2="20" stroke="{c}" stroke-width="2" stroke-linecap="round"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2" fill="none" stroke="{c}" stroke-width="1.9"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1" fill="none" stroke="{c}" stroke-width="1.9"/>',
    "external": '<path d="M14 4h6v6M20 4L10 14M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" fill="none" stroke="{c}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>',
    "history": '<path d="M3 12a9 9 0 1 0 3-6.7L3 8" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><polyline points="3 3 3 8 8 8" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><polyline points="12 7 12 12 15.5 14" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    "search": '<circle cx="11" cy="11" r="7" fill="none" stroke="{c}" stroke-width="2"/><line x1="20" y1="20" x2="16.2" y2="16.2" stroke="{c}" stroke-width="2.1" stroke-linecap="round"/>',
    "zap": '<polygon points="13 2 3 14 11 14 10 22 21 10 13 10 13 2" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/>',
    "bug": '<rect x="7.5" y="7" width="9" height="12" rx="4.5" fill="none" stroke="{c}" stroke-width="1.9"/><path d="M9.5 7V5.5a2.5 2.5 0 0 1 5 0V7M3 13h4.5M16.5 13H21M4.5 8l3 2M19.5 8l-3 2M4.5 18l3-2M19.5 18l-3-2" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>',
    "sliders": '<line x1="4" y1="6" x2="20" y2="6" stroke="{c}" stroke-width="1.9" stroke-linecap="round"/><circle cx="9" cy="6" r="2.2" fill="{c}"/><line x1="4" y1="12" x2="20" y2="12" stroke="{c}" stroke-width="1.9" stroke-linecap="round"/><circle cx="15" cy="12" r="2.2" fill="{c}"/><line x1="4" y1="18" x2="20" y2="18" stroke="{c}" stroke-width="1.9" stroke-linecap="round"/><circle cx="10.5" cy="18" r="2.2" fill="{c}"/>',
    "shield": '<path d="M12 2.5L4.5 5.8v5.5c0 4.9 3.2 9 7.5 10.2 4.3-1.2 7.5-5.3 7.5-10.2V5.8L12 2.5z" fill="none" stroke="{c}" stroke-width="1.9" stroke-linejoin="round"/><polyline points="8.8 12.2 11 14.4 15.5 9.8" fill="none" stroke="{c}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>',
    "arrow_up": '<circle cx="12" cy="12" r="9" fill="none" stroke="{c}" stroke-width="1.9"/><polyline points="8.5 12 12 8.5 15.5 12" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><line x1="12" y1="8.5" x2="12" y2="16" stroke="{c}" stroke-width="2" stroke-linecap="round"/>',
}


def make_svg_pixmap(name: str, color: str, size: int = 20) -> QPixmap:
    inner = SVG_PATHS.get(name, SVG_PATHS["cube"]).format(c=color)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{size}" height="{size}">{inner}</svg>'
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    renderer.render(p)
    p.end()
    pm.setDevicePixelRatio(2.0)
    return pm


def make_svg_icon(name: str, color: str, size: int = 18) -> QIcon:
    return QIcon(make_svg_pixmap(name, color, size))


def make_mod_icon_pixmap(
    name: str,
    theme_key: str,
    icon_bytes: bytes = b"",
    icon_path: Path | None = None,
    size: int = 44,
    radius: float = 11.0,
) -> QPixmap:
    """Tworzy zaokrągloną ikonę moda z bajtów JAR, cache Modrinth lub monogramu."""
    src_img = QImage()
    if icon_bytes:
        src_img.loadFromData(icon_bytes)
    elif icon_path and icon_path.exists():
        src_img.load(str(icon_path))

    dpr = 2.0
    pm = QPixmap(int(size * dpr), int(size * dpr))
    pm.fill(Qt.GlobalColor.transparent)
    pm.setDevicePixelRatio(dpr)

    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

    rect = QRectF(0.5, 0.5, size - 1.0, size - 1.0)
    clip = QPainterPath()
    clip.addRoundedRect(rect, radius, radius)
    p.setClipPath(clip)

    if not src_img.isNull():
        t = THEMES.get(theme_key, THEMES["aurora"])
        p.fillRect(rect, QColor(t["input"]))
        scaled = src_img.scaled(
            int(size * dpr),
            int(size * dpr),
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )
        # Dla małych pixel-artowych ikon (<=64px) użyj ostrego skalowania
        if src_img.width() <= 64 and src_img.height() <= 64:
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
            scaled = src_img.scaled(
                int(size * dpr),
                int(size * dpr),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.FastTransformation,
            )
        p.drawImage(rect, scaled)
    else:
        digest = hashlib.sha256((name.strip() or "M").lower().encode("utf-8")).digest()
        hue = (digest[0] * 360) // 256
        c1 = QColor.fromHsv(hue, 165, 190)
        c2 = QColor.fromHsv((hue + 48) % 360, 175, 120)
        grad = QLinearGradient(0, 0, size, size)
        grad.setColorAt(0.0, c1)
        grad.setColorAt(1.0, c2)
        p.fillRect(rect, grad)
        # Subtelny połysk w górnym lewym rogu
        shine = QRadialGradient(QPointF(size * 0.25, size * 0.2), size * 0.65)
        shine.setColorAt(0.0, QColor(255, 255, 255, 65))
        shine.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.fillRect(rect, shine)
        clean = "".join(ch for ch in name.strip() if ch.isalnum())
        mono = (clean[:2] if len(clean) >= 2 else (clean or "M")).upper()
        f = QFont()
        f.setPointSize(13)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor("#ffffff"))
        p.drawText(rect, Qt.AlignmentFlag.AlignCenter, mono)

    p.setClipping(False)
    p.setPen(QPen(QColor(255, 255, 255, 42), 1.0))
    p.drawRoundedRect(rect, radius, radius)
    p.end()
    return pm


def format_downloads(num: int) -> str:
    if num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    if num >= 1_000:
        return f"{num / 1_000:.1f}K"
    return str(num)


def _hex_rgba(hex_color: str, alpha: float) -> str:
    c = QColor(hex_color)
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, {alpha:.3f})"


def _ensure_ui_svg(filename: str, inner_svg: str) -> str:
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="14" height="14">{inner_svg}</svg>'
    import tempfile
    for base in (core.CONFIG_DIR, Path(tempfile.gettempdir())):
        try:
            base.mkdir(parents=True, exist_ok=True)
            path = base / filename
            path.write_text(svg, encoding="utf-8")
            return path.as_posix()
        except OSError:
            continue
    return ""


def _ensure_chevron_svg(color: str) -> str:
    return _ensure_ui_svg(
        "proximv_chevron.svg",
        f'<polyline points="6 9 12 15 18 9" fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
    )


def _ensure_check_svg(color: str) -> str:
    return _ensure_ui_svg(
        "proximv_check.svg",
        f'<polyline points="5 12.5 10 17.5 19 7" fill="none" stroke="{color}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>',
    )


def build_stylesheet(theme_key: str, glass: bool = True) -> str:
    t = THEMES.get(theme_key, THEMES["aurora"])
    card_bg = _hex_rgba(t["card"], 0.72) if glass else t["card"]
    card_alt_bg = _hex_rgba(t["card_alt"], 0.80) if glass else t["card_alt"]
    dock_bg = _hex_rgba(t["card"], 0.82) if glass else t["card"]
    input_bg = _hex_rgba(t["input"], 0.84) if glass else t["input"]
    topbar_bg = _hex_rgba(t["sidebar"], 0.56) if glass else t["sidebar"]
    border_soft = _hex_rgba(t["border_hi"], 0.58) if glass else t["border"]
    border_glow = _hex_rgba(t["accent"], 0.45)
    chevron_path = _ensure_chevron_svg(t["muted"])
    chevron_css = f'image: url("{chevron_path}"); width: 13px; height: 13px;' if chevron_path else ""
    check_path = _ensure_check_svg(t["btn_fg"])
    check_css = f'image: url("{check_path}");' if check_path else ""
    return f"""
QMainWindow {{
    background-color: {t['bg']};
}}
QWidget {{
    color: {t['text']};
    font-size: 13px;
}}
QLabel, QCheckBox, QRadioButton {{
    background-color: transparent;
}}
QCheckBox::indicator {{
    width: 17px;
    height: 17px;
    border-radius: 5px;
    border: 1.5px solid {t['border_hi']};
    background-color: {input_bg};
}}
QCheckBox::indicator:hover {{
    border-color: {t['accent']};
}}
QCheckBox::indicator:checked {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {t['accent']}, stop:1 {t['accent2']});
    border-color: {t['accent_hover']};
    {check_css}
}}
QWidget#transparentPage {{
    background-color: transparent;
}}
QWidget#sidebar {{
    background-color: transparent;
    border-right: 1px solid {border_soft};
}}
QWidget#topBar {{
    background-color: {topbar_bg};
    border-bottom: 1px solid {border_soft};
}}
QWidget#card {{
    background-color: {card_bg};
    border: 1px solid {border_soft};
    border-radius: 16px;
}}
QWidget#dockCard {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {_hex_rgba(t['card_alt'], 0.84 if glass else 1.0)}, stop:1 {dock_bg});
    border: 1px solid {border_glow};
    border-radius: 18px;
}}
QWidget#profileCard, QWidget#accountCard, QWidget#worldCard {{
    background-color: {card_bg};
    border: 1px solid {border_soft};
    border-radius: 15px;
}}
QWidget#profileCard[active="true"], QWidget#accountCard[active="true"] {{
    background-color: {_hex_rgba(t['accent_soft'], 0.82 if glass else 1.0)};
    border: 1.5px solid {t['accent']};
}}
QPushButton#playerChip {{
    background-color: {card_bg};
    border: 1px solid {border_soft};
    border-radius: 14px;
    padding: 5px;
    text-align: left;
}}
QPushButton#playerChip:hover {{
    background-color: {card_alt_bg};
    border-color: {t['accent']};
}}
QPushButton#navBtn {{
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 11px;
    padding: 9px 12px;
    text-align: left;
    color: {t['muted']};
    font-size: 13px;
    font-weight: 600;
}}
QPushButton#navBtn:hover {{
    background-color: {_hex_rgba(t['card_alt'], 0.65)};
    color: {t['text']};
}}
QPushButton#navBtn:checked {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {_hex_rgba(t['accent'], 0.28)}, stop:1 {_hex_rgba(t['accent2'], 0.12)});
    border: 1px solid {_hex_rgba(t['accent'], 0.65)};
    color: {t['accent_text']};
}}
QPushButton {{
    background-color: {card_alt_bg};
    border: 1px solid {t['border_hi']};
    border-radius: 10px;
    padding: 7px 14px;
    color: {t['text']};
    font-weight: 600;
}}
QPushButton:hover {{
    border-color: {t['accent']};
    background-color: {t['accent_soft']};
}}
QPushButton:pressed {{
    background-color: {_hex_rgba(t['accent'], 0.30)};
}}
QPushButton:disabled {{
    color: {t['muted']};
    background-color: {card_bg};
    border-color: {t['border']};
}}
QPushButton#quickTile {{
    background-color: {_hex_rgba(t['input'], 0.78 if glass else 1.0)};
    border: 1px solid {border_soft};
    border-radius: 12px;
    padding: 9px 11px;
    text-align: left;
    color: {t['text']};
    font-weight: 600;
    font-size: 12px;
}}
QPushButton#quickTile:hover {{
    background-color: {_hex_rgba(t['accent_soft'], 0.90)};
    border-color: {t['accent']};
    color: {t['accent_text']};
}}
QPushButton#quickTile:pressed {{
    background-color: {_hex_rgba(t['accent'], 0.30)};
}}
QPushButton#playBtn {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0.2, stop:0 {t['accent']}, stop:0.55 {t['accent_hover']}, stop:1 {t['accent2']});
    border: 1px solid rgba(255, 255, 255, 0.32);
    border-bottom: 2px solid rgba(0, 0, 0, 0.30);
    color: {t['btn_fg']};
    font-size: 15px;
    font-weight: 800;
    padding: 13px 28px;
    border-radius: 13px;
    letter-spacing: 1.2px;
}}
QPushButton#playBtn:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0.2, stop:0 {t['accent_hover']}, stop:0.6 {t['accent2']}, stop:1 {t['accent_hover']});
    border: 1px solid rgba(255, 255, 255, 0.50);
}}
QPushButton#playBtn:pressed {{
    background: {t['accent']};
}}
QPushButton#playBtn:disabled {{
    background: {card_alt_bg};
    color: {t['muted']};
    border-color: {t['border']};
}}
QPushButton#stopBtn {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:1 #f97316);
    border: 1px solid rgba(255, 255, 255, 0.25);
    color: #ffffff;
    font-size: 15px;
    font-weight: 800;
    padding: 13px 28px;
    border-radius: 13px;
}}
QPushButton#stopBtn:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f87171, stop:1 #fb923c);
}}
QPushButton#accentBtn {{
    background-color: {t['accent_soft']};
    border: 1px solid {t['accent']};
    color: {t['accent_text']};
}}
QPushButton#accentBtn:hover {{
    background-color: {t['accent']};
    color: {t['btn_fg']};
}}
QPushButton#dangerBtn {{
    background-color: rgba(56, 18, 24, 0.85);
    border: 1px solid #7f2936;
    color: #fca5a5;
}}
QPushButton#dangerBtn:hover {{
    background-color: #521c25;
    border-color: #fb7185;
}}
QPushButton#ghostPill {{
    background-color: {_hex_rgba(t['card'], 0.78)};
    border: 1px solid {border_soft};
    border-radius: 14px;
    padding: 4px 12px;
    font-size: 12px;
    color: {t['text']};
}}
QPushButton#ghostPill:hover {{
    border-color: {t['accent']};
    background-color: {t['accent_soft']};
    color: {t['accent_text']};
}}
QPushButton#ghostPill:checked {{
    background-color: {t['accent_soft']};
    border-color: {t['accent']};
    color: {t['accent_text']};
}}
QPushButton#searchPill {{
    background-color: {_hex_rgba(t['input'], 0.82)};
    border: 1px solid {border_soft};
    border-radius: 14px;
    padding: 4px 12px;
    font-size: 12px;
    color: {t['muted']};
    text-align: left;
}}
QPushButton#searchPill:hover {{
    border-color: {t['accent']};
    color: {t['text']};
    background-color: {_hex_rgba(t['card_alt'], 0.85)};
}}
QPushButton#discordBtn {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #5865f2, stop:1 #7280fa);
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 10px;
    padding: 7px 14px;
    color: #ffffff;
    font-weight: 700;
}}
QPushButton#discordBtn:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6b76f8, stop:1 #8895ff);
}}
QPushButton#discordPill {{
    background-color: rgba(88, 101, 242, 0.24);
    border: 1px solid rgba(114, 128, 250, 0.72);
    border-radius: 14px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 700;
    color: #d3d7ff;
}}
QPushButton#discordPill:hover {{
    background-color: #5865f2;
    color: #ffffff;
}}
QPushButton#creatorCard {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(88, 101, 242, 0.16), stop:1 rgba(139, 92, 246, 0.10));
    border: 1px solid rgba(114, 128, 250, 0.45);
    border-radius: 13px;
    padding: 6px;
    text-align: left;
}}
QPushButton#creatorCard:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(88, 101, 242, 0.30), stop:1 rgba(139, 92, 246, 0.18));
    border-color: #8895ff;
}}
QWidget#modCard {{
    background-color: {card_bg};
    border: 1px solid {border_soft};
    border-radius: 14px;
}}
QWidget#modCard:hover {{
    border-color: {t['accent']};
}}
QWidget#modCard[disabled_mod="true"] {{
    background-color: {input_bg};
    border: 1px solid {t['border']};
}}
QWidget#versionCard, QWidget#timelineCard {{
    background-color: {card_bg};
    border: 1px solid {border_soft};
    border-radius: 14px;
}}
QWidget#versionCard:hover, QWidget#timelineCard:hover {{
    border-color: {t['accent']};
}}
QWidget#timelineCard[current="true"] {{
    background-color: {_hex_rgba(t['accent_soft'], 0.85)};
    border: 1.5px solid {t['accent']};
}}
QLineEdit, QComboBox, QSpinBox {{
    background-color: {input_bg};
    border: 1px solid {border_soft};
    border-radius: 10px;
    padding: 8px 12px;
    color: {t['text']};
    selection-background-color: {t['accent']};
}}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border: 1.5px solid {t['accent']};
}}
QComboBox {{
    padding-right: 26px;
}}
QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    border: none;
    width: 24px;
}}
QComboBox::down-arrow {{
    {chevron_css}
}}
QComboBox QAbstractItemView {{
    background-color: {t['card']};
    border: 1px solid {t['border_hi']};
    border-radius: 10px;
    padding: 4px;
    selection-background-color: {t['accent_soft']};
    selection-color: {t['accent_text']};
    color: {t['text']};
    outline: none;
}}
QProgressBar {{
    background-color: {_hex_rgba(t['input'], 0.9)};
    border: 1px solid {_hex_rgba(t['border_hi'], 0.4)};
    border-radius: 4px;
    text-align: center;
    min-height: 7px;
    max-height: 7px;
    color: transparent;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t['accent']}, stop:0.5 {t['accent_hover']}, stop:1 {t['accent2']});
    border-radius: 3px;
}}
QSlider::groove:horizontal {{
    height: 6px;
    background: {input_bg};
    border-radius: 3px;
}}
QSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t['accent']}, stop:1 {t['accent2']});
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: #ffffff;
    border: 2px solid {t['accent']};
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 9px;
}}
QPlainTextEdit {{
    background-color: {input_bg};
    border: 1px solid {border_soft};
    border-radius: 12px;
    color: #dbe4f2;
    padding: 10px;
}}
QListWidget {{
    background-color: {input_bg};
    border: 1px solid {border_soft};
    border-radius: 12px;
    padding: 5px;
}}
QListWidget::item {{
    padding: 9px 12px;
    border-radius: 9px;
    margin-bottom: 2px;
}}
QListWidget::item:selected {{
    background-color: {t['accent_soft']};
    border: 1px solid {_hex_rgba(t['accent'], 0.6)};
    color: {t['accent_text']};
}}
QTabWidget::pane {{
    border: 1px solid {border_soft};
    border-radius: 14px;
    background-color: {card_bg};
    top: -1px;
}}
QTabBar::tab {{
    background: {_hex_rgba(t['sidebar'], 0.72)};
    color: {t['muted']};
    border: 1px solid {border_soft};
    border-bottom: none;
    padding: 8px 18px;
    margin-right: 4px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    font-weight: 600;
}}
QTabBar::tab:selected {{
    background: {card_bg};
    color: {t['accent_text']};
    border-top: 2px solid {t['accent']};
}}
QScrollArea {{
    border: none;
    background-color: transparent;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {_hex_rgba(t['border_hi'], 0.75)};
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{
    background: {t['accent']};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QMenu {{
    background-color: {t['card']};
    border: 1px solid {t['border_hi']};
    border-radius: 12px;
    padding: 6px;
}}
QMenu::item {{
    padding: 7px 14px;
    border-radius: 8px;
}}
QMenu::item:selected {{
    background-color: {t['accent_soft']};
    color: {t['accent_text']};
}}
QDialog {{
    background-color: {t['bg']};
}}
QLabel#pageTitle {{
    font-size: 24px;
    font-weight: 800;
    color: {t['text']};
}}
QLabel#sectionTitle {{
    font-size: 10px;
    font-weight: 800;
    color: {t['muted']};
    letter-spacing: 1.1px;
}}
QLabel#navGroup {{
    font-size: 9px;
    font-weight: 800;
    color: {t['muted']};
    letter-spacing: 1.5px;
    padding-left: 10px;
    padding-top: 8px;
    padding-bottom: 2px;
}}
QLabel#muted {{
    color: {t['muted']};
    font-size: 12px;
}}
QLabel#statValue {{
    font-size: 16px;
    font-weight: 800;
    color: {t['text']};
}}
QLabel#pillOk {{
    background-color: rgba(14, 42, 30, 0.88);
    color: #4ade80;
    border: 1px solid #228851;
    border-radius: 13px;
    padding: 4px 11px;
    font-size: 11px;
    font-weight: 700;
}}
QLabel#pillWarn {{
    background-color: rgba(51, 22, 27, 0.88);
    color: #fda4af;
    border: 1px solid #9f253c;
    border-radius: 13px;
    padding: 4px 11px;
    font-size: 11px;
    font-weight: 700;
}}
QLabel#pillAccent {{
    background-color: {_hex_rgba(t['accent_soft'], 0.88)};
    color: {t['accent_text']};
    border: 1px solid {t['accent']};
    border-radius: 13px;
    padding: 4px 11px;
    font-size: 11px;
    font-weight: 700;
}}
"""


# ---------------------------------------------------------------------------
# Atmosferyczne tło + customowe komponenty graficzne (QPainter)
# ---------------------------------------------------------------------------

TRANSITION_STYLES: list[tuple[str, str]] = [
    ("slide", "Slajd + Fade"),
    ("vertical", "Winda (pionowy)"),
    ("zoom", "Zoom + Fade"),
    ("fade", "Przenikanie (Fade)"),
]


class _TransitionOverlay(QWidget):
    """Lekka nakładka QPainter rysująca płynne przejście dwóch zrzutów stron."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.old_pm = QPixmap()
        self.new_pm = QPixmap()
        self.progress = 0.0
        self.direction = 1
        self.style_name = "slide"
        self.accent_color = QColor("#8b5cf6")
        self.backdrop_color: QColor | None = None
        self.hide()

    def paintEvent(self, _event: Any) -> None:
        if self.old_pm.isNull() and self.new_pm.isNull():
            return
        w = float(self.width())
        h = float(self.height())
        t = max(0.0, min(1.0, self.progress))
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        if self.backdrop_color is not None:
            p.fillRect(self.rect(), self.backdrop_color)

        if self.style_name == "vertical":
            dy_shift = 42.0 * self.direction
            if not self.old_pm.isNull():
                p.setOpacity(max(0.0, 1.0 - t * 1.15))
                p.drawPixmap(QPointF(0.0, -dy_shift * t), self.old_pm)
            if not self.new_pm.isNull():
                p.setOpacity(t)
                p.drawPixmap(QPointF(0.0, dy_shift * (1.0 - t)), self.new_pm)
        elif self.style_name == "zoom":
            if not self.old_pm.isNull():
                s_old = 1.0 - 0.045 * t
                p.save()
                p.setOpacity(max(0.0, 1.0 - t * 1.25))
                p.translate(w * 0.5, h * 0.5)
                p.scale(s_old, s_old)
                p.translate(-w * 0.5, -h * 0.5)
                p.drawPixmap(QPointF(0.0, 0.0), self.old_pm)
                p.restore()
            if not self.new_pm.isNull():
                s_new = 0.94 + 0.06 * t
                p.save()
                p.setOpacity(t)
                p.translate(w * 0.5, h * 0.5)
                p.scale(s_new, s_new)
                p.translate(-w * 0.5, -h * 0.5)
                p.drawPixmap(QPointF(0.0, 0.0), self.new_pm)
                p.restore()
        elif self.style_name == "fade":
            if not self.old_pm.isNull():
                p.setOpacity(max(0.0, 1.0 - t))
                p.drawPixmap(QPointF(0.0, 0.0), self.old_pm)
            if not self.new_pm.isNull():
                p.setOpacity(t)
                p.drawPixmap(QPointF(0.0, 0.0), self.new_pm)
        else:
            # Default: slide + subtle scale + soft fade
            dx_shift = 56.0 * self.direction
            if not self.old_pm.isNull():
                p.setOpacity(max(0.0, 1.0 - t * 1.2))
                p.drawPixmap(QPointF(-dx_shift * 0.45 * t, 0.0), self.old_pm)
            if not self.new_pm.isNull():
                p.setOpacity(t)
                p.drawPixmap(QPointF(dx_shift * (1.0 - t), 0.0), self.new_pm)

        # Subtelna świetlna linia postępu u góry strony podczas przejścia
        line_alpha = int(170 * math.sin(t * math.pi))
        if line_alpha > 4:
            lg = QLinearGradient(0, 0, w, 0)
            c0 = QColor(self.accent_color); c0.setAlpha(0)
            c1 = QColor(self.accent_color); c1.setAlpha(line_alpha)
            lg.setColorAt(0.0, c0)
            lg.setColorAt(max(0.05, min(0.95, t)), c1)
            lg.setColorAt(1.0, c0)
            p.setOpacity(1.0)
            p.fillRect(QRectF(0, 0, w, 2.5), lg)
        p.end()


class AnimatedStackedWidget(QStackedWidget):
    """QStackedWidget z płynnymi animacjami przejść bez artefaktów QGraphicsOpacityEffect."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._overlay = _TransitionOverlay(self)
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(250)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._on_anim_value)
        self._anim.finished.connect(self._on_anim_finished)
        self._hidden_widget: QWidget | None = None
        self.animations_enabled = True
        self.transition_style = "slide"
        self.accent_color = QColor("#8b5cf6")

    def resizeEvent(self, event: Any) -> None:
        super().resizeEvent(event)
        self._overlay.setGeometry(self.rect())

    def set_animated_index(self, new_idx: int, style_override: str | None = None) -> None:
        if new_idx < 0 or new_idx >= self.count():
            return
        old_idx = self.currentIndex()
        if old_idx == new_idx:
            return
        if not self.animations_enabled or not self.isVisible() or self.width() <= 0 or self.height() <= 0:
            self._finish_immediately()
            super().setCurrentIndex(new_idx)
            return

        # Jeśli poprzednia animacja trwa, weź jej bieżący wygląd i przywróć ukryty widget
        if self._anim.state() == QVariantAnimation.State.Running:
            old_pm = self._overlay.grab()
            self._anim.stop()
            if self._hidden_widget is not None:
                self._hidden_widget.show()
                self._hidden_widget = None
        else:
            old_pm = self.grab()

        self._overlay.hide()
        super().setCurrentIndex(new_idx)
        new_w = self.widget(new_idx)
        if new_w is not None:
            new_w.setGeometry(self.rect())
            if new_w.layout() is not None:
                new_w.layout().activate()
            new_w.show()
        new_pm = self.grab()

        # Ukryj aktywny widget na czas animacji — zero podwójnego obrazu (ghostingu)!
        if new_w is not None:
            new_w.hide()
            self._hidden_widget = new_w

        self._overlay.old_pm = old_pm
        self._overlay.new_pm = new_pm
        self._overlay.direction = 1 if new_idx > old_idx else -1
        self._overlay.style_name = style_override or self.transition_style
        self._overlay.accent_color = QColor(self.accent_color)
        self._overlay.progress = 0.0
        self._overlay.setGeometry(self.rect())
        self._overlay.raise_()
        self._overlay.show()
        self._anim.start()

    def _on_anim_value(self, value: Any) -> None:
        self._overlay.progress = float(value)
        self._overlay.update()

    def _on_anim_finished(self) -> None:
        if self._hidden_widget is not None:
            self._hidden_widget.show()
            self._hidden_widget = None
        self._overlay.hide()
        self._overlay.old_pm = QPixmap()
        self._overlay.new_pm = QPixmap()

    def _finish_immediately(self) -> None:
        if self._anim.state() == QVariantAnimation.State.Running:
            self._anim.stop()
        self._on_anim_finished()


class NavIndicator(QWidget):
    """Płynnie przesuwający się świecący wskaźnik aktywnej opcji w panelu bocznym."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.color1 = QColor("#8b5cf6")
        self.color2 = QColor("#ec4899")
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(240)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(lambda v: self.move(int(self.x()), int(v)))
        self.setFixedSize(4, 24)

    def move_to_button(self, btn: QPushButton, animate: bool = True) -> None:
        target_y = btn.y() + (btn.height() - self.height()) // 2
        target_x = btn.x() + 2
        if not animate or not self.isVisible():
            self._anim.stop()
            self.move(target_x, target_y)
            self.raise_()
            self.show()
            return
        self.move(target_x, self.y())
        self._anim.stop()
        self._anim.setStartValue(float(self.y()))
        self._anim.setEndValue(float(target_y))
        self.raise_()
        self.show()
        self._anim.start()

    def set_colors(self, c1: str, c2: str) -> None:
        self.color1 = QColor(c1)
        self.color2 = QColor(c2)
        self.update()

    def paintEvent(self, _event: Any) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0.0, self.color1)
        grad.setColorAt(1.0, self.color2)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(grad)
        p.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 2, 2)


class AnimatedTopTitle(QWidget):
    """Nagłówek górnego paska z płynnym przejściem (fade + slide) przy zmianie strony."""

    def __init__(self, title: str, sub: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._old_title = ""
        self._old_sub = ""
        self._title = title
        self._sub = sub
        self._progress = 1.0
        self._direction = 1
        self._text_color = QColor("#f5f3ff")
        self._muted_color = QColor("#948ab8")
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(220)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._on_tick)
        self.setMinimumSize(320, 44)

    def set_theme_colors(self, text_col: str, muted_col: str) -> None:
        self._text_color = QColor(text_col)
        self._muted_color = QColor(muted_col)
        self.update()

    def set_text(self, title: str, sub: str, direction: int = 1, animate: bool = True) -> None:
        if title == self._title and sub == self._sub:
            return
        self._old_title = self._title
        self._old_sub = self._sub
        self._title = title
        self._sub = sub
        self._direction = direction
        if not animate or not self.isVisible():
            self._anim.stop()
            self._progress = 1.0
            self.update()
            return
        self._anim.stop()
        self._progress = 0.0
        self._anim.start()

    def _on_tick(self, value: Any) -> None:
        self._progress = float(value)
        self.update()

    def paintEvent(self, _event: Any) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setClipRect(self.rect())
        t = self._progress
        w = float(self.width())
        dy = 10.0 * self._direction

        f_title = QFont(self.font())
        f_title.setPointSize(13)
        f_title.setBold(True)
        f_sub = QFont(self.font())
        f_sub.setPointSize(8)

        if t < 1.0 and self._old_title:
            p.setOpacity(max(0.0, 1.0 - t * 1.4))
            y_off = -dy * t
            p.setFont(f_title)
            p.setPen(self._text_color)
            p.drawText(QRectF(0, 3 + y_off, w, 22), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._old_title)
            p.setFont(f_sub)
            p.setPen(self._muted_color)
            p.drawText(QRectF(0, 24 + y_off, w, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._old_sub)

        p.setOpacity(t)
        y_in = dy * (1.0 - t)
        fm_sub = QFont(f_sub)
        p.setFont(fm_sub)
        elided_sub = p.fontMetrics().elidedText(self._sub, Qt.TextElideMode.ElideRight, max(40, int(w - 8)))
        p.setFont(f_title)
        p.setPen(self._text_color)
        p.drawText(QRectF(0, 3 + y_in, w, 22), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._title)
        p.setFont(f_sub)
        p.setPen(self._muted_color)
        p.drawText(QRectF(0, 24 + y_in, w, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, elided_sub)


INTRO_STYLES: list[tuple[str, str]] = [
    ("aurora", "Zorza + Logo (Kinowe)"),
    ("warp", "Portal Warp"),
    ("minimal", "Minimalistyczne"),
    ("off", "Wyłączone"),
]


class SplashIntroOverlay(QWidget):
    """Pełnoekranowa nakładka animacji startowej ProximV Launcher (działa identycznie na Linux/Win/macOS)."""

    finished = Signal()

    def __init__(self, parent: QWidget, theme_key: str = "aurora", style_name: str = "aurora") -> None:
        super().__init__(parent)
        self._theme_key = theme_key if theme_key in THEMES else "aurora"
        self._style = style_name if style_name in ("aurora", "warp", "minimal") else "aurora"
        self._progress = 0.0
        self._logo_renderer = QSvgRenderer(str(ICON_PATH)) if ICON_PATH.exists() else None
        self._logo_pm: QPixmap | None = None
        if self._logo_renderer and self._logo_renderer.isValid():
            pm = QPixmap(240, 240)
            pm.fill(Qt.GlobalColor.transparent)
            pt = QPainter(pm)
            pt.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self._logo_renderer.render(pt)
            pt.end()
            pm.setDevicePixelRatio(2.0)
            self._logo_pm = pm

        rng = random.Random(2026)
        self._particles = [
            (
                rng.uniform(0.0, math.tau),
                rng.uniform(0.28, 1.0),
                rng.uniform(1.4, 3.6),
                rng.uniform(0.35, 1.0),
                rng.randint(0, 1),
            )
            for _ in range(72)
        ]

        self._boot_steps = [
            "Inicjalizacja silnika ProximV...",
            "Ładowanie profili i kont offline...",
            "Sprawdzanie Javy i zasobów...",
            "Gotowy do gry!",
        ]

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        duration = 1650 if self._style == "aurora" else (1500 if self._style == "warp" else 880)
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(duration)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.Linear)
        self._anim.valueChanged.connect(self._on_step)
        self._anim.finished.connect(self._finish)

    @staticmethod
    def _ease_out_cubic(x: float) -> float:
        x = max(0.0, min(1.0, x))
        return 1.0 - (1.0 - x) ** 3

    @staticmethod
    def _ease_out_back(x: float) -> float:
        x = max(0.0, min(1.0, x))
        c1 = 1.70158
        c3 = c1 + 1.0
        return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)

    @staticmethod
    def _ease_in_out(x: float) -> float:
        x = max(0.0, min(1.0, x))
        return x * x * (3.0 - 2.0 * x)

    def start(self) -> None:
        if self.parentWidget() is not None:
            self.setGeometry(self.parentWidget().rect())
        self._progress = 0.0
        self.raise_()
        self.show()
        self.setFocus()
        self._anim.stop()
        self._anim.start()

    def set_progress_preview(self, value: float) -> None:
        """Pomocnik do podglądu pojedynczej klatki w testach."""
        self._progress = max(0.0, min(1.0, float(value)))
        self.update()

    def _on_step(self, value: Any) -> None:
        self._progress = float(value)
        if self.parentWidget() is not None and self.size() != self.parentWidget().size():
            self.setGeometry(self.parentWidget().rect())
        self.update()

    def _finish(self) -> None:
        self.hide()
        self.finished.emit()
        self.deleteLater()

    def skip(self) -> None:
        if self._anim.state() == QVariantAnimation.State.Running:
            self._anim.stop()
        self._finish()

    def mousePressEvent(self, _event: Any) -> None:
        self.skip()

    def keyPressEvent(self, event: Any) -> None:
        if event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Space, Qt.Key.Key_Return):
            self.skip()
            return
        super().keyPressEvent(event)

    def paintEvent(self, _event: Any) -> None:
        w, h = float(self.width()), float(self.height())
        if w <= 1 or h <= 1:
            return
        t_cfg = THEMES.get(self._theme_key, THEMES["aurora"])
        bg = QColor(t_cfg["bg"])
        accent = QColor(t_cfg["accent"])
        accent2 = QColor(t_cfg["accent2"])
        accent_hi = QColor(t_cfg["accent_hover"])
        accent_txt = QColor(t_cfg["accent_text"])
        u = self._progress
        cx, cy = w * 0.5, h * 0.45

        # Faza wyjścia (ostatnie 22%)
        exit_p = self._ease_in_out((u - 0.78) / 0.22) if u > 0.78 else 0.0
        curtain_alpha = max(0.0, 1.0 - exit_p)
        zoom_out = 1.0 + 0.07 * exit_p

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        p.setOpacity(curtain_alpha)

        # Głębokie tło z pulsującą zorzą
        bg_grad = QRadialGradient(QPointF(cx, cy), max(w, h) * (0.68 + 0.14 * u))
        c_mid = QColor(t_cfg["hero2"])
        c_mid.setAlpha(255)
        bg_grad.setColorAt(0.0, c_mid)
        bg_grad.setColorAt(0.55, bg)
        bg_grad.setColorAt(1.0, bg.darker(125))
        p.fillRect(self.rect(), bg_grad)

        p.save()
        p.translate(cx, cy)
        p.scale(zoom_out, zoom_out)
        p.translate(-cx, -cy)

        # Styl: ZORZA lub WARP
        if self._style == "aurora":
            # Płynące świetliste wstęgi
            wave = math.sin(u * math.pi * 1.4)
            rib = QPainterPath()
            rib.moveTo(-40, cy + 160)
            rib.cubicTo(w * 0.25, cy - 170 * wave, w * 0.72, cy + 190 * wave, w + 40, cy - 90)
            rib.lineTo(w + 40, h + 40); rib.lineTo(-40, h + 40); rib.closeSubpath()
            rg = QLinearGradient(0, cy - 180, w, cy + 200)
            rg.setColorAt(0.0, QColor(accent.red(), accent.green(), accent.blue(), 44))
            rg.setColorAt(0.5, QColor(accent2.red(), accent2.green(), accent2.blue(), 38))
            rg.setColorAt(1.0, QColor(accent.red(), accent.green(), accent.blue(), 18))
            p.fillPath(rib, rg)

            # Expanding concentric shockwave rings
            for ri in range(3):
                rp = self._ease_out_cubic(u * 1.25 - ri * 0.14)
                if 0.0 < rp < 1.0:
                    rad = 60.0 + rp * (min(w, h) * 0.56)
                    alpha = int((1.0 - rp) * 110)
                    col = accent if ri % 2 == 0 else accent2
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.setPen(QPen(QColor(col.red(), col.green(), col.blue(), alpha), 2.0 - rp * 1.1))
                    p.drawEllipse(QPointF(cx, cy), rad, rad)

            # Floating orbital sparks
            p.setPen(Qt.PenStyle.NoPen)
            for ang, dist_f, rad_s, spd, kind in self._particles:
                theta = ang + u * (1.8 * spd)
                radius_p = (90.0 + dist_f * min(w, h) * 0.44) * (0.55 + 0.45 * self._ease_out_cubic(u * 1.3))
                px = cx + math.cos(theta) * radius_p * 1.28
                py = cy + math.sin(theta) * radius_p * 0.62
                tw = max(0.08, (0.45 + 0.55 * math.sin(u * 10.0 + ang * 3.0))) * min(1.0, u * 4.0)
                col = accent_hi if kind == 0 else accent2
                p.setBrush(QColor(col.red(), col.green(), col.blue(), min(255, int(185 * tw))))
                p.drawEllipse(QPointF(px, py), rad_s, rad_s)

        elif self._style == "warp":
            # Radial warp speed lines rushing outward from portal center
            warp_p = self._ease_out_cubic(min(1.0, u * 1.15))
            for ang, dist_f, rad_s, spd, kind in self._particles:
                r0 = (26.0 + dist_f * 90.0) + warp_p * (min(w, h) * 0.62 * spd)
                r1 = r0 + 28.0 + 70.0 * warp_p * spd
                x0, y0 = cx + math.cos(ang) * r0, cy + math.sin(ang) * r0
                x1, y1 = cx + math.cos(ang) * r1, cy + math.sin(ang) * r1
                col = accent_hi if kind == 0 else accent2
                alpha = int(min(1.0, u * 3.5) * (1.0 - max(0.0, (u - 0.65) / 0.35)) * 185)
                p.setPen(QPen(QColor(col.red(), col.green(), col.blue(), alpha), max(1.0, rad_s * 0.72), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(QPointF(x0, y0), QPointF(x1, y1))

            # Portal core ring
            pr = 76.0 + 18.0 * math.sin(u * math.pi) + (exit_p * 260.0)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(accent_hi, 3.2))
            p.drawEllipse(QPointF(cx, cy), pr, pr)
            p.setPen(QPen(accent2, 1.8))
            p.drawEllipse(QPointF(cx, cy), pr * 1.16, pr * 1.16)

        # Central glowing orb behind logo
        logo_in = self._ease_out_back(min(1.0, u / 0.38)) if self._style != "minimal" else self._ease_out_cubic(min(1.0, u / 0.32))
        logo_alpha = min(1.0, u / 0.22)
        orb_r = 128.0 * (0.8 + 0.2 * math.sin(u * math.pi))
        orb = QRadialGradient(QPointF(cx, cy - 18), orb_r)
        oc1 = QColor(accent); oc1.setAlpha(int(145 * logo_alpha))
        oc2 = QColor(accent2); oc2.setAlpha(int(58 * logo_alpha))
        oc0 = QColor(accent); oc0.setAlpha(0)
        orb.setColorAt(0.0, oc1)
        orb.setColorAt(0.45, oc2)
        orb.setColorAt(1.0, oc0)
        p.setBrush(orb); p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(cx, cy - 18), orb_r, orb_r)

        # Rotating orbital energy arcs around the emblem
        if self._style != "minimal":
            p.save()
            p.translate(cx, cy - 18)
            p.rotate(u * 210.0)
            arc_r = 74.0 * max(0.25, min(1.08, logo_in))
            arc_rect = QRectF(-arc_r, -arc_r, arc_r * 2, arc_r * 2)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor(accent_hi.red(), accent_hi.green(), accent_hi.blue(), int(220 * logo_alpha)), 2.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(arc_rect, 20 * 16, 110 * 16)
            p.setPen(QPen(QColor(accent2.red(), accent2.green(), accent2.blue(), int(200 * logo_alpha)), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(arc_rect, 200 * 16, 95 * 16)
            p.restore()

            p.save()
            p.translate(cx, cy - 18)
            p.rotate(-u * 145.0)
            arc2_r = 88.0 * max(0.25, min(1.1, logo_in))
            arc2_rect = QRectF(-arc2_r, -arc2_r, arc2_r * 2, arc2_r * 2)
            p.setPen(QPen(QColor(255, 255, 255, int(75 * logo_alpha)), 1.2, Qt.PenStyle.DashLine))
            p.drawEllipse(arc2_rect)
            p.restore()

        # Glass medallion + custom ProximV orbital P logo
        badge_r = 56.0 * max(0.15, logo_in)
        badge_rect = QRectF(cx - badge_r, (cy - 18) - badge_r, badge_r * 2, badge_r * 2)
        bg_med = QLinearGradient(badge_rect.topLeft(), badge_rect.bottomRight())
        bg_med.setColorAt(0.0, QColor(28, 22, 52, int(235 * logo_alpha)))
        bg_med.setColorAt(1.0, QColor(10, 8, 20, int(245 * logo_alpha)))
        p.setBrush(bg_med)
        p.setPen(QPen(QColor(accent_hi.red(), accent_hi.green(), accent_hi.blue(), int(210 * logo_alpha)), 1.8))
        p.drawRoundedRect(badge_rect, badge_r * 0.42, badge_r * 0.42)

        if self._logo_pm is not None:
            icon_sz = 76.0 * max(0.15, logo_in)
            icon_r = QRectF(cx - icon_sz * 0.5, (cy - 18) - icon_sz * 0.5, icon_sz, icon_sz)
            p.save()
            p.setOpacity(curtain_alpha * logo_alpha)
            p.drawPixmap(icon_r.toRect(), self._logo_pm)
            p.restore()

        # Kinetic wordmark: "ProximV"
        text_p = self._ease_out_cubic(max(0.0, (u - 0.16) / 0.34))
        if text_p > 0.01:
            y_slide = (1.0 - text_p) * 20.0
            p.save()
            p.setOpacity(curtain_alpha * text_p)
            fw = QFont(self.font())
            fw.setPointSize(38)
            fw.setBold(True)
            fw.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.5 + (1.0 - text_p) * 10.0)
            p.setFont(fw)
            w_rect = QRectF(cx - 260, cy + 56 + y_slide, 520, 56)
            p.setPen(QColor(0, 0, 0, 150))
            p.drawText(w_rect.translated(0, 3), Qt.AlignmentFlag.AlignCenter, "ProximV")
            wg = QLinearGradient(cx - 120, cy + 56, cx + 120, cy + 112)
            wg.setColorAt(0.0, QColor("#ffffff"))
            wg.setColorAt(0.58, accent_txt)
            wg.setColorAt(1.0, accent2.lighter(128))
            p.setPen(QPen(wg, 0))
            p.drawText(w_rect, Qt.AlignmentFlag.AlignCenter, "ProximV")

            # Subtitle
            sub_p = self._ease_out_cubic(max(0.0, (u - 0.30) / 0.30))
            p.setOpacity(curtain_alpha * sub_p)
            fs = QFont(self.font())
            fs.setPointSize(9)
            fs.setBold(True)
            fs.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 3.2)
            p.setFont(fs)
            p.setPen(accent_txt)
            p.drawText(
                QRectF(cx - 260, cy + 109 + (1.0 - sub_p) * 10.0, 520, 22),
                Qt.AlignmentFlag.AlignCenter,
                f"LAUNCHER  v{core.LAUNCHER_VERSION}  •  BY {core.LAUNCHER_CREATOR.upper()}",
            )
            p.restore()

        # Sleek neon progress bar + dynamic boot step
        bar_p = self._ease_out_cubic(min(1.0, u / 0.80))
        bar_w = min(320.0, w * 0.42)
        bar_x = cx - bar_w * 0.5
        bar_y = cy + 154.0
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 26))
        p.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, 5.0), 2.5, 2.5)
        fill_w = max(8.0, bar_w * bar_p)
        pg = QLinearGradient(bar_x, 0, bar_x + bar_w, 0)
        pg.setColorAt(0.0, accent)
        pg.setColorAt(0.55, accent_hi)
        pg.setColorAt(1.0, accent2)
        p.setBrush(pg)
        p.drawRoundedRect(QRectF(bar_x, bar_y, fill_w, 5.0), 2.5, 2.5)
        # Moving head spark on bar
        p.setBrush(QColor(255, 255, 255, 220))
        p.drawEllipse(QPointF(bar_x + fill_w, bar_y + 2.5), 4.0, 4.0)

        step_u = min(0.999, max(0.0, u / 0.78))
        step_idx = min(len(self._boot_steps) - 1, int(step_u * len(self._boot_steps)))
        fl = QFont(self.font())
        fl.setPointSize(9)
        p.setFont(fl)
        p.setPen(QColor(t_cfg["muted"]))
        p.drawText(QRectF(cx - 200, bar_y + 12, 400, 20), Qt.AlignmentFlag.AlignCenter, self._boot_steps[step_idx])

        # Skip hint in bottom corner
        fh = QFont(self.font())
        fh.setPointSize(8)
        p.setFont(fh)
        p.setPen(QColor(255, 255, 255, 78))
        p.drawText(QRectF(0, h - 32, w, 20), Qt.AlignmentFlag.AlignCenter, "Kliknij lub naciśnij Esc, aby pominąć")

        p.restore()


def attach_tab_animation(tabs: QTabWidget, enabled_fn: Any, accent_fn: Any, backdrop_fn: Any = None) -> None:
    """Dodaje płynne przenikanie + slajd dla podzakładek QTabWidget."""
    overlay = _TransitionOverlay(tabs)
    anim = QVariantAnimation(tabs)
    anim.setDuration(200)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    state = {"prev": tabs.currentIndex()}

    def on_val(v: Any) -> None:
        overlay.progress = float(v)
        overlay.update()

    def on_done() -> None:
        overlay.hide()
        overlay.old_pm = QPixmap()
        overlay.new_pm = QPixmap()

    anim.valueChanged.connect(on_val)
    anim.finished.connect(on_done)

    def on_change(new_idx: int) -> None:
        old_idx = state["prev"]
        state["prev"] = new_idx
        if old_idx == new_idx or not enabled_fn() or not tabs.isVisible():
            return
        bar_h = tabs.tabBar().height() + 4
        pane_rect = tabs.rect().adjusted(2, bar_h, -2, -2)
        if pane_rect.width() <= 0 or pane_rect.height() <= 0:
            return
        w_new = tabs.widget(new_idx)
        if w_new is None:
            return
        anim.stop()
        overlay.hide()
        overlay.setGeometry(pane_rect)
        overlay.backdrop_color = QColor(backdrop_fn()) if backdrop_fn else None
        overlay.old_pm = QPixmap()
        overlay.new_pm = w_new.grab()
        overlay.direction = 1 if new_idx > old_idx else -1
        overlay.style_name = "slide"
        overlay.accent_color = QColor(accent_fn())
        overlay.progress = 0.0
        overlay.raise_()
        overlay.show()
        anim.start()

    tabs.currentChanged.connect(on_change)


class SidebarPanel(QWidget):
    """Lewy panel boczny z miękkim pionowym gradientem i poświatą motywu."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._theme_key = "aurora"

    def set_theme(self, theme_key: str) -> None:
        self._theme_key = theme_key if theme_key in THEMES else "aurora"
        self.update()

    def paintEvent(self, _event: Any) -> None:
        t = THEMES.get(self._theme_key, THEMES["aurora"])
        w, h = float(self.width()), float(self.height())
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        grad = QLinearGradient(0, 0, 0, h)
        grad.setColorAt(0.0, QColor(t["sidebar"]).lighter(118))
        grad.setColorAt(0.45, QColor(t["sidebar"]))
        grad.setColorAt(1.0, QColor(t["bg"]))
        p.fillRect(self.rect(), grad)

        glow = QRadialGradient(QPointF(w * 0.2, 26), w * 1.15)
        c1 = QColor(t["accent"]); c1.setAlpha(44)
        c0 = QColor(t["accent"]); c0.setAlpha(0)
        glow.setColorAt(0.0, c1)
        glow.setColorAt(1.0, c0)
        p.fillRect(self.rect(), glow)

        # Subtelna świetlista linia przy prawej krawędzi
        edge = QLinearGradient(0, 0, 0, h)
        e0 = QColor(t["accent"]); e0.setAlpha(18)
        e1 = QColor(t["accent"]); e1.setAlpha(95)
        e2 = QColor(t["accent2"]); e2.setAlpha(28)
        edge.setColorAt(0.0, e0)
        edge.setColorAt(0.28, e1)
        edge.setColorAt(1.0, e2)
        p.setPen(QPen(edge, 1.0))
        p.drawLine(QPointF(w - 0.5, 0), QPointF(w - 0.5, h))


class AmbientStage(QWidget):
    """Tło głównej części aplikacji z wielowarstwową oddychającą zorzą ambient i subtelną siatką."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._theme_key = "aurora"
        self._glow_pct = 100
        self._phase = 0.0

    def set_theme(self, theme_key: str) -> None:
        self._theme_key = theme_key if theme_key in THEMES else "aurora"
        self.update()

    def set_glow_intensity(self, pct: int) -> None:
        self._glow_pct = max(30, min(160, int(pct)))
        self.update()

    def tick(self) -> None:
        self._phase += 0.032
        self.update()

    def paintEvent(self, _event: Any) -> None:
        t = THEMES.get(self._theme_key, THEMES["aurora"])
        w, h = float(self.width()), float(self.height())
        scale = self._glow_pct / 100.0
        ph = self._phase
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.fillRect(self.rect(), QColor(t["bg"]))

        # Główna poświata z prawego górnego rogu (delikatny dryf)
        g1 = QRadialGradient(
            QPointF(w * (0.82 + 0.04 * math.sin(ph)), h * (0.10 + 0.03 * math.cos(ph * 0.8))),
            max(w, h) * 0.64,
        )
        c1 = QColor(t["accent"]); c1.setAlpha(min(220, int(78 * scale)))
        c1_out = QColor(t["accent"]); c1_out.setAlpha(0)
        g1.setColorAt(0.0, c1)
        g1.setColorAt(1.0, c1_out)
        p.fillRect(self.rect(), g1)

        # Druga miękka poświata z lewego dołu
        g2 = QRadialGradient(
            QPointF(w * (0.12 + 0.04 * math.cos(ph * 0.7)), h * (0.90 + 0.03 * math.sin(ph * 0.9))),
            max(w, h) * 0.54,
        )
        c2 = QColor(t["accent2"]); c2.setAlpha(min(200, int(58 * scale)))
        c2_out = QColor(t["accent2"]); c2_out.setAlpha(0)
        g2.setColorAt(0.0, c2)
        g2.setColorAt(1.0, c2_out)
        p.fillRect(self.rect(), g2)

        # Trzecia subtelna poświata w centrum dla głębi szklanych kart
        g3 = QRadialGradient(QPointF(w * 0.45, h * 0.56), max(w, h) * 0.44)
        c3 = QColor(t["accent_hover"]); c3.setAlpha(min(150, int(26 * scale)))
        c3_out = QColor(t["accent_hover"]); c3_out.setAlpha(0)
        g3.setColorAt(0.0, c3)
        g3.setColorAt(1.0, c3_out)
        p.fillRect(self.rect(), g3)

        # Delikatna siatka kropek
        dot_c = QColor(255, 255, 255, 13)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(dot_c)
        step = 28
        for y in range(18, int(h), step):
            for x in range(18, int(w), step):
                p.drawEllipse(x, y, 1, 1)


def render_pixel_avatar(p: QPainter, rect: QRectF, name: str, radius: float = 8.0) -> None:
    digest = hashlib.sha256((name.strip() or "Steve").lower().encode("utf-8")).digest()
    hue = (digest[0] * 360) // 256
    bg = QColor.fromHsv(hue, 130, 52)
    fg = QColor.fromHsv((hue + 38) % 360, 175, 232)
    fg2 = QColor.fromHsv((hue + 145) % 360, 135, 205)
    p.save()
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    p.setClipPath(path)
    p.fillRect(rect, bg)
    cw = rect.width() / 8.0
    ch = rect.height() / 8.0
    for y in range(8):
        for x in range(4):
            bit_idx = y * 4 + x
            if (digest[(bit_idx // 8) + 1] >> (bit_idx % 8)) & 1:
                col = fg2 if (y >= 5 and x in (1, 2)) else fg
                p.fillRect(QRectF(rect.x() + x * cw, rect.y() + y * ch, cw + 0.5, ch + 0.5), col)
                p.fillRect(QRectF(rect.x() + (7 - x) * cw, rect.y() + y * ch, cw + 0.5, ch + 0.5), col)
    p.setClipping(False)
    p.setPen(QPen(QColor(255, 255, 255, 48), 1))
    p.drawRoundedRect(rect.adjusted(0.5, 0.5, -0.5, -0.5), radius, radius)
    p.restore()


class PixelAvatar(QWidget):
    def __init__(self, size: int = 36, radius: float = 9.0, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._name = "Steve"
        self._radius = radius
        self.setFixedSize(size, size)

    def set_username(self, name: str) -> None:
        self._name = name.strip() or "Steve"
        self.update()

    def paintEvent(self, _event: Any) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        render_pixel_avatar(p, QRectF(0, 0, self.width(), self.height()), self._name, self._radius)


class StatCard(QWidget):
    """Szklana karta statystyk z ikoną SVG, poświatą i opcjonalnym paskiem postępu."""

    def __init__(self, icon_name: str, title: str, value: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._icon_name = icon_name
        self._theme_key = "aurora"
        self._glass = True
        self._meter_ratio: float | None = None
        self.setMinimumHeight(74)
        self.setMaximumHeight(82)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(12)

        self.icon_lbl = QLabel()
        self.icon_lbl.setFixedSize(40, 40)
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.icon_lbl)

        vbox = QVBoxLayout()
        vbox.setSpacing(2)
        self.title_lbl = QLabel(title)
        self.title_lbl.setObjectName("sectionTitle")
        self.value_lbl = QLabel(value)
        self.value_lbl.setObjectName("statValue")
        vbox.addWidget(self.title_lbl)
        vbox.addWidget(self.value_lbl)
        vbox.addStretch()
        layout.addLayout(vbox, 1)

        self.set_theme("aurora")

    def set_value(self, text: str) -> None:
        self.value_lbl.setText(text)

    def set_meter(self, ratio: float | None) -> None:
        self._meter_ratio = None if ratio is None else max(0.0, min(1.0, float(ratio)))
        self.update()

    def set_theme(self, theme_key: str, glass: bool = True) -> None:
        self._theme_key = theme_key if theme_key in THEMES else "aurora"
        self._glass = glass
        t = THEMES[self._theme_key]
        self.icon_lbl.setPixmap(make_svg_pixmap(self._icon_name, t["accent_text"], 20))
        self.icon_lbl.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {_hex_rgba(t['accent'], 0.28)}, stop:1 {_hex_rgba(t['accent2'], 0.16)});"
            f"border: 1px solid {_hex_rgba(t['accent'], 0.65)}; border-radius: 12px;"
        )
        self.update()

    def paintEvent(self, _event: Any) -> None:
        t = THEMES.get(self._theme_key, THEMES["aurora"])
        w, h = float(self.width()), float(self.height())
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        path = QPainterPath()
        path.addRoundedRect(QRectF(0.6, 0.6, w - 1.2, h - 1.2), 15, 15)

        bg = QLinearGradient(0, 0, 0, h)
        c_top = QColor(t["card_alt"]); c_top.setAlpha(204 if self._glass else 255)
        c_bot = QColor(t["card"]); c_bot.setAlpha(182 if self._glass else 255)
        bg.setColorAt(0.0, c_top)
        bg.setColorAt(1.0, c_bot)
        p.fillPath(path, bg)

        # Subtelna poświata z lewego górnego rogu
        p.save()
        p.setClipPath(path)
        rg = QRadialGradient(QPointF(24, 16), w * 0.55)
        ra = QColor(t["accent"]); ra.setAlpha(46)
        r0 = QColor(t["accent"]); r0.setAlpha(0)
        rg.setColorAt(0.0, ra)
        rg.setColorAt(1.0, r0)
        p.fillRect(self.rect(), rg)

        # Opcjonalny mini pasek wykorzystania (np. RAM)
        if self._meter_ratio is not None:
            bar_x, bar_y, bar_w, bar_h = 66.0, h - 12.0, max(40.0, w - 82.0), 4.0
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, 24))
            p.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 2, 2)
            fill_w = max(6.0, bar_w * self._meter_ratio)
            mg = QLinearGradient(bar_x, 0, bar_x + bar_w, 0)
            mg.setColorAt(0.0, QColor(t["accent"]))
            mg.setColorAt(1.0, QColor(t["accent2"]))
            p.setBrush(mg)
            p.drawRoundedRect(QRectF(bar_x, bar_y, fill_w, bar_h), 2, 2)
        p.restore()

        bc = QColor(t["border_hi"]); bc.setAlpha(155 if self._glass else 255)
        p.setPen(QPen(bc, 1.0))
        p.drawPath(path)

        # Świetlista linia akcentu u góry
        top_g = QLinearGradient(18, 0, w - 18, 0)
        c0 = QColor(t["accent"]); c0.setAlpha(0)
        c1 = QColor(t["accent_hover"]); c1.setAlpha(185)
        c2 = QColor(t["accent2"]); c2.setAlpha(0)
        top_g.setColorAt(0.0, c0)
        top_g.setColorAt(0.5, c1)
        top_g.setColorAt(1.0, c2)
        p.setPen(QPen(top_g, 1.5))
        p.drawLine(QPointF(22, 1.3), QPointF(w - 22, 1.3))


def draw_minecraft_skin(
    p: QPainter,
    cx: float,
    bottom_y: float,
    unit: float,
    username: str,
    theme_key: str,
    phase: float = 0.0,
    skin_path: Path | None = None,
) -> None:
    """Rysuje ostrą, stylizowaną postać Minecraft 3/4 na izometrycznym podeście."""
    p.save()
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    t = THEMES.get(theme_key, THEMES["aurora"])
    accent = QColor(t["accent"])
    accent2 = QColor(t["accent2"])
    bob = math.sin(phase * 1.1) * (unit * 0.38)
    arm_sway = math.sin(phase * 1.1) * (unit * 0.34)
    depth = unit * 2.35

    # Świetlisty izometryczny podest pod postacią
    ped_w = unit * 15.5
    ped_h = unit * 5.2
    ped_y = bottom_y + unit * 0.8
    # Poświata pod podestem + pionowy słup światła holograficznego
    beam = QLinearGradient(cx, ped_y - unit * 34.0, cx, ped_y)
    bm0 = QColor(accent); bm0.setAlpha(0)
    bm1 = QColor(accent2); bm1.setAlpha(28)
    bm2 = QColor(accent); bm2.setAlpha(68)
    beam.setColorAt(0.0, bm0)
    beam.setColorAt(0.55, bm1)
    beam.setColorAt(1.0, bm2)
    beam_path = QPainterPath()
    beam_path.moveTo(cx - ped_w * 0.68, ped_y - unit * 32.0)
    beam_path.lineTo(cx + ped_w * 0.68, ped_y - unit * 32.0)
    beam_path.lineTo(cx + ped_w * 0.92, ped_y)
    beam_path.lineTo(cx - ped_w * 0.92, ped_y)
    beam_path.closeSubpath()
    p.fillPath(beam_path, beam)

    glow = QRadialGradient(QPointF(cx, ped_y), unit * 18.0)
    gc = QColor(accent); gc.setAlpha(135)
    go = QColor(accent); go.setAlpha(0)
    glow.setColorAt(0.0, gc)
    glow.setColorAt(1.0, go)
    p.setBrush(glow)
    p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(QPointF(cx, ped_y), unit * 18.0, unit * 5.6)

    # Zewnętrzny pulsujący pierścień holograficzny
    ring_pulse = 0.7 + 0.3 * math.sin(phase * 1.3)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor(accent2.red(), accent2.green(), accent2.blue(), int(95 * ring_pulse)), 1.2))
    p.drawEllipse(QPointF(cx, ped_y + unit * 0.3), ped_w * 1.16, ped_h * 0.78)

    # Kształt diamentowego/szklanego podestu
    ped_top = QPainterPath()
    ped_top.moveTo(cx, ped_y - ped_h * 0.55)
    ped_top.lineTo(cx + ped_w, ped_y)
    ped_top.lineTo(cx, ped_y + ped_h * 0.65)
    ped_top.lineTo(cx - ped_w, ped_y)
    ped_top.closeSubpath()

    ped_left = QPainterPath()
    ped_left.moveTo(cx - ped_w, ped_y)
    ped_left.lineTo(cx, ped_y + ped_h * 0.65)
    ped_left.lineTo(cx, ped_y + ped_h * 0.65 + unit * 1.5)
    ped_left.lineTo(cx - ped_w, ped_y + unit * 1.5)
    ped_left.closeSubpath()

    ped_right = QPainterPath()
    ped_right.moveTo(cx + ped_w, ped_y)
    ped_right.lineTo(cx, ped_y + ped_h * 0.65)
    ped_right.lineTo(cx, ped_y + ped_h * 0.65 + unit * 1.5)
    ped_right.lineTo(cx + ped_w, ped_y + unit * 1.5)
    ped_right.closeSubpath()

    pg = QLinearGradient(cx - ped_w, ped_y, cx + ped_w, ped_y)
    pg.setColorAt(0.0, QColor(accent.red(), accent.green(), accent.blue(), 85))
    pg.setColorAt(1.0, QColor(accent2.red(), accent2.green(), accent2.blue(), 85))
    p.fillPath(ped_left, QColor(12, 10, 22, 220))
    p.fillPath(ped_right, QColor(6, 5, 14, 235))
    p.fillPath(ped_top, QColor(18, 16, 30, 210))
    p.fillPath(ped_top, pg)
    p.setPen(QPen(QColor(accent.lighter(130).red(), accent.lighter(130).green(), accent.lighter(130).blue(), 190), 1.3))
    p.drawPath(ped_top)

    # Cień kontaktowy stóp
    shadow_s = 1.0 - 0.08 * math.sin(phase * 1.1)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0, 155))
    p.drawEllipse(QPointF(cx + depth * 0.25, ped_y + unit * 0.05), unit * 8.2 * shadow_s, unit * 2.1 * shadow_s)

    top_y = bottom_y - unit * 31.6 + bob

    # Prawdziwy plik skina PNG (64x64 lub 64x32)
    img: QImage | None = None
    if skin_path and skin_path.exists():
        cand = QImage(str(skin_path))
        if not cand.isNull() and cand.width() >= 64 and cand.height() in (32, 64):
            img = cand

    if img is not None:
        is_modern = img.height() == 64

        def blit_part(src_rect: tuple[int, int, int, int], dst: QRectF, mirror_x: bool = False) -> None:
            sx, sy, sw, sh = src_rect
            sub = img.copy(sx, sy, sw, sh)
            if mirror_x:
                sub = sub.mirrored(True, False)
            p.drawImage(dst, sub)

        def draw_side_quad(src_rect: tuple[int, int, int, int], x: float, y: float, w: float, h: float, darken: int = 80) -> None:
            sx, sy, sw, sh = src_rect
            sub = img.copy(sx, sy, sw, sh)
            p.save()
            tr = QTransform(depth / max(w, 0.001), -depth * 0.45 / max(w, 0.001), 0.0, 1.0, x, y)
            p.setTransform(tr, True)
            p.drawImage(QRectF(0, 0, w, h), sub)
            p.fillRect(QRectF(0, 0, w, h), QColor(0, 0, 0, darken))
            p.restore()

        leg_y = top_y + unit * 20.0
        blit_part((4, 20, 4, 12), QRectF(cx - unit * 4.0, leg_y, unit * 4.0, unit * 12.0))
        if is_modern:
            blit_part((20, 52, 4, 12), QRectF(cx, leg_y, unit * 4.0, unit * 12.0))
            draw_side_quad((24, 52, 4, 12), cx + unit * 4.0, leg_y, unit * 4.0, unit * 12.0, 78)
            blit_part((4, 36, 4, 12), QRectF(cx - unit * 4.0, leg_y, unit * 4.0, unit * 12.0))
            blit_part((4, 52, 4, 12), QRectF(cx, leg_y, unit * 4.0, unit * 12.0))
        else:
            blit_part((4, 20, 4, 12), QRectF(cx, leg_y, unit * 4.0, unit * 12.0), mirror_x=True)
            draw_side_quad((0, 20, 4, 12), cx + unit * 4.0, leg_y, unit * 4.0, unit * 12.0, 78)

        body_y = top_y + unit * 8.0
        blit_part((20, 20, 8, 12), QRectF(cx - unit * 4.0, body_y, unit * 8.0, unit * 12.0))
        if is_modern:
            blit_part((20, 36, 8, 12), QRectF(cx - unit * 4.0, body_y, unit * 8.0, unit * 12.0))

        ra_y = body_y + arm_sway * 0.45
        la_y = body_y - arm_sway * 0.45
        blit_part((44, 20, 4, 12), QRectF(cx - unit * 8.0, ra_y, unit * 4.0, unit * 12.0))
        if is_modern:
            blit_part((44, 36, 4, 12), QRectF(cx - unit * 8.0, ra_y, unit * 4.0, unit * 12.0))
            blit_part((36, 52, 4, 12), QRectF(cx + unit * 4.0, la_y, unit * 4.0, unit * 12.0))
            draw_side_quad((40, 52, 4, 12), cx + unit * 8.0, la_y, unit * 4.0, unit * 12.0, 72)
            blit_part((52, 52, 4, 12), QRectF(cx + unit * 4.0, la_y, unit * 4.0, unit * 12.0))
        else:
            blit_part((44, 20, 4, 12), QRectF(cx + unit * 4.0, la_y, unit * 4.0, unit * 12.0), mirror_x=True)
            draw_side_quad((40, 20, 4, 12), cx + unit * 8.0, la_y, unit * 4.0, unit * 12.0, 72)

        hr = QRectF(cx - unit * 4.0, top_y, unit * 8.0, unit * 8.0)
        p.save()
        tr_top = QTransform(1.0, 0.0, -depth / (unit * 8.0), depth * 0.45 / (unit * 8.0), hr.left() + depth, hr.top() - depth * 0.45)
        p.setTransform(tr_top, True)
        p.drawImage(QRectF(0, 0, unit * 8.0, unit * 8.0), img.copy(8, 0, 8, 8))
        p.restore()
        blit_part((8, 8, 8, 8), hr)
        draw_side_quad((16, 8, 8, 8), hr.right(), hr.top(), unit * 8.0, unit * 8.0, 68)
        hat_r = hr.adjusted(-unit * 0.35, -unit * 0.35, unit * 0.35, unit * 0.35)
        blit_part((40, 8, 8, 8), hat_r)
        draw_side_quad((48, 8, 8, 8), hat_r.right(), hat_r.top(), hat_r.width(), hat_r.height(), 60)
    else:
        # Crisp, high-craft procedural Minecraft character matching the active theme
        digest = hashlib.sha256((username.strip() or "Steve").lower().encode("utf-8")).digest()
        skin = QColor("#ecc4a4")
        skin_shade = QColor("#d9ab89")
        skin_side = QColor("#b88968")
        hair_opts = ["#2f1d16", "#1d1824", "#4d2b1b", "#261d2e", "#6b3c21"]
        hair = QColor(hair_opts[digest[0] % len(hair_opts)])
        hair_hi = hair.lighter(132)
        hair_dark = hair.darker(145)

        jacket = QColor("#181c2b")
        jacket_side = QColor("#0d101b")
        jacket_top = QColor("#252c42")
        pants = QColor("#131824")
        pants_side = QColor("#090c14")
        shoes = QColor("#0a0d14")

        def draw_box(x: float, y: float, w: float, h: float, front: QColor, side_c: QColor, top_c: QColor | None = None, outline: bool = True) -> None:
            p.setPen(Qt.PenStyle.NoPen)
            p.fillRect(QRectF(x, y, w, h), front)
            side = QPainterPath()
            side.moveTo(x + w, y)
            side.lineTo(x + w + depth, y - depth * 0.45)
            side.lineTo(x + w + depth, y + h - depth * 0.45)
            side.lineTo(x + w, y + h)
            side.closeSubpath()
            p.fillPath(side, side_c)
            if top_c is not None:
                tp = QPainterPath()
                tp.moveTo(x, y)
                tp.lineTo(x + depth, y - depth * 0.45)
                tp.lineTo(x + w + depth, y - depth * 0.45)
                tp.lineTo(x + w, y)
                tp.closeSubpath()
                p.fillPath(tp, top_c)
            if outline:
                p.setPen(QPen(QColor(255, 255, 255, 26), 0.7))
                p.drawRect(QRectF(x, y, w, h))

        # Nogi + spodnie + nowoczesne buty z neonową podeszwą
        ly = top_y + unit * 20.0
        draw_box(cx - unit * 4.0, ly, unit * 3.9, unit * 9.8, pants, pants_side)
        draw_box(cx + unit * 0.1, ly, unit * 3.9, unit * 9.8, pants.darker(108), pants_side)
        # Pasek / ściągacz na kolanach
        p.fillRect(QRectF(cx - unit * 4.0, ly + unit * 8.9, unit * 3.9, unit * 0.8), QColor(255, 255, 255, 20))
        p.fillRect(QRectF(cx + unit * 0.1, ly + unit * 8.9, unit * 3.9, unit * 0.8), QColor(255, 255, 255, 16))
        # Sneakersy
        draw_box(cx - unit * 4.0, ly + unit * 9.8, unit * 3.9, unit * 2.2, shoes, QColor("#05070c"))
        draw_box(cx + unit * 0.1, ly + unit * 9.8, unit * 3.9, unit * 2.2, shoes, QColor("#05070c"))
        p.fillRect(QRectF(cx - unit * 4.0, ly + unit * 11.2, unit * 3.9, unit * 0.75), accent)
        p.fillRect(QRectF(cx + unit * 0.1, ly + unit * 11.2, unit * 3.9, unit * 0.75), accent2)

        # Tułów: ciemna bluza/kurtka techwear z neonowym gradientem i emblematem
        by = top_y + unit * 8.0
        draw_box(cx - unit * 4.0, by, unit * 8.0, unit * 12.0, jacket, jacket_side, jacket_top)
        # Gradientowy pas na klatce piersiowej
        chest_g = QLinearGradient(cx - unit * 4.0, by + unit * 4.2, cx + unit * 4.0, by + unit * 4.2)
        chest_g.setColorAt(0.0, accent)
        chest_g.setColorAt(1.0, accent2)
        p.fillRect(QRectF(cx - unit * 4.0, by + unit * 3.6, unit * 8.0, unit * 1.9), chest_g)
        # Kołnierz / zamek błyskawiczny
        p.fillRect(QRectF(cx - unit * 1.3, by, unit * 2.6, unit * 1.4), QColor("#2c344f"))
        p.fillRect(QRectF(cx - unit * 0.25, by + unit * 1.4, unit * 0.5, unit * 9.5), QColor(255, 255, 255, 38))
        # Ściągacz na dole
        p.fillRect(QRectF(cx - unit * 4.0, by + unit * 10.7, unit * 8.0, unit * 1.3), QColor("#0f131f"))
        # Sznurki bluzy
        p.fillRect(QRectF(cx - unit * 1.4, by + unit * 1.4, unit * 0.45, unit * 2.8), accent.lighter(135))
        p.fillRect(QRectF(cx + unit * 0.95, by + unit * 1.4, unit * 0.45, unit * 2.8), accent2.lighter(135))

        # Ręce z płynnym kołysaniem
        ra_y = by + arm_sway * 0.42
        la_y = by - arm_sway * 0.42
        draw_box(cx - unit * 8.0, ra_y, unit * 3.85, unit * 8.0, jacket.lighter(108), jacket_side, jacket_top)
        p.fillRect(QRectF(cx - unit * 8.0, ra_y + unit * 3.6, unit * 3.85, unit * 1.9), accent)
        p.fillRect(QRectF(cx - unit * 8.0, ra_y + unit * 7.2, unit * 3.85, unit * 0.8), accent2)
        draw_box(cx - unit * 8.0, ra_y + unit * 8.0, unit * 3.85, unit * 4.0, skin, skin_side)

        draw_box(cx + unit * 4.15, la_y, unit * 3.85, unit * 8.0, jacket, jacket_side, jacket_top)
        p.fillRect(QRectF(cx + unit * 4.15, la_y + unit * 3.6, unit * 3.85, unit * 1.9), accent2)
        p.fillRect(QRectF(cx + unit * 4.15, la_y + unit * 7.2, unit * 3.85, unit * 0.8), accent)
        draw_box(cx + unit * 4.15, la_y + unit * 8.0, unit * 3.85, unit * 4.0, skin, skin_side)

        # Głowa — bez zniekształcającego obrotu, ostra i czysta!
        hx, hy = cx - unit * 4.0, top_y
        draw_box(hx, hy, unit * 8.0, unit * 8.0, skin, skin_side, hair_hi)
        # Subtelne cieniowanie policzków / czoła
        p.fillRect(QRectF(hx, hy + unit * 2.1, unit * 8.0, unit * 0.7), skin_shade)
        # Włosy (nowoczesna fryzura z grzywką i warstwą)
        p.fillRect(QRectF(hx, hy, unit * 8.0, unit * 2.1), hair)
        p.fillRect(QRectF(hx + unit * 0.6, hy + unit * 0.5, unit * 2.5, unit * 0.7), hair_hi)
        p.fillRect(QRectF(hx, hy + unit * 2.0, unit * 1.35, unit * 1.65), hair)
        p.fillRect(QRectF(hx + unit * 1.35, hy + unit * 2.0, unit * 1.2, unit * 0.85), hair)
        p.fillRect(QRectF(hx + unit * 6.65, hy + unit * 2.0, unit * 1.35, unit * 1.85), hair)
        # Boczna ściana włosów
        hs = QPainterPath()
        hs.moveTo(hx + unit * 8.0, hy)
        hs.lineTo(hx + unit * 8.0 + depth, hy - depth * 0.45)
        hs.lineTo(hx + unit * 8.0 + depth, hy + unit * 4.5 - depth * 0.45)
        hs.lineTo(hx + unit * 8.0, hy + unit * 4.5)
        hs.closeSubpath()
        p.fillPath(hs, hair_dark)
        # Wyraziste oczy + błysk
        eye_col = accent.lighter(115)
        p.fillRect(QRectF(hx + unit * 1.0, hy + unit * 4.0, unit * 2.0, unit * 1.2), QColor("#ffffff"))
        p.fillRect(QRectF(hx + unit * 1.9, hy + unit * 4.0, unit * 1.1, unit * 1.2), eye_col)
        p.fillRect(QRectF(hx + unit * 2.0, hy + unit * 4.1, unit * 0.45, unit * 0.45), QColor("#ffffff"))

        p.fillRect(QRectF(hx + unit * 5.0, hy + unit * 4.0, unit * 2.0, unit * 1.2), QColor("#ffffff"))
        p.fillRect(QRectF(hx + unit * 5.0, hy + unit * 4.0, unit * 1.1, unit * 1.2), eye_col)
        p.fillRect(QRectF(hx + unit * 5.1, hy + unit * 4.1, unit * 0.45, unit * 0.45), QColor("#ffffff"))
        # Brwi
        p.fillRect(QRectF(hx + unit * 0.9, hy + unit * 3.35, unit * 2.2, unit * 0.45), hair_dark)
        p.fillRect(QRectF(hx + unit * 4.9, hy + unit * 3.35, unit * 2.2, unit * 0.45), hair_dark)
        # Delikatny nos i lekki uśmiech
        p.fillRect(QRectF(hx + unit * 3.2, hy + unit * 5.25, unit * 1.6, unit * 0.7), skin_shade)
        p.fillRect(QRectF(hx + unit * 2.9, hy + unit * 6.35, unit * 2.2, unit * 0.62), QColor("#7c4932"))

    p.restore()


class HeroBanner(QWidget):
    """Animowany baner główny v5.0 z postacią/skinem na izometrycznym podeście (środek po prawej)."""

    skin_clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(258)
        self.setMaximumHeight(292)
        self._profile_name = "Domyślny"
        self._version_text = "Minecraft 1.21.4"
        self._loader_badge = "VANILLA"
        self._status_badge = "GOTOWY"
        self._status_color = "#4ade80"
        self._username = "Steve"
        self._skin_path: Path | None = None
        self._subtitle = "Ostatnia gra: —"
        self._theme_key = "aurora"
        self._phase = 0.0
        self._skin_zone = QRectF()
        self._hover_skin = False
        self.setMouseTracking(True)
        rng = random.Random(42)
        self._stars = [
            (rng.random(), rng.random(), rng.uniform(0.9, 2.3), rng.randint(50, 170), rng.uniform(0.0, 6.28))
            for _ in range(48)
        ]

    def tick(self) -> None:
        self._phase += 0.055
        self.update()

    def set_state(
        self,
        profile_name: str,
        version_text: str,
        loader_badge: str,
        subtitle: str,
        username: str,
        theme_key: str,
        status_badge: str = "GOTOWY",
        status_color: str = "#4ade80",
        skin_path: Path | None = None,
    ) -> None:
        self._profile_name = profile_name
        self._version_text = version_text
        self._loader_badge = loader_badge.upper()
        self._subtitle = subtitle
        self._username = username
        self._skin_path = skin_path
        self._theme_key = theme_key if theme_key in THEMES else "aurora"
        self._status_badge = status_badge
        self._status_color = status_color
        self.update()

    def mouseMoveEvent(self, event: Any) -> None:
        pos = event.position()
        inside = self._skin_zone.contains(pos)
        if inside != self._hover_skin:
            self._hover_skin = inside
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor if inside else Qt.CursorShape.ArrowCursor))
            self.update()

    def mousePressEvent(self, event: Any) -> None:
        if self._skin_zone.contains(event.position()):
            self.skin_clicked.emit()

    def paintEvent(self, _event: Any) -> None:
        w, h = float(self.width()), float(self.height())
        t = THEMES.get(self._theme_key, THEMES["aurora"])
        accent = QColor(t["accent"])
        accent2 = QColor(t["accent2"])
        ph = self._phase

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, w, h), 20, 20)
        p.setClipPath(clip)

        # Główny głęboki gradient
        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0.0, QColor(t["hero1"]))
        grad.setColorAt(0.5, QColor(t["hero2"]))
        grad.setColorAt(1.0, QColor(t["hero3"]))
        p.fillRect(self.rect(), grad)

        # Oddychająca poświata za postacią
        pulse = 0.5 + 0.5 * math.sin(ph * 0.7)
        g1 = QRadialGradient(QPointF(w * 0.67, h * 0.48), max(w, h) * (0.42 + 0.04 * pulse))
        c1 = QColor(accent); c1.setAlpha(int(145 + 38 * pulse))
        c1_out = QColor(accent); c1_out.setAlpha(0)
        g1.setColorAt(0.0, c1)
        g1.setColorAt(1.0, c1_out)
        p.fillRect(self.rect(), g1)

        g2 = QRadialGradient(QPointF(w * 0.14, h * 0.88), max(w, h) * 0.40)
        c2 = QColor(accent2); c2.setAlpha(int(92 + 28 * (1.0 - pulse)))
        c2_out = QColor(accent2); c2_out.setAlpha(0)
        g2.setColorAt(0.0, c2)
        g2.setColorAt(1.0, c2_out)
        p.fillRect(self.rect(), g2)

        # Płynące wstęgi zorzy polarnej (bezier)
        ribbon1 = QPainterPath()
        ribbon1.moveTo(-20, h * 0.74)
        ribbon1.cubicTo(
            w * 0.24, h * (0.28 + 0.05 * math.sin(ph * 0.6)),
            w * 0.54, h * (0.86 - 0.05 * math.cos(ph * 0.55)),
            w + 20, h * 0.34,
        )
        ribbon1.lineTo(w + 20, h + 20)
        ribbon1.lineTo(-20, h + 20)
        ribbon1.closeSubpath()
        rg1 = QLinearGradient(0, h * 0.25, w, h * 0.9)
        rg1.setColorAt(0.0, QColor(accent.red(), accent.green(), accent.blue(), 42))
        rg1.setColorAt(0.5, QColor(accent2.red(), accent2.green(), accent2.blue(), 34))
        rg1.setColorAt(1.0, QColor(accent.red(), accent.green(), accent.blue(), 12))
        p.fillPath(ribbon1, rg1)

        ribbon2 = QPainterPath()
        ribbon2.moveTo(w * 0.28, -10)
        ribbon2.cubicTo(
            w * 0.48, h * (0.34 + 0.04 * math.cos(ph * 0.7)),
            w * 0.74, h * (0.18 + 0.04 * math.sin(ph * 0.65)),
            w + 20, h * 0.58,
        )
        ribbon2.lineTo(w + 20, -10)
        ribbon2.closeSubpath()
        rg2 = QLinearGradient(w * 0.3, 0, w, h * 0.6)
        rg2.setColorAt(0.0, QColor(accent2.red(), accent2.green(), accent2.blue(), 0))
        rg2.setColorAt(0.6, QColor(accent2.red(), accent2.green(), accent2.blue(), 36))
        rg2.setColorAt(1.0, QColor(accent.red(), accent.green(), accent.blue(), 16))
        p.fillPath(ribbon2, rg2)

        # Prawdziwa siatka perspektywy na podłodze (ze zbiegiem)
        horizon_y = h * 0.66
        vp_x = w * 0.67
        p.setPen(QPen(QColor(255, 255, 255, 16), 1.0))
        for i in range(1, 6):
            frac = (i / 5.0) ** 1.65
            yy = horizon_y + (h - horizon_y) * frac
            p.drawLine(QPointF(w * 0.16, yy), QPointF(w + 10, yy))
        p.setPen(QPen(QColor(accent.red(), accent.green(), accent.blue(), 24), 1.0))
        for k in range(-5, 6):
            bx = vp_x + k * (w * 0.095)
            p.drawLine(QPointF(vp_x + k * 8.0, horizon_y), QPointF(bx, h + 4))

        # Ukośna smuga światła (glass sheen)
        streak = QLinearGradient(w * 0.30, 0, w * 0.64, h)
        streak.setColorAt(0.0, QColor(255, 255, 255, 0))
        streak.setColorAt(0.5, QColor(255, 255, 255, 22))
        streak.setColorAt(1.0, QColor(255, 255, 255, 0))
        poly = QPainterPath()
        poly.moveTo(w * 0.36, 0)
        poly.lineTo(w * 0.50, 0)
        poly.lineTo(w * 0.30, h)
        poly.lineTo(w * 0.16, h)
        poly.closeSubpath()
        p.fillPath(poly, streak)

        # Gwiazdy / świetliste bokeh + unoszące się iskry diamentowe
        p.setPen(Qt.PenStyle.NoPen)
        for idx, (sx, sy, sr, sa, sp) in enumerate(self._stars):
            tw = 0.58 + 0.42 * math.sin(ph * 1.4 + sp)
            dy = math.sin(ph * 0.5 + sp) * 2.8
            if idx % 11 == 0:
                p.setBrush(QColor(accent2.red(), accent2.green(), accent2.blue(), int(52 * tw)))
                p.drawEllipse(QPointF(sx * w, sy * h + dy), sr * 3.6, sr * 3.6)
            if idx % 13 == 0:
                rise = ((sy - ph * 0.012) % 1.0) * h
                dm = QPainterPath()
                ds = sr * 1.6
                cx_s, cy_s = sx * w, rise
                dm.moveTo(cx_s, cy_s - ds); dm.lineTo(cx_s + ds * 0.72, cy_s)
                dm.lineTo(cx_s, cy_s + ds); dm.lineTo(cx_s - ds * 0.72, cy_s); dm.closeSubpath()
                p.setBrush(QColor(accent.lighter(135).red(), accent.lighter(135).green(), accent.lighter(135).blue(), int(125 * tw)))
                p.drawPath(dm)
            else:
                p.setBrush(QColor(255, 255, 255, int(sa * tw)))
                p.drawEllipse(QPointF(sx * w, sy * h + dy), sr * 0.68, sr * 0.68)

        # Podwójna orbitalna aureola ProximV za skinem 3D
        skin_cx = w * 0.67
        p.save()
        p.translate(skin_cx, h * 0.50)
        p.rotate(-14.0 + math.sin(ph * 0.35) * 3.0)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(accent.lighter(125).red(), accent.lighter(125).green(), accent.lighter(125).blue(), 95), 1.6))
        p.drawArc(QRectF(-106, -42, 212, 84), -35 * 16, 250 * 16)
        p.rotate(28.0)
        p.setPen(QPen(QColor(accent2.red(), accent2.green(), accent2.blue(), 75), 1.2))
        p.drawArc(QRectF(-118, -32, 236, 64), 10 * 16, 170 * 16)
        p.restore()

        # Subtelne lewitujące sześciany po prawej
        self._draw_cube(p, w - 76, h * 0.44 + math.sin(ph * 0.9) * 5.0, 29, accent, 0.90)
        self._draw_cube(p, w - 128, h * 0.72 + math.cos(ph * 1.1) * 4.0, 16, accent2, 0.74)
        self._draw_cube(p, w - 44, h * 0.21 + math.sin(ph * 1.3 + 1.0) * 3.0, 12, accent2.lighter(125), 0.70)

        # Skin na środku lekko po prawej
        skin_unit = max(4.9, min(6.9, (h - 24.0) / 36.5))
        self._skin_zone = QRectF(skin_cx - skin_unit * 12, 20, skin_unit * 24, h - 32)
        if self._hover_skin:
            hg = QRadialGradient(QPointF(skin_cx, h * 0.52), skin_unit * 16.0)
            hg.setColorAt(0.0, QColor(accent.red(), accent.green(), accent.blue(), 85))
            hg.setColorAt(1.0, QColor(accent.red(), accent.green(), accent.blue(), 0))
            p.setBrush(hg); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(skin_cx, h * 0.52), skin_unit * 15.0, skin_unit * 19.0)
        draw_minecraft_skin(
            p,
            cx=skin_cx,
            bottom_y=h - 26.0,
            unit=skin_unit,
            username=self._username,
            theme_key=self._theme_key,
            phase=ph,
            skin_path=self._skin_path,
        )
        if self._hover_skin:
            hint_r = QRectF(skin_cx - 58, h - 28, 116, 20)
            p.setBrush(QColor(0, 0, 0, 175))
            p.setPen(QPen(accent, 1))
            p.drawRoundedRect(hint_r, 10, 10)
            fh = QFont(self.font())
            fh.setPointSize(8)
            fh.setBold(True)
            p.setFont(fh)
            p.setPen(QColor("#ffffff"))
            p.drawText(hint_r, Qt.AlignmentFlag.AlignCenter, "Kliknij: zmień skin")

        # Status pill (prawy górny róg) z pulsującym halo
        pill_rect = QRectF(w - 138, 22, 116, 28)
        p.setBrush(QColor(8, 10, 18, 158))
        sc = QColor(self._status_color)
        p.setPen(QPen(QColor(sc.red(), sc.green(), sc.blue(), 175), 1.1))
        p.drawRoundedRect(pill_rect, 14.0, 14.0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(sc.red(), sc.green(), sc.blue(), int(70 + 60 * pulse)))
        p.drawEllipse(QPointF(pill_rect.x() + 15, pill_rect.center().y()), 7.0 + 1.5 * pulse, 7.0 + 1.5 * pulse)
        p.setBrush(QColor(sc.red(), sc.green(), sc.blue(), int(205 + 50 * pulse)))
        p.drawEllipse(QPointF(pill_rect.x() + 15, pill_rect.center().y()), 3.8, 3.8)
        fp = QFont(self.font())
        fp.setPointSize(8)
        fp.setBold(True)
        p.setFont(fp)
        p.setPen(QColor("#f8fafc"))
        p.drawText(pill_rect.adjusted(24, 0, -6, 0), Qt.AlignmentFlag.AlignCenter, self._status_badge)

        # Kicker badge po lewej
        kicker_txt = f"{self._loader_badge}  •  {t['name'].upper()}"
        fk = QFont(self.font())
        fk.setPointSize(8)
        fk.setBold(True)
        fk.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.3)
        p.setFont(fk)
        kw = p.fontMetrics().horizontalAdvance(kicker_txt)
        kr = QRectF(36, 30, kw + 24, 24)
        p.setBrush(QColor(accent.red(), accent.green(), accent.blue(), 42))
        p.setPen(QPen(QColor(accent.red(), accent.green(), accent.blue(), 145), 1))
        p.drawRoundedRect(kr, 12, 12)
        p.setPen(QColor(t["accent_text"]))
        p.drawText(kr, Qt.AlignmentFlag.AlignCenter, kicker_txt)

        # Tytuł profilu z subtelnym cieniem dla głębi
        ft = QFont(self.font())
        ft.setPointSize(35)
        ft.setBold(True)
        p.setFont(ft)
        title_rect = QRectF(36, 65, w * 0.50, 58)
        p.setPen(QColor(0, 0, 0, 145))
        p.drawText(title_rect.translated(0, 3), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._profile_name)
        p.setPen(QColor("#ffffff"))
        p.drawText(title_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self._profile_name)

        # Wersja
        fv = QFont(self.font())
        fv.setPointSize(14)
        fv.setBold(True)
        p.setFont(fv)
        p.setPen(QColor(t["accent_text"]))
        p.drawText(QRectF(36, 128, w * 0.50, 26), Qt.AlignmentFlag.AlignLeft, self._version_text)

        # Subtitle
        fs = QFont(self.font())
        fs.setPointSize(11)
        p.setFont(fs)
        p.setPen(QColor(226, 232, 240, 178))
        p.drawText(QRectF(36, 160, w * 0.50, 24), Qt.AlignmentFlag.AlignLeft, self._subtitle)

        # Chip gracza
        fu = QFont(self.font())
        fu.setPointSize(10)
        fu.setBold(True)
        p.setFont(fu)
        uw = p.fontMetrics().horizontalAdvance(self._username)
        chip_w = max(172.0, min(w * 0.45, uw + 116.0))
        chip_rect = QRectF(36, h - 56, chip_w, 38)
        p.setBrush(QColor(0, 0, 0, 138))
        p.setPen(QPen(QColor(255, 255, 255, 45), 1))
        p.drawRoundedRect(chip_rect, 11, 11)
        render_pixel_avatar(p, QRectF(chip_rect.x() + 7, chip_rect.y() + 7, 24, 24), self._username, 6)
        p.setPen(QColor("#f8fafc"))
        p.drawText(chip_rect.adjusted(39, 0, -60, 0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._username)
        fo = QFont(self.font())
        fo.setPointSize(8)
        fo.setBold(True)
        p.setFont(fo)
        p.setPen(QColor("#4ade80"))
        p.drawText(chip_rect.adjusted(0, 0, -11, 0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, "OFFLINE")

        # Ramka gradientowa
        p.setClipping(False)
        bp = QLinearGradient(0, 0, w, h)
        b1 = QColor(accent)
        b1.setAlpha(165)
        b2 = QColor(accent2)
        b2.setAlpha(105)
        bp.setColorAt(0.0, b1)
        bp.setColorAt(1.0, b2)
        p.setPen(QPen(bp, 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(QRectF(0.75, 0.75, w - 1.5, h - 1.5), 20, 20)

    @staticmethod
    def _draw_cube(p: QPainter, cx: float, cy: float, r: float, base: QColor, alpha: float) -> None:
        top_c = QColor(base.lighter(135)); top_c.setAlphaF(alpha)
        left_c = QColor(base.darker(135)); left_c.setAlphaF(alpha)
        right_c = QColor(base.darker(185)); right_c.setAlphaF(alpha)
        top = QPainterPath()
        top.moveTo(cx, cy - r); top.lineTo(cx + r * 0.9, cy - r * 0.45)
        top.lineTo(cx, cy + r * 0.1); top.lineTo(cx - r * 0.9, cy - r * 0.45); top.closeSubpath()
        left = QPainterPath()
        left.moveTo(cx - r * 0.9, cy - r * 0.45); left.lineTo(cx, cy + r * 0.1)
        left.lineTo(cx, cy + r * 1.1); left.lineTo(cx - r * 0.9, cy + r * 0.55); left.closeSubpath()
        right = QPainterPath()
        right.moveTo(cx + r * 0.9, cy - r * 0.45); right.lineTo(cx, cy + r * 0.1)
        right.lineTo(cx, cy + r * 1.1); right.lineTo(cx + r * 0.9, cy + r * 0.55); right.closeSubpath()
        p.setPen(QPen(QColor(255, 255, 255, int(68 * alpha)), 0.9))
        p.fillPath(top, top_c); p.drawPath(top)
        p.fillPath(left, left_c); p.drawPath(left)
        p.fillPath(right, right_c); p.drawPath(right)


class ThemePreviewCard(QWidget):
    """Wizualna karta podglądu motywu z miniaturką launchera."""

    selected = Signal(str)

    def __init__(self, theme_key: str, active: bool = False, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.theme_key = theme_key
        self.active = active
        self.hovered = False
        self.setMinimumHeight(148)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_active(self, active: bool) -> None:
        self.active = active
        self.update()

    def enterEvent(self, _event: Any) -> None:
        self.hovered = True; self.update()

    def leaveEvent(self, _event: Any) -> None:
        self.hovered = False; self.update()

    def mousePressEvent(self, _event: Any) -> None:
        self.selected.emit(self.theme_key)

    def paintEvent(self, _event: Any) -> None:
        t = THEMES[self.theme_key]
        w, h = float(self.width()), float(self.height())
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        card_path = QPainterPath()
        card_path.addRoundedRect(QRectF(1, 1, w - 2, h - 2), 15, 15)
        p.fillPath(card_path, QColor(t["card"]))

        mini = QRectF(10, 10, w - 20, 78)
        mp = QPainterPath()
        mp.addRoundedRect(mini, 10, 10)
        p.setClipPath(mp)
        p.fillRect(mini, QColor(t["bg"]))

        sb = QRectF(mini.x(), mini.y(), 38, mini.height())
        p.fillRect(sb, QColor(t["sidebar"]))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(t["accent_soft"]))
        p.drawRoundedRect(QRectF(sb.x() + 5, sb.y() + 14, 28, 9), 3, 3)
        p.setBrush(QColor(t["muted"]))
        p.drawRoundedRect(QRectF(sb.x() + 5, sb.y() + 28, 22, 6), 3, 3)
        p.drawRoundedRect(QRectF(sb.x() + 5, sb.y() + 39, 25, 6), 3, 3)

        hero = QRectF(mini.x() + 44, mini.y() + 7, mini.width() - 51, 43)
        hg = QLinearGradient(hero.topLeft(), hero.bottomRight())
        hg.setColorAt(0.0, QColor(t["hero1"])); hg.setColorAt(1.0, QColor(t["hero2"]))
        p.setBrush(hg); p.drawRoundedRect(hero, 6, 6)
        glow = QRadialGradient(QPointF(hero.right() - 28, hero.top() + 20), 34)
        gc = QColor(t["accent"]); gc.setAlpha(165)
        go = QColor(t["accent"]); go.setAlpha(0)
        glow.setColorAt(0.0, gc); glow.setColorAt(1.0, go)
        p.fillRect(hero, glow)

        # Mini aurora ribbon + starfield inside preview hero
        mrib = QPainterPath()
        mrib.moveTo(hero.left(), hero.bottom() - 8)
        mrib.cubicTo(hero.left() + hero.width() * 0.3, hero.top() + 6, hero.left() + hero.width() * 0.65, hero.bottom() - 2, hero.right(), hero.top() + 14)
        mrib.lineTo(hero.right(), hero.bottom()); mrib.lineTo(hero.left(), hero.bottom()); mrib.closeSubpath()
        p.setBrush(QColor(QColor(t["accent2"]).red(), QColor(t["accent2"]).green(), QColor(t["accent2"]).blue(), 46))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawPath(mrib)

        p.setBrush(QColor(255, 255, 255, 115))
        for dx, dy in ((0.22, 0.24), (0.48, 0.19), (0.64, 0.34), (0.86, 0.22)):
            p.drawEllipse(QPointF(hero.x() + hero.width() * dx, hero.y() + hero.height() * dy), 1.1, 1.1)

        p.setBrush(QColor(t["text"]))
        p.drawRoundedRect(QRectF(hero.x() + 9, hero.y() + 11, 52, 6), 3, 3)
        p.setBrush(QColor(t["accent_text"]))
        p.drawRoundedRect(QRectF(hero.x() + 9, hero.y() + 22, 34, 4), 2, 2)
        # Mini skin silhouette
        p.setBrush(QColor(t["accent"]))
        p.drawRoundedRect(QRectF(hero.right() - 32, hero.y() + 17, 10, 14), 2, 2)
        p.setBrush(QColor("#ecc4a4"))
        p.drawRoundedRect(QRectF(hero.right() - 31, hero.y() + 9, 8, 8), 2, 2)

        pg = QLinearGradient(hero.x(), 0, hero.x() + 95, 0)
        pg.setColorAt(0.0, QColor(t["accent"])); pg.setColorAt(1.0, QColor(t["accent2"]))
        p.setBrush(pg)
        p.drawRoundedRect(QRectF(hero.x(), hero.bottom() + 8, (hero.width() - 40) * 0.72, 6), 3, 3)
        p.drawRoundedRect(QRectF(hero.right() - 34, hero.bottom() + 5, 34, 15), 4, 4)
        p.setClipping(False)

        fn = QFont(self.font()); fn.setPointSize(11); fn.setBold(True); p.setFont(fn)
        p.setPen(QColor(t["text"]))
        p.drawText(QRectF(12, 95, w - 76, 22), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, t["name"])

        fd = QFont(self.font()); fd.setPointSize(8); p.setFont(fd)
        p.setPen(QColor(t["muted"]))
        desc_w = w - 96 if self.active else w - 24
        p.drawText(QRectF(12, 117, desc_w, 22), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, t["desc"])

        for i, col in enumerate((t["accent"], t["accent2"], t["border_hi"])):
            p.setBrush(QColor(col)); p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(w - 18 - i * 13, 106), 4.5, 4.5)

        # Zastosowanie badge AKTYWNY bez zasłaniania miniaturki
        if self.active:
            p.setBrush(QColor(t["accent"])); p.setPen(Qt.PenStyle.NoPen)
            br = QRectF(w - 78, 120, 66, 18)
            p.drawRoundedRect(br, 9, 9)
            fb = QFont(self.font()); fb.setPointSize(7); fb.setBold(True); p.setFont(fb)
            p.setPen(QColor(t["btn_fg"]))
            p.drawText(br, Qt.AlignmentFlag.AlignCenter, "AKTYWNY")

        if self.active:
            p.setPen(QPen(QColor(t["accent"]), 2.2))
        elif self.hovered:
            p.setPen(QPen(QColor(t["accent_hover"]), 1.5))
        else:
            p.setPen(QPen(QColor(t["border_hi"]), 1.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(QRectF(1.2, 1.2, w - 2.4, h - 2.4), 15, 15)


class LogHighlighter(QSyntaxHighlighter):
    def __init__(self, parent: Any) -> None:
        super().__init__(parent)

        def fmt(color: str, bold: bool = False) -> QTextCharFormat:
            f = QTextCharFormat(); f.setForeground(QColor(color))
            if bold:
                f.setFontWeight(QFont.Weight.Bold)
            return f

        self.rules = [
            ("BŁĄD", fmt("#f87171", True)), ("ERROR", fmt("#f87171", True)),
            ("Exception", fmt("#fca5a5")), ("UWAGA", fmt("#fbbf24", True)),
            ("WARN", fmt("#fbbf24")), ("[OK]", fmt("#4ade80", True)),
            ("[INFO]", fmt("#38bdf8")), ("INFO]", fmt("#7dd3fc")),
            ("===", fmt("#c084fc", True)),
        ]

    def highlightBlock(self, text: str) -> None:
        for needle, fmt in self.rules:
            if needle in text:
                self.setFormat(0, len(text), fmt)
                return


# ---------------------------------------------------------------------------
# Wątki robocze
# ---------------------------------------------------------------------------

class ManifestWorker(QThread):
    loaded = Signal(dict); failed = Signal(str)
    def __init__(self, refresh: bool = False) -> None:
        super().__init__(); self.refresh = refresh
    def run(self) -> None:
        try: self.loaded.emit(core.fetch_manifest(use_cache=not self.refresh))
        except Exception as e: self.failed.emit(str(e))


class FabricLoadersWorker(QThread):
    loaded = Signal(str, list); failed = Signal(str)
    def __init__(self, mc_version: str) -> None:
        super().__init__(); self.mc_version = mc_version
    def run(self) -> None:
        try: self.loaded.emit(self.mc_version, core.fetch_fabric_loaders(self.mc_version))
        except Exception as e: self.failed.emit(str(e))


class ServerPingWorker(QThread):
    done = Signal(dict)
    def __init__(self, addr: str) -> None:
        super().__init__(); self.addr = addr
    def run(self) -> None:
        self.done.emit(core.ping_minecraft_server(self.addr))


class InstallWorker(QThread):
    log = Signal(str); progress = Signal(str, int, int); finished_ok = Signal(dict); failed = Signal(str)
    def __init__(self, mc_version: str, shared_dir: Path, fabric_loader: str = "", force_assets: bool = False) -> None:
        super().__init__(); self.mc_version = mc_version; self.shared_dir = shared_dir; self.fabric_loader = fabric_loader; self.force_assets = force_assets
    def run(self) -> None:
        try:
            vjson = core.install_version(
                self.mc_version, self.shared_dir, force_assets=self.force_assets, fabric_loader=self.fabric_loader,
                progress_cb=lambda l, d, tot: self.progress.emit(l, d, tot),
                log_cb=lambda m: self.log.emit(m),
            )
            self.finished_ok.emit(vjson)
        except Exception as e:
            self.failed.emit(str(e))


class UpdateCheckWorker(QThread):
    checked = Signal(dict)
    failed = Signal(str)

    def run(self) -> None:
        try:
            info = core.check_for_launcher_update(timeout=8)
            self.checked.emit(info)
        except Exception as e:
            self.failed.emit(str(e))


class UpdateInstallWorker(QThread):
    progress = Signal(str, int, int)
    installed = Signal(dict)
    failed = Signal(str)

    def __init__(self, update_info: dict[str, Any], target_dir: Path) -> None:
        super().__init__()
        self.update_info = update_info
        self.target_dir = target_dir

    def run(self) -> None:
        try:
            res = core.download_and_apply_update(
                self.update_info,
                self.target_dir,
                progress_cb=lambda label, done, total: self.progress.emit(label, done, total),
                run_installer=True,
            )
            self.installed.emit(res)
        except Exception as e:
            self.failed.emit(str(e))


class GameRunner(QThread):
    log = Signal(str); exited = Signal(int, int); failed = Signal(str)
    def __init__(self, cmd: list[str], cwd: Path, env: dict[str, str] | None = None, post_cmd: str = "") -> None:
        super().__init__(); self.cmd = cmd; self.cwd = cwd; self.env = env; self.post_cmd = post_cmd; self._proc: subprocess.Popen[str] | None = None
    def stop(self) -> None:
        if self._proc and self._proc.poll() is None:
            try: self._proc.send_signal(signal.SIGTERM)
            except OSError: pass
    def kill(self) -> None:
        if self._proc and self._proc.poll() is None:
            try: self._proc.kill()
            except OSError: pass
    def run(self) -> None:
        started = time.time()
        try:
            popen_kwargs: dict[str, Any] = {}
            if core.detect_mojang_os() == "windows" and hasattr(subprocess, "CREATE_NO_WINDOW"):
                popen_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
            self._proc = subprocess.Popen(
                self.cmd, cwd=str(self.cwd), env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, errors="replace", bufsize=1, **popen_kwargs,
            )
            assert self._proc.stdout is not None
            for line in self._proc.stdout:
                self.log.emit(line.rstrip("\n"))
            code = self._proc.wait()
            if self.post_cmd.strip():
                self.log.emit(f"[INFO] Wykonuję polecenie po wyjściu: {self.post_cmd}")
                try:
                    subprocess.Popen(self.post_cmd, shell=True, cwd=str(self.cwd), env=self.env)
                except OSError as pe:
                    self.log.emit(f"[UWAGA] Błąd polecenia po wyjściu: {pe}")
            self.exited.emit(code, max(0, int(time.time() - started)))
        except Exception as e:
            self.failed.emit(str(e))


class FpsPackWorker(QThread):
    log = Signal(str)
    progress = Signal(int, int, str)
    finished_all = Signal(int, int)  # installed, failed

    def __init__(self, mc_version: str, mods_dir: Path, projects: list[tuple[str, str]]) -> None:
        super().__init__()
        self.mc_version = mc_version
        self.mods_dir = mods_dir
        self.projects = projects

    def run(self) -> None:
        ok_count = 0
        fail_count = 0
        total = len(self.projects)
        for i, (slug, label) in enumerate(self.projects, 1):
            self.progress.emit(i, total, label)
            try:
                dest = core.modrinth_install_project(slug, self.mc_version, "fabric", self.mods_dir, project_type="mod")
                self.log.emit(f"[OK] Zainstalowano {label}: {dest.name}")
                ok_count += 1
            except Exception as e:
                self.log.emit(f"[UWAGA] Nie udało się pobrać {label}: {e}")
                fail_count += 1
        self.finished_all.emit(ok_count, fail_count)


class ModSearchWorker(QThread):
    loaded = Signal(list, str); failed = Signal(str)
    def __init__(self, query: str, mc_version: str, loader: str, project_type: str = "mod") -> None:
        super().__init__(); self.query = query; self.mc_version = mc_version; self.loader = loader; self.project_type = project_type
    def run(self) -> None:
        try: self.loaded.emit(core.modrinth_search(self.query, mc_version=self.mc_version, loader=self.loader, limit=25, project_type=self.project_type), self.project_type)
        except Exception as e: self.failed.emit(str(e))


class ModInstallWorker(QThread):
    installed = Signal(str); failed = Signal(str)
    def __init__(self, project_id: str, mc_version: str, loader: str, dest_dir: Path, project_type: str = "mod") -> None:
        super().__init__(); self.project_id = project_id; self.mc_version = mc_version; self.loader = loader; self.dest_dir = dest_dir; self.project_type = project_type
    def run(self) -> None:
        try: self.installed.emit(core.modrinth_install_project(self.project_id, self.mc_version, self.loader, self.dest_dir, project_type=self.project_type).name)
        except Exception as e: self.failed.emit(str(e))


class ModIconLoaderWorker(QThread):
    icon_ready = Signal(str, str)  # project_id, local_path

    def __init__(self, items: list[tuple[str, str]]) -> None:
        super().__init__()
        self.items = items

    def run(self) -> None:
        import concurrent.futures

        def fetch(pair: tuple[str, str]) -> tuple[str, Path | None]:
            pid, url = pair
            return pid, core.cache_modrinth_icon(url)

        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            for pid, path in ex.map(fetch, self.items):
                if self.isInterruptionRequested():
                    return
                if path is not None:
                    self.icon_ready.emit(pid, str(path))


# ---------------------------------------------------------------------------
# Dialogi
# ---------------------------------------------------------------------------

class FpsPackDialog(QDialog):
    """Interaktywne okno wyboru i instalacji 40 modów optymalizacyjnych (Fabric / Modrinth)."""

    def __init__(self, parent: QWidget, mc_version: str, mods_dir: Path, theme_key: str) -> None:
        super().__init__(parent)
        self.mc_version = mc_version
        self.mods_dir = mods_dir
        self.theme_key = theme_key
        self.catalog = list(core.FPS_BOOST_MODS_CATALOG)
        self.checkboxes: dict[str, QCheckBox] = {}
        self.card_widgets: dict[str, QWidget] = {}
        self.installed_slugs = self._detect_installed()

        self.setWindowTitle(f"Mega Zestaw FPS ({len(self.catalog)} modów) — MC {mc_version}")
        self.setMinimumSize(780, 620)
        self.resize(840, 680)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        # Nagłówek
        head = QHBoxLayout()
        tbox = QVBoxLayout()
        tbox.setSpacing(2)
        title = QLabel(f"Mega Zestaw FPS — {len(self.catalog)} modów optymalizacyjnych")
        title.setStyleSheet("font-size: 18px; font-weight: 800;")
        sub = QLabel(
            f"Minecraft {mc_version} (Fabric)  •  Mody pobierane z Modrinth API (niedostępne dla tej wersji zostaną bezpiecznie pominięte)."
        )
        sub.setObjectName("muted")
        sub.setWordWrap(True)
        tbox.addWidget(title)
        tbox.addWidget(sub)
        head.addLayout(tbox, 1)
        self.selected_pill = QLabel("Zaznaczono: 0")
        self.selected_pill.setObjectName("pillAccent")
        self.selected_pill.setFixedHeight(28)
        self.selected_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        head.addWidget(self.selected_pill)
        layout.addLayout(head)

        # Presety szybkiego wyboru
        t1_cnt = sum(1 for m in self.catalog if int(m.get("tier", 3)) == 1)
        t2_cnt = sum(1 for m in self.catalog if int(m.get("tier", 3)) <= 2)
        prow = QHBoxLayout()
        prow.setSpacing(8)
        b_core = QPushButton(f"Core ({t1_cnt})")
        b_core.setToolTip("Najważniejsze mody FPS (Fabric API, Sodium, Lithium, FerriteCore...)")
        b_core.clicked.connect(lambda: self._apply_preset(1))
        b_rec = QPushButton(f"Polecane ({t2_cnt})")
        b_rec.setObjectName("accentBtn")
        b_rec.setToolTip("Optymalny zestaw bez eksperymentalnych modów")
        b_rec.clicked.connect(lambda: self._apply_preset(2))
        b_all = QPushButton(f"Wszystkie ({len(self.catalog)})")
        b_all.clicked.connect(lambda: self._apply_preset(3))
        b_none = QPushButton("Odznacz wszystko")
        b_none.clicked.connect(lambda: self._apply_preset(0))
        prow.addWidget(b_core)
        prow.addWidget(b_rec)
        prow.addWidget(b_all)
        prow.addWidget(b_none)
        prow.addStretch()
        layout.addLayout(prow)

        # Wyszukiwarka + filtr kategorii
        frow = QHBoxLayout()
        frow.setSpacing(8)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Szukaj moda (np. Sodium, C2ME, chunki, RAM, redstone)...")
        self.search_edit.textChanged.connect(self._apply_filter)
        self.cat_combo = QComboBox()
        self.cat_combo.addItem("Wszystkie kategorie", "")
        for cat_name in dict.fromkeys(str(m.get("cat", "")) for m in self.catalog):
            if cat_name:
                self.cat_combo.addItem(cat_name, cat_name)
        self.cat_combo.setMinimumWidth(185)
        self.cat_combo.currentIndexChanged.connect(self._apply_filter)
        frow.addWidget(self.search_edit, 1)
        frow.addWidget(self.cat_combo)
        layout.addLayout(frow)

        # Lista kart modów
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        container = QWidget()
        container.setObjectName("transparentPage")
        clist = QVBoxLayout(container)
        clist.setContentsMargins(0, 0, 6, 0)
        clist.setSpacing(7)

        for m in self.catalog:
            slug = str(m["slug"])
            name = str(m["name"])
            cat = str(m.get("cat", ""))
            tier = int(m.get("tier", 3))
            desc = str(m.get("desc", ""))
            is_inst = slug in self.installed_slugs

            card = QWidget()
            card.setObjectName("modCard")
            hl = QHBoxLayout(card)
            hl.setContentsMargins(11, 8, 12, 8)
            hl.setSpacing(10)

            cb = QCheckBox()
            cb.setChecked((tier <= 2) and not is_inst)
            cb.toggled.connect(self._update_count)
            self.checkboxes[slug] = cb
            hl.addWidget(cb)

            ic = QLabel()
            ic.setFixedSize(36, 36)
            ic.setPixmap(make_mod_icon_pixmap(name, self.theme_key, size=36, radius=9.0))
            hl.addWidget(ic)

            inf = QVBoxLayout()
            inf.setSpacing(1)
            top = QHBoxLayout()
            top.setSpacing(7)
            nl = QLabel(name)
            nl.setStyleSheet("font-size: 13px; font-weight: 700;")
            top.addWidget(nl)
            cat_b = QLabel(cat)
            cat_b.setObjectName("pillAccent" if tier == 1 else "pillOk")
            cat_b.setStyleSheet("font-size: 9px; padding: 1px 7px;")
            top.addWidget(cat_b)
            if is_inst:
                ib = QLabel("ZAINSTALOWANY")
                ib.setObjectName("pillOk")
                ib.setStyleSheet("font-size: 9px; padding: 1px 7px;")
                top.addWidget(ib)
            top.addStretch()
            inf.addLayout(top)
            dl = QLabel(desc)
            dl.setObjectName("muted")
            dl.setStyleSheet("font-size: 11px;")
            dl.setWordWrap(True)
            inf.addWidget(dl)
            hl.addLayout(inf, 1)

            clist.addWidget(card)
            self.card_widgets[slug] = card

        clist.addStretch()
        self.scroll.setWidget(container)
        layout.addWidget(self.scroll, 1)

        # Stopka
        foot = QHBoxLayout()
        note = QLabel("Wskazówka: wybrane mody trafią do folderu mods/ aktywnego profilu.")
        note.setObjectName("muted")
        foot.addWidget(note, 1)
        cancel_btn = QPushButton("Anuluj")
        cancel_btn.clicked.connect(self.reject)
        self.install_btn = QPushButton("↓ Zainstaluj zaznaczone")
        self.install_btn.setObjectName("playBtn")
        self.install_btn.setStyleSheet("font-size: 13px; padding: 10px 22px;")
        self.install_btn.clicked.connect(self._on_accept)
        foot.addWidget(cancel_btn)
        foot.addWidget(self.install_btn)
        layout.addLayout(foot)

        self._update_count()

    def _detect_installed(self) -> set[str]:
        found: set[str] = set()
        if not self.mods_dir.exists():
            return found
        existing_names = [p.name.lower() for p in self.mods_dir.iterdir() if p.is_file() and ".jar" in p.name.lower()]
        for m in self.catalog:
            slug = str(m["slug"]).lower()
            compact = slug.replace("-fabric", "").replace("-", "")
            name_c = str(m["name"]).lower().replace(" ", "").replace("'", "")
            for fn in existing_names:
                fn_c = fn.replace("-", "").replace("_", "")
                if (len(compact) >= 4 and compact in fn_c) or (len(name_c) >= 4 and name_c in fn_c):
                    found.add(str(m["slug"]))
                    break
        return found

    def _apply_preset(self, max_tier: int) -> None:
        for m in self.catalog:
            slug = str(m["slug"])
            tier = int(m.get("tier", 3))
            cb = self.checkboxes[slug]
            cb.blockSignals(True)
            cb.setChecked(max_tier > 0 and tier <= max_tier)
            cb.blockSignals(False)
        self._update_count()

    def _apply_filter(self) -> None:
        q = self.search_edit.text().strip().lower()
        cat = str(self.cat_combo.currentData() or "")
        for m in self.catalog:
            slug = str(m["slug"])
            ok = True
            if cat and m.get("cat") != cat:
                ok = False
            if ok and q:
                hay = f"{m['name']} {m['slug']} {m.get('desc', '')} {m.get('cat', '')}".lower()
                if q not in hay:
                    ok = False
            self.card_widgets[slug].setVisible(ok)

    def _update_count(self) -> None:
        cnt = sum(1 for cb in self.checkboxes.values() if cb.isChecked())
        self.selected_pill.setText(f"Zaznaczono: {cnt}/{len(self.catalog)}")
        self.install_btn.setText(f"↓ Zainstaluj zaznaczone ({cnt})")
        self.install_btn.setEnabled(cnt > 0)

    def _on_accept(self) -> None:
        if not self.get_selected():
            QMessageBox.information(self, "Brak wyboru", "Zaznacz przynajmniej jeden mod do zainstalowania.")
            return
        self.accept()

    def get_selected(self) -> list[tuple[str, str]]:
        return [(str(m["slug"]), str(m["name"])) for m in self.catalog if self.checkboxes[str(m["slug"])].isChecked()]


class McOptionsDialog(QDialog):
    """Szybki edytor popularnych ustawień z options.txt bez uruchamiania Minecrafta."""

    def __init__(self, parent: QWidget, game_dir: Path) -> None:
        super().__init__(parent)
        self.game_dir = game_dir
        self.setWindowTitle("Opcje gry (options.txt)")
        self.setMinimumWidth(460)
        opts = core.read_minecraft_options(game_dir)

        layout = QVBoxLayout(self)
        info = QLabel(f"Plik: {game_dir / 'options.txt'}")
        info.setObjectName("muted")
        layout.addWidget(info)

        form = QFormLayout()
        form.setSpacing(10)

        self.lang_combo = QComboBox()
        for label, code in (("Polski (pl_pl)", "pl_pl"), ("English US (en_us)", "en_us"), ("English UK (en_gb)", "en_gb"), ("Deutsch (de_de)", "de_de")):
            self.lang_combo.addItem(label, code)
        li = self.lang_combo.findData(opts.get("lang", "pl_pl"))
        if li >= 0:
            self.lang_combo.setCurrentIndex(li)
        form.addRow("Język gry:", self.lang_combo)

        self.rd_spin = QSpinBox()
        self.rd_spin.setRange(2, 32)
        self.rd_spin.setSuffix(" chunków")
        try: self.rd_spin.setValue(max(2, min(32, int(opts.get("renderDistance", "12")))))
        except ValueError: self.rd_spin.setValue(12)
        form.addRow("Zasięg renderowania:", self.rd_spin)

        self.sd_spin = QSpinBox()
        self.sd_spin.setRange(5, 32)
        self.sd_spin.setSuffix(" chunków")
        try: self.sd_spin.setValue(max(5, min(32, int(opts.get("simulationDistance", "8")))))
        except ValueError: self.sd_spin.setValue(8)
        form.addRow("Zasięg symulacji:", self.sd_spin)

        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(10, 260)
        self.fps_spin.setSingleStep(10)
        self.fps_spin.setSpecialValueText("Bez limitu")
        try: self.fps_spin.setValue(max(10, min(260, int(opts.get("maxFps", "120")))))
        except ValueError: self.fps_spin.setValue(120)
        form.addRow("Limit FPS:", self.fps_spin)

        fov_row = QHBoxLayout()
        self.fov_slider = QSlider(Qt.Orientation.Horizontal)
        self.fov_slider.setRange(30, 110)
        self.fov_lbl = QLabel("70")
        self.fov_lbl.setMinimumWidth(36)
        self.fov_slider.valueChanged.connect(lambda v: self.fov_lbl.setText(str(v)))
        try:
            fov_val = float(opts.get("fov", "0.0"))
            self.fov_slider.setValue(max(30, min(110, round(70 + fov_val * 40))))
        except ValueError:
            self.fov_slider.setValue(70)
        fov_row.addWidget(self.fov_slider, 1)
        fov_row.addWidget(self.fov_lbl)
        form.addRow("Pole widzenia (FOV):", fov_row)

        gamma_row = QHBoxLayout()
        self.gamma_slider = QSlider(Qt.Orientation.Horizontal)
        self.gamma_slider.setRange(0, 100)
        self.gamma_lbl = QLabel("50%")
        self.gamma_lbl.setMinimumWidth(40)
        self.gamma_slider.valueChanged.connect(lambda v: self.gamma_lbl.setText(f"{v}%"))
        try:
            self.gamma_slider.setValue(max(0, min(100, round(float(opts.get("gamma", "0.5")) * 100))))
        except ValueError:
            self.gamma_slider.setValue(50)
        gamma_row.addWidget(self.gamma_slider, 1)
        gamma_row.addWidget(self.gamma_lbl)
        form.addRow("Jasność:", gamma_row)

        self.gui_scale_spin = QSpinBox()
        self.gui_scale_spin.setRange(0, 4)
        self.gui_scale_spin.setSpecialValueText("Auto")
        try: self.gui_scale_spin.setValue(max(0, min(4, int(opts.get("guiScale", "0")))))
        except ValueError: self.gui_scale_spin.setValue(0)
        form.addRow("Skala GUI:", self.gui_scale_spin)

        self.vsync_cb = QCheckBox("Synchronizacja pionowa (VSync)")
        self.vsync_cb.setChecked(opts.get("enableVsync", "false").lower() == "true")
        form.addRow("", self.vsync_cb)

        self.bob_cb = QCheckBox("Kołysanie kamery (View Bobbing)")
        self.bob_cb.setChecked(opts.get("bobView", "true").lower() == "true")
        form.addRow("", self.bob_cb)

        self.fs_cb = QCheckBox("Pełny ekran (fullscreen)")
        self.fs_cb.setChecked(opts.get("fullscreen", "false").lower() == "true")
        form.addRow("", self.fs_cb)

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _save(self) -> None:
        fov_norm = round((self.fov_slider.value() - 70) / 40.0, 4)
        gamma_norm = round(self.gamma_slider.value() / 100.0, 2)
        updates = {
            "lang": str(self.lang_combo.currentData()),
            "renderDistance": str(self.rd_spin.value()),
            "simulationDistance": str(self.sd_spin.value()),
            "maxFps": str(self.fps_spin.value()),
            "fov": str(fov_norm),
            "gamma": str(gamma_norm),
            "guiScale": str(self.gui_scale_spin.value()),
            "enableVsync": "true" if self.vsync_cb.isChecked() else "false",
            "bobView": "true" if self.bob_cb.isChecked() else "false",
            "fullscreen": "true" if self.fs_cb.isChecked() else "false",
        }
        core.set_minecraft_options_bulk(self.game_dir, updates)
        self.accept()


class UpdateDialog(QDialog):
    """Okno aktualizacji ProximV Launchera z GitHub Releases i weryfikacją SHA-256."""

    def __init__(self, parent: QWidget, info: dict[str, Any], target_dir: Path, theme_key: str) -> None:
        super().__init__(parent)
        self._info = info
        self._target_dir = target_dir
        self._worker: UpdateInstallWorker | None = None
        self.restart_requested = False

        t = THEMES.get(theme_key, THEMES["aurora"])
        new_ver = info.get("latest_version", "?")
        cur_ver = info.get("current_version", core.LAUNCHER_VERSION)
        size_mb = info.get("asset_size", 0) / (1024 * 1024)

        self.setWindowTitle(f"Aktualizacja ProximV Launcher — v{new_ver}")
        self.setMinimumSize(600, 400)
        self.resize(630, 430)
        self.setStyleSheet(
            f"QDialog {{ background-color: {t['bg']}; border: 1.5px solid {t['accent']}; border-radius: 14px; }}"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        badge_row = QHBoxLayout()
        badge = QLabel("DOSTĘPNA NOWA WERSJA")
        badge.setObjectName("pillAccent")
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge_row.addWidget(badge); badge_row.addStretch()
        layout.addLayout(badge_row)

        title = QLabel(f"ProximV Launcher  v{cur_ver}  →  v{new_ver}")
        title.setStyleSheet("font-size: 20px; font-weight: 800;")
        layout.addWidget(title)

        meta_parts = [f"Paczka: {info.get('asset_name') or '—'}"]
        if size_mb > 0:
            meta_parts.append(f"{size_mb:.2f} MB")
        if info.get("published_at"):
            meta_parts.append(f"Wydano: {info['published_at']}")
        if info.get("sha256_url"):
            meta_parts.append("SHA-256 ✓")
        meta = QLabel("  •  ".join(meta_parts))
        meta.setObjectName("muted")
        meta.setWordWrap(True)
        layout.addWidget(meta)

        notes_box = QPlainTextEdit()
        notes_box.setReadOnly(True)
        notes_box.setPlainText(info.get("notes") or "Brak dodatkowych notatek wydania.")
        notes_box.setMinimumHeight(130)
        layout.addWidget(notes_box, 1)

        self.status_lbl = QLabel("Gotowe do aktualizacji. Twoje profile, konta, mody i światy pozostaną nietknięte.")
        self.status_lbl.setObjectName("muted")
        self.status_lbl.setWordWrap(True)
        layout.addWidget(self.status_lbl)

        self.pbar = QProgressBar()
        self.pbar.setRange(0, 100)
        self.pbar.setValue(0)
        layout.addWidget(self.pbar)

        btns = QHBoxLayout()
        self.github_btn = QPushButton("Otwórz GitHub")
        self.github_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(str(info.get("release_url") or core.GITHUB_RELEASES_URL))))
        self.later_btn = QPushButton("Później")
        self.later_btn.clicked.connect(self.reject)
        self.install_btn = QPushButton("Aktualizuj teraz")
        self.install_btn.setObjectName("playBtn")
        self.install_btn.setStyleSheet("padding: 10px 22px; font-size: 13px;")
        self.install_btn.setEnabled(bool(info.get("asset_url")))
        self.install_btn.clicked.connect(self._start_update)
        btns.addWidget(self.github_btn)
        btns.addStretch()
        btns.addWidget(self.later_btn)
        btns.addWidget(self.install_btn)
        layout.addLayout(btns)

    def _start_update(self) -> None:
        if self.restart_requested:
            self.accept()
            return
        self.install_btn.setEnabled(False)
        self.later_btn.setEnabled(False)
        self.pbar.setValue(5)
        self.status_lbl.setText("Łączę z GitHub Releases...")
        self._worker = UpdateInstallWorker(self._info, self._target_dir)
        self._worker.progress.connect(self._on_progress)
        self._worker.installed.connect(self._on_installed)
        self._worker.failed.connect(self._on_failed)
        self._worker.start()

    def _on_progress(self, label: str, done: int, total: int) -> None:
        pct = int((done / total) * 100) if total else 0
        self.status_lbl.setText(label)
        self.pbar.setValue(pct)

    def _on_installed(self, res: dict[str, Any]) -> None:
        self.pbar.setValue(100)
        self.restart_requested = True
        self.status_lbl.setText(
            f"Zaktualizowano do wersji v{res.get('version', '?')} ({len(res.get('updated_files', []))} plików). "
            "Uruchom ponownie launcher, aby załadować nową wersję."
        )
        self.later_btn.setEnabled(True)
        self.later_btn.setText("Zamknij")
        self.install_btn.setEnabled(True)
        self.install_btn.setText("Restartuj teraz")

    def _on_failed(self, msg: str) -> None:
        self.pbar.setValue(0)
        self.status_lbl.setText(f"Błąd aktualizacji: {msg}")
        self.later_btn.setEnabled(True)
        self.install_btn.setEnabled(True)


class CommandPaletteDialog(QDialog):
    """Paleta poleceń Ctrl+K: szybkie wyszukiwanie akcji, zakładek, profili, kont i motywów."""

    def __init__(self, parent: QWidget, actions: list[tuple[str, str, Any]], theme_key: str) -> None:
        super().__init__(parent)
        self._actions = actions
        self._filtered: list[tuple[str, str, Any]] = list(actions)
        self.chosen_callback: Any = None

        t = THEMES.get(theme_key, THEMES["aurora"])
        self.setWindowTitle("Szybkie polecenia — ProximV")
        self.setMinimumSize(540, 420)
        self.resize(580, 460)
        self.setStyleSheet(
            f"QDialog {{ background-color: {t['bg']}; border: 1.5px solid {t['accent']}; border-radius: 14px; }}"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        head = QHBoxLayout()
        lbl = QLabel("PALETA POLECEŃ")
        lbl.setObjectName("sectionTitle")
        hint = QLabel("Enter — uruchom   •   Esc — zamknij")
        hint.setObjectName("muted")
        head.addWidget(lbl); head.addStretch(); head.addWidget(hint)
        layout.addLayout(head)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Wpisz akcję, profil, konto, motyw lub zakładkę...")
        self.search.textChanged.connect(self._refilter)
        self.search.returnPressed.connect(self._run_selected)
        layout.addWidget(self.search)

        self.list_w = QListWidget()
        self.list_w.itemActivated.connect(lambda _it: self._run_selected())
        layout.addWidget(self.list_w, 1)

        self._refilter("")
        self.search.setFocus()

    def _refilter(self, query: str) -> None:
        q = query.strip().lower()
        self._filtered = [a for a in self._actions if not q or q in a[0].lower() or q in a[1].lower()]
        self.list_w.clear()
        for title, cat, _cb in self._filtered:
            it = QListWidgetItem(f"[{cat}]   {title}")
            self.list_w.addItem(it)
        if self.list_w.count() > 0:
            self.list_w.setCurrentRow(0)

    def keyPressEvent(self, event: Any) -> None:
        if event.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up):
            cur = self.list_w.currentRow()
            step = 1 if event.key() == Qt.Key.Key_Down else -1
            nxt = max(0, min(self.list_w.count() - 1, cur + step))
            self.list_w.setCurrentRow(nxt)
            return
        super().keyPressEvent(event)

    def _run_selected(self) -> None:
        row = self.list_w.currentRow()
        if 0 <= row < len(self._filtered):
            self.chosen_callback = self._filtered[row][2]
            self.accept()


class CrashReportDialog(QDialog):
    """Analizator ostatniego raportu awarii Minecrafta z diagnozą po polsku."""

    def __init__(self, parent: QWidget, info: dict[str, Any], mods_dir: Path) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Analiza crasha — {info['filename']}")
        self.setMinimumSize(680, 500)
        self.resize(740, 540)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        badge = QLabel("DIAGNOZA AUTOMATYCZNA")
        badge.setObjectName("pillWarn")
        badge.setFixedWidth(185)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(badge)

        title = QLabel(info["summary_title"])
        title.setStyleSheet("font-size: 18px; font-weight: 800;")
        title.setWordWrap(True)
        layout.addWidget(title)

        meta = QLabel(f"Plik: {info['filename']}  •  Data: {info['mtime']}")
        meta.setObjectName("muted")
        layout.addWidget(meta)

        hint_card = QWidget(); hint_card.setObjectName("card")
        hl = QVBoxLayout(hint_card); hl.setContentsMargins(14, 10, 14, 10)
        hint_lbl = QLabel(info["hint"])
        hint_lbl.setWordWrap(True)
        hl.addWidget(hint_lbl)
        layout.addWidget(hint_card)

        view = QPlainTextEdit()
        view.setReadOnly(True)
        mono = QFont("Monospace"); mono.setStyleHint(QFont.StyleHint.TypeWriter); mono.setPointSize(9)
        view.setFont(mono)
        view.setPlainText(info["excerpt"])
        LogHighlighter(view.document())
        layout.addWidget(view, 1)

        btns = QHBoxLayout()
        b_copy = QPushButton("Kopiuj cały raport")
        b_copy.clicked.connect(lambda: QApplication.clipboard().setText(info["full_text"]))
        b_open = QPushButton("Otwórz plik")
        b_open.clicked.connect(lambda: core.open_directory(info["path"]))
        b_mods = QPushButton("Folder modów")
        b_mods.clicked.connect(lambda: core.open_directory(mods_dir))
        b_close = QPushButton("Zamknij")
        b_close.setObjectName("accentBtn")
        b_close.clicked.connect(self.accept)
        btns.addWidget(b_copy); btns.addWidget(b_open); btns.addWidget(b_mods); btns.addStretch(); btns.addWidget(b_close)
        layout.addLayout(btns)


class AccountDialog(QDialog):
    def __init__(self, parent: QWidget, account: dict[str, Any] | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edytuj konto" if account else "Nowe konto offline")
        self.setMinimumWidth(420)
        layout = QVBoxLayout(self)
        form = QFormLayout(); form.setSpacing(10)
        self.nick_edit = QLineEdit((account or {}).get("username", ""))
        self.nick_edit.setMaxLength(16); self.nick_edit.setPlaceholderText("3-16 znaków (A-Z, a-z, 0-9, _)")
        form.addRow("Nick gracza:", self.nick_edit)
        self.tag_edit = QLineEdit((account or {}).get("tag", "")); self.tag_edit.setPlaceholderText("np. Główne, Alt, PvP")
        form.addRow("Etykieta:", self.tag_edit)
        self.uuid_lbl = QLabel("—"); self.uuid_lbl.setObjectName("muted")
        self.nick_edit.textChanged.connect(lambda t: self.uuid_lbl.setText(core.offline_uuid_dashed(t.strip()) if t.strip() else "—"))
        form.addRow("UUID offline:", self.uuid_lbl)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(lambda: self.accept() if self.nick_edit.text().strip() else QMessageBox.warning(self, "Brak nicku", "Wpisz nick."))
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.uuid_lbl.setText(core.offline_uuid_dashed(self.nick_edit.text().strip()) if self.nick_edit.text().strip() else "—")

    def values(self) -> tuple[str, str]:
        return self.nick_edit.text().strip(), self.tag_edit.text().strip()


class ProfileDialog(QDialog):
    def __init__(self, parent: QWidget, manifest: dict[str, Any], system_ram_mb: int, profile: dict[str, Any] | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edytuj profil" if profile else "Nowy profil")
        self.setMinimumWidth(490)
        self.manifest = manifest; self.editing = profile is not None
        self.existing = dict(profile) if profile else {}
        self._fabric_worker: FabricLoadersWorker | None = None

        layout = QVBoxLayout(self)
        form = QFormLayout(); form.setSpacing(10)
        self.name_edit = QLineEdit(self.existing.get("name", ""))
        self.name_edit.setPlaceholderText("np. Survival Fabric, PvP 1.8.9")
        form.addRow("Nazwa profilu:", self.name_edit)
        self.type_combo = QComboBox()
        self.type_combo.addItem("Release (stabilne)", "release")
        self.type_combo.addItem("Snapshot (testowe)", "snapshot")
        self.type_combo.currentIndexChanged.connect(self._populate_mc_versions)
        form.addRow("Typ wersji:", self.type_combo)
        self.ver_combo = QComboBox(); self.ver_combo.currentIndexChanged.connect(self._on_mc_version_changed)
        form.addRow("Wersja Minecrafta:", self.ver_combo)
        self.loader_combo = QComboBox()
        self.loader_combo.addItem("Vanilla (czysta gra)", "vanilla")
        self.loader_combo.addItem("Fabric (mody, Sodium, Iris...)", "fabric")
        if self.existing.get("loader") == "fabric":
            self.loader_combo.setCurrentIndex(1)
        self.loader_combo.currentIndexChanged.connect(self._on_loader_changed)
        form.addRow("Silnik / Loader:", self.loader_combo)
        self.fabric_ver_combo = QComboBox(); self.fabric_ver_combo.addItem("Najnowszy stabilny", "latest")
        form.addRow("Wersja Fabric:", self.fabric_ver_combo)
        max_steps = max(4, min(32, system_ram_mb // 512))
        rr = QHBoxLayout()
        self.ram_slider = QSlider(Qt.Orientation.Horizontal); self.ram_slider.setRange(2, max_steps)
        self.ram_lbl = QLabel("4.0 GB"); self.ram_lbl.setMinimumWidth(58)
        self.ram_slider.valueChanged.connect(lambda v: self.ram_lbl.setText(f"{v * 0.5:.1f} GB"))
        try: init_mb = core.parse_ram_to_mb(str(self.existing.get("ram", "4G")))
        except ValueError: init_mb = 4096
        self.ram_slider.setValue(max(2, min(max_steps, round(init_mb / 512))))
        rr.addWidget(self.ram_slider, 1); rr.addWidget(self.ram_lbl)
        form.addRow("RAM:", rr)
        self.server_edit = QLineEdit(self.existing.get("server", "")); self.server_edit.setPlaceholderText("opcjonalnie, np. mc.serwer.pl:25565")
        form.addRow("Auto-serwer:", self.server_edit)
        self.accent_combo = QComboBox()
        for hc, lbl in ACCENT_PRESETS:
            self.accent_combo.addItem(f"{lbl} ({hc})", hc)
        ia = self.accent_combo.findData(self.existing.get("accent", "#8b5cf6"))
        if ia >= 0: self.accent_combo.setCurrentIndex(ia)
        form.addRow("Kolor profilu:", self.accent_combo)
        self.isolated_cb = QCheckBox("Osobny katalog gry (polecane dla modów)")
        self.isolated_cb.setChecked(bool(self.existing.get("isolated", not self.editing)))
        form.addRow("", self.isolated_cb)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(lambda: self.accept() if self.name_edit.text().strip() else QMessageBox.warning(self, "Brak nazwy", "Wpisz nazwę profilu."))
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._populate_mc_versions()
        tv = self.existing.get("mc_version", "")
        if tv:
            idx = self.ver_combo.findData(tv)
            if idx < 0:
                self.type_combo.setCurrentIndex(1); self._populate_mc_versions(); idx = self.ver_combo.findData(tv)
            if idx >= 0: self.ver_combo.setCurrentIndex(idx)
        self._on_loader_changed()

    def _populate_mc_versions(self) -> None:
        want = self.type_combo.currentData()
        self.ver_combo.clear()
        entries = [v for v in self.manifest.get("versions", []) if v.get("type") == want]
        for v in entries[:150]: self.ver_combo.addItem(v["id"], v["id"])
        if not entries:
            fb = self.existing.get("mc_version") or "1.21.4"
            self.ver_combo.addItem(fb, fb)

    def _on_loader_changed(self) -> None:
        is_fab = self.loader_combo.currentData() == "fabric"
        self.fabric_ver_combo.setEnabled(is_fab)
        if is_fab: self._on_mc_version_changed()

    def _on_mc_version_changed(self) -> None:
        if self.loader_combo.currentData() != "fabric": return
        mv = self.ver_combo.currentData()
        if not mv or (self._fabric_worker and self._fabric_worker.isRunning()): return
        self._fabric_worker = FabricLoadersWorker(mv)
        self._fabric_worker.loaded.connect(self._on_fabric_loaded)
        self._fabric_worker.start()

    def _on_fabric_loaded(self, mc_ver: str, loaders: list[dict[str, Any]]) -> None:
        if mc_ver != self.ver_combo.currentData(): return
        saved = self.existing.get("loader_version", "")
        self.fabric_ver_combo.clear(); self.fabric_ver_combo.addItem("Najnowszy stabilny", "latest")
        for item in loaders[:20]:
            li = item.get("loader", {}); lv = str(li.get("version", ""))
            if lv: self.fabric_ver_combo.addItem(f"{lv}{' [stabilny]' if li.get('stable') else ''}", lv)
        if saved:
            idx = self.fabric_ver_combo.findData(saved)
            if idx >= 0: self.fabric_ver_combo.setCurrentIndex(idx)

    def get_profile(self, existing_ids: set[str]) -> dict[str, Any]:
        name = self.name_edit.text().strip()
        if self.editing:
            pid = self.existing["id"]
        else:
            base, n = core.slugify(name), 2
            pid = base
            while pid in existing_ids:
                pid = f"{base}-{n}"; n += 1
        gb = self.ram_slider.value() * 0.5
        ram_str = f"{int(gb)}G" if gb.is_integer() else f"{int(gb * 1024)}M"
        loader = self.loader_combo.currentData()
        prof = core.make_profile(
            profile_id=pid, name=name, mc_version=str(self.ver_combo.currentData() or ""),
            loader=loader, loader_version=str(self.fabric_ver_combo.currentData() or "latest") if loader == "fabric" else "",
            ram=ram_str, server=self.server_edit.text().strip(), accent=str(self.accent_combo.currentData() or "#8b5cf6"),
            isolated=self.isolated_cb.isChecked(), extra_jvm_args=self.existing.get("extra_jvm_args", ""),
            width=int(self.existing.get("width", 0) or 0), height=int(self.existing.get("height", 0) or 0),
        )
        if self.editing:
            prof["last_played"] = self.existing.get("last_played", "")
            prof["playtime_sec"] = int(self.existing.get("playtime_sec", 0))
        return prof


# ---------------------------------------------------------------------------
# Główne okno ProximV Launcher v5.0
# ---------------------------------------------------------------------------

PAGE_META = [
    ("Pulpit", "Uruchamiaj grę, sprawdzaj serwer i zarządzaj profilem"),
    ("Konta offline", "Dodawaj własne nicki, skiny PNG i przełączaj jednym klikiem"),
    ("Profile i instancje", "Osobne wersje Vanilla / Fabric, RAM i izolowane katalogi"),
    ("Wersje i historia", "Wszystkie wersje Minecrafta, historia zmian i changelog launchera"),
    ("Mody i dodatki", "Mody, shadery, resourcepacki i instalacja 1-klik z Modrinth"),
    ("Światy i screenshoty", "Kopie zapasowe .zip oraz galeria zrzutów ekranu"),
    ("Motywy i wygląd", "12 motywów na żywo, animacja startowa i efekty UI"),
    ("Konsola i logi", "Podświetlane logi uruchamiania i gry z filtrowaniem"),
    ("Ustawienia", "Java, flagi JVM, rozdzielczość, opcje gry i system"),
]

NAV_DEFS = [
    ("START", [("Graj", "play", 0)]),
    ("ZARZĄDZANIE", [("Konta", "users", 1), ("Profile", "layers", 2), ("Wersje", "history", 3), ("Mody", "puzzle", 4), ("Światy", "globe", 5)]),
    ("SYSTEM", [("Motywy", "palette", 6), ("Konsola", "terminal", 7), ("Ustawienia", "settings", 8)]),
]


class LauncherWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.cfg: dict[str, Any] = core.load_config()
        self.profiles: list[dict[str, Any]] = core.load_profiles(self.cfg)
        self.manifest: dict[str, Any] = {}
        self.system_ram_mb: int = core.detect_system_ram_mb()
        self.theme_key: str = str(self.cfg.get("theme", "aurora"))
        if self.theme_key not in THEMES:
            self.theme_key = "aurora"

        self._manifest_worker: ManifestWorker | None = None
        self._install_worker: InstallWorker | None = None
        self._game_runner: GameRunner | None = None
        self._ping_worker: ServerPingWorker | None = None
        self._mod_search_worker: ModSearchWorker | None = None
        self._mod_install_worker: ModInstallWorker | None = None
        self._mod_icon_worker: ModIconLoaderWorker | None = None
        self._fps_pack_worker: FpsPackWorker | None = None
        self._modrinth_icon_labels: dict[str, QLabel] = {}
        self._modrinth_titles: dict[str, str] = {}
        self._launch_after_install = False
        self._console_all_lines: list[str] = []
        self._hero_status = ("GOTOWY", "#4ade80")
        self.has_gamemode = core.detect_mojang_os() == "linux" and shutil.which("gamemoderun") is not None
        self.has_mangohud = core.detect_mojang_os() == "linux" and shutil.which("mangohud") is not None

        self.setWindowTitle(f"ProximV Launcher v{core.LAUNCHER_VERSION} — by {core.LAUNCHER_CREATOR}")
        self.setMinimumSize(1080, 720)
        self.resize(1240, 800)
        if ICON_PATH.exists():
            self.setWindowIcon(QIcon(str(ICON_PATH)))

        self._build_ui()
        self._apply_theme(self.theme_key, save=False)
        self._sync_ui_from_state()
        self._refresh_java_status()
        self._setup_shortcuts()
        self._log(
            f"[INFO] ProximV Launcher v{core.LAUNCHER_VERSION} gotowy "
            f"({core.platform_display_name()} {core.detect_host_arch()}, RAM: {self.system_ram_mb / 1024:.1f} GB)"
        )
        self._fetch_manifest(refresh=False)

        self._anim_timer = QTimer(self)
        self._anim_timer.setInterval(55)
        self._anim_tick_count = 0
        self._anim_timer.timeout.connect(self._on_ambient_tick)
        if self.cfg.get("animations", True):
            self._anim_timer.start()

        self._intro_played = False
        self._splash: SplashIntroOverlay | None = None
        self._update_check_worker: UpdateCheckWorker | None = None
        self._update_install_worker: UpdateInstallWorker | None = None
        self._pending_update: dict[str, Any] | None = None
        self._manual_update_check = False

        if self.cfg.get("auto_check_updates", True) and os.environ.get("PROXIMV_NO_UPDATE_CHECK") != "1":
            QTimer.singleShot(2600, lambda: self._check_for_updates(manual=False))

    def _on_ambient_tick(self) -> None:
        self._anim_tick_count += 1
        self.hero.tick()
        if self._anim_tick_count % 2 == 0:
            self.stage.tick()

    def showEvent(self, event: Any) -> None:
        super().showEvent(event)
        if not self._intro_played:
            self._intro_played = True
            style = str(self.cfg.get("intro_style", "aurora"))
            if (
                self.cfg.get("animations", True)
                and style != "off"
                and os.environ.get("PROXIMV_NO_INTRO") != "1"
            ):
                QTimer.singleShot(0, lambda s=style: self._play_intro(s))

    def _play_intro(self, style_name: str | None = None) -> None:
        style = style_name or str(self.cfg.get("intro_style", "aurora"))
        if style == "off":
            style = "aurora"
        if self._splash is not None:
            try:
                self._splash.skip()
            except RuntimeError:
                pass
            self._splash = None
        splash = SplashIntroOverlay(self, theme_key=self.theme_key, style_name=style)
        self._splash = splash
        splash.finished.connect(self._on_intro_finished)
        splash.start()

    def _on_intro_finished(self) -> None:
        self._splash = None
        if self.cfg.get("animations", True) and self.isVisible():
            self.top_header.set_text(
                PAGE_META[self.stack.currentIndex()][0],
                PAGE_META[self.stack.currentIndex()][1],
                direction=1,
                animate=True,
            )
            self.nav_indicator.move_to_button(self.nav_buttons[self.stack.currentIndex()], animate=True)

    def _active_profile(self) -> dict[str, Any]:
        aid = self.cfg.get("active_profile", "default")
        for p in self.profiles:
            if p.get("id") == aid:
                return p
        return self.profiles[0]

    def _base_dir(self) -> Path:
        return Path(self.cfg.get("game_dir") or core.DEFAULT_GAME_DIR).expanduser()

    def _active_game_dir(self) -> Path:
        return core.profile_game_dir(self._active_profile(), self._base_dir())

    def _active_mods_dir(self) -> Path:
        return self._active_game_dir() / "mods"

    # --- UI ---

    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(self._build_sidebar())

        self.stage = AmbientStage()
        stage_layout = QVBoxLayout(self.stage)
        stage_layout.setContentsMargins(0, 0, 0, 0)
        stage_layout.setSpacing(0)
        stage_layout.addWidget(self._build_topbar())

        self.stack = AnimatedStackedWidget()
        self.stack.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.stack.animations_enabled = bool(self.cfg.get("animations", True))
        self.stack.transition_style = str(self.cfg.get("transition", "slide"))
        self.stack.addWidget(self._build_home_page())      # 0
        self.stack.addWidget(self._build_accounts_page())  # 1
        self.stack.addWidget(self._build_profiles_page())  # 2
        self.stack.addWidget(self._build_versions_page())  # 3
        self.stack.addWidget(self._build_mods_page())      # 4
        self.stack.addWidget(self._build_worlds_page())    # 5
        self.stack.addWidget(self._build_themes_page())    # 6
        self.stack.addWidget(self._build_console_page())   # 7
        self.stack.addWidget(self._build_settings_page())  # 8
        stage_layout.addWidget(self.stack, 1)
        outer.addWidget(self.stage, 1)

        # Delikatna fala świetlna na głównym oknie przy zmianie motywu
        self._theme_flash = 0.0
        self._theme_flash_anim = QVariantAnimation(self)
        self._theme_flash_anim.setDuration(380)
        self._theme_flash_anim.setStartValue(0.0)
        self._theme_flash_anim.setEndValue(1.0)
        self._theme_flash_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._theme_flash_anim.valueChanged.connect(self._on_theme_flash_step)

    def _build_topbar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("topBar")
        bar.setFixedHeight(62)
        hl = QHBoxLayout(bar)
        hl.setContentsMargins(24, 0, 24, 0)
        hl.setSpacing(8)

        self.top_header = AnimatedTopTitle(PAGE_META[0][0], PAGE_META[0][1])
        self.top_header.setMinimumWidth(160)
        hl.addWidget(self.top_header, 1)

        self.search_cmd_btn = QPushButton("  Szukaj")
        self.search_cmd_btn.setObjectName("searchPill")
        self.search_cmd_btn.setFixedHeight(30)
        self.search_cmd_btn.setMinimumWidth(98)
        self.search_cmd_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.search_cmd_btn.setToolTip("Otwórz paletę szybkich poleceń (Ctrl+K)")
        self.search_cmd_btn.clicked.connect(self._open_command_palette)
        hl.addWidget(self.search_cmd_btn)

        self.discord_top_btn = QPushButton("  Discord")
        self.discord_top_btn.setObjectName("discordPill")
        self.discord_top_btn.setFixedHeight(30)
        self.discord_top_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.discord_top_btn.setToolTip(f"Discord twórcy ({core.LAUNCHER_CREATOR}): {core.LAUNCHER_DISCORD_URL}")
        self.discord_top_btn.clicked.connect(self._open_discord)
        hl.addWidget(self.discord_top_btn)

        self.theme_pill_btn = QPushButton("Aurora Violet")
        self.theme_pill_btn.setObjectName("ghostPill")
        self.theme_pill_btn.setFixedHeight(30)
        self.theme_pill_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_pill_btn.setToolTip("Otwórz galerię motywów")
        self.theme_pill_btn.clicked.connect(lambda: self._switch_page(6))
        hl.addWidget(self.theme_pill_btn)

        self.top_rand_btn = QPushButton("Losuj")
        self.top_rand_btn.setObjectName("ghostPill")
        self.top_rand_btn.setFixedHeight(30)
        self.top_rand_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.top_rand_btn.setToolTip("Wylosuj inny motyw")
        self.top_rand_btn.clicked.connect(self._random_theme)
        hl.addWidget(self.top_rand_btn)

        self.update_pill_btn = QPushButton("  Aktualizacja")
        self.update_pill_btn.setObjectName("accentBtn")
        self.update_pill_btn.setFixedHeight(30)
        self.update_pill_btn.setStyleSheet("padding: 4px 10px; border-radius: 14px; font-size: 12px;")
        self.update_pill_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.update_pill_btn.setVisible(False)
        self.update_pill_btn.clicked.connect(self._open_update_dialog)
        hl.addWidget(self.update_pill_btn)

        self.java_pill = QLabel("Java: ...")
        self.java_pill.setObjectName("pillWarn")
        self.java_pill.setFixedHeight(30)
        self.java_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hl.addWidget(self.java_pill, 0, Qt.AlignmentFlag.AlignVCenter)
        return bar

    def _build_sidebar(self) -> QWidget:
        sb = SidebarPanel()
        sb.setObjectName("sidebar")
        sb.setFixedWidth(236)
        self._sidebar_widget = sb
        layout = QVBoxLayout(sb)
        layout.setContentsMargins(14, 18, 14, 14)
        layout.setSpacing(4)

        brand = QHBoxLayout()
        brand.setSpacing(10)
        if ICON_PATH.exists():
            self.brand_icon_box = QLabel()
            self.brand_icon_box.setFixedSize(44, 44)
            self.brand_icon_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.brand_icon_box.setPixmap(QIcon(str(ICON_PATH)).pixmap(34, 34))
            brand.addWidget(self.brand_icon_box)
        bt = QVBoxLayout()
        bt.setSpacing(1)
        t = QLabel("ProximV")
        t.setStyleSheet("font-size: 21px; font-weight: 800; letter-spacing: -0.2px;")
        self.brand_ver_lbl = QLabel(f"v{core.LAUNCHER_VERSION}  •  by {core.LAUNCHER_CREATOR}")
        self.brand_ver_lbl.setStyleSheet("font-size: 9px; font-weight: 800; letter-spacing: 0.9px;")
        bt.addWidget(t)
        bt.addWidget(self.brand_ver_lbl)
        brand.addLayout(bt)
        brand.addStretch()
        layout.addLayout(brand)
        layout.addSpacing(12)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons: dict[int, QPushButton] = {}
        self.nav_icon_names: dict[int, str] = {}

        for group_title, items in NAV_DEFS:
            gl = QLabel(group_title)
            gl.setObjectName("navGroup")
            layout.addWidget(gl)
            for label, icon_name, idx in items:
                btn = QPushButton(f"  {label}")
                btn.setObjectName("navBtn")
                btn.setCheckable(True)
                btn.setIconSize(QSize(18, 18))
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _c=False, i=idx: self._switch_page(i))
                self.nav_group.addButton(btn, idx)
                layout.addWidget(btn)
                self.nav_buttons[idx] = btn
                self.nav_icon_names[idx] = icon_name
        self.nav_buttons[0].setChecked(True)

        layout.addStretch()

        # Karta twórcy i Discorda
        self.creator_btn = QPushButton()
        self.creator_btn.setObjectName("creatorCard")
        self.creator_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.creator_btn.setToolTip(f"Dołącz na Discord twórcy {core.LAUNCHER_CREATOR}\n{core.LAUNCHER_DISCORD_URL}")
        self.creator_btn.clicked.connect(self._open_discord)
        crl = QHBoxLayout(self.creator_btn)
        crl.setContentsMargins(9, 6, 9, 6)
        crl.setSpacing(9)
        self.creator_discord_icon = QLabel()
        self.creator_discord_icon.setFixedSize(28, 28)
        self.creator_discord_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.creator_discord_icon.setStyleSheet("background-color: #5865f2; border-radius: 8px;")
        crl.addWidget(self.creator_discord_icon)
        cri = QVBoxLayout()
        cri.setSpacing(0)
        cr_title = QLabel(f"Twórca: {core.LAUNCHER_CREATOR}")
        cr_title.setStyleSheet("font-size: 11px; font-weight: 700; color: #e6e9ff;")
        cr_sub = QLabel("Dołącz na Discord ↗")
        cr_sub.setStyleSheet("font-size: 10px; color: #9ea8ff; font-weight: 600;")
        cri.addWidget(cr_title)
        cri.addWidget(cr_sub)
        crl.addLayout(cri, 1)
        self.creator_btn.setMinimumHeight(44)
        layout.addWidget(self.creator_btn)
        layout.addSpacing(4)

        self.player_chip = QPushButton()
        self.player_chip.setObjectName("playerChip")
        self.player_chip.setCursor(Qt.CursorShape.PointingHandCursor)
        self.player_chip.setToolTip("Kliknij, aby szybko przełączyć konto")
        self.player_chip.clicked.connect(self._open_quick_account_menu)
        pl = QHBoxLayout(self.player_chip)
        pl.setContentsMargins(8, 6, 10, 6)
        pl.setSpacing(10)
        self.sidebar_avatar = PixelAvatar(36, radius=9)
        pl.addWidget(self.sidebar_avatar)
        pi = QVBoxLayout()
        pi.setSpacing(1)
        self.sidebar_nick = QLabel("Steve")
        self.sidebar_nick.setStyleSheet("font-weight: 700; font-size: 13px;")
        self.sidebar_tag = QLabel("● Offline  ▾")
        self.sidebar_tag.setStyleSheet("font-size: 11px; color: #4ade80;")
        pi.addWidget(self.sidebar_nick)
        pi.addWidget(self.sidebar_tag)
        pl.addLayout(pi, 1)
        self.player_chip.setMinimumHeight(54)
        layout.addWidget(self.player_chip)
        self.nav_indicator = NavIndicator(sb)
        QTimer.singleShot(0, lambda: self.nav_indicator.move_to_button(self.nav_buttons[0], animate=False))
        return sb

    def _transparent_page(self) -> QWidget:
        w = QWidget()
        w.setObjectName("transparentPage")
        return w

    def _build_home_page(self) -> QWidget:
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(12)

        self.hero = HeroBanner()
        self.hero.setFixedHeight(268)
        self.hero.skin_clicked.connect(lambda: self._pick_skin(str(self.cfg.get("username", "Steve"))))
        layout.addWidget(self.hero, 0)

        # Podwyższony Launch Dock z wbudowanym paskiem postępu
        dock = QWidget()
        dock.setObjectName("dockCard")
        dock_v = QVBoxLayout(dock)
        dock_v.setContentsMargins(16, 11, 16, 10)
        dock_v.setSpacing(8)

        dl = QHBoxLayout()
        dl.setSpacing(12)

        pbox = QVBoxLayout(); pbox.setSpacing(4)
        plbl = QLabel("PROFIL"); plbl.setObjectName("sectionTitle")
        self.home_profile_combo = QComboBox()
        self.home_profile_combo.setMinimumWidth(220)
        self.home_profile_combo.currentIndexChanged.connect(self._on_home_profile_changed)
        pbox.addWidget(plbl); pbox.addWidget(self.home_profile_combo)
        dl.addLayout(pbox, 2)

        abox = QVBoxLayout(); abox.setSpacing(4)
        albl = QLabel("KONTO OFFLINE"); albl.setObjectName("sectionTitle")
        arow = QHBoxLayout(); arow.setSpacing(6)
        self.home_account_combo = QComboBox(); self.home_account_combo.setMinimumWidth(160)
        self.home_account_combo.currentIndexChanged.connect(self._on_home_account_changed)
        plus_acct = QPushButton("+"); plus_acct.setFixedSize(38, 36)
        plus_acct.setToolTip("Zarządzaj kontami")
        plus_acct.clicked.connect(lambda: self._switch_page(1))
        arow.addWidget(self.home_account_combo, 1); arow.addWidget(plus_acct)
        abox.addWidget(albl); abox.addLayout(arow)
        dl.addLayout(abox, 2)

        self.install_btn = QPushButton("  Zainstaluj")
        self.install_btn.setMinimumHeight(48)
        self.install_btn.setIconSize(QSize(16, 16))
        self.install_btn.clicked.connect(lambda: self._start_install(launch_after=False))
        dl.addWidget(self.install_btn)

        self.play_btn = QPushButton("  GRAJ")
        self.play_btn.setObjectName("playBtn")
        self.play_btn.setMinimumWidth(178)
        self.play_btn.setMinimumHeight(48)
        self.play_btn.setIconSize(QSize(16, 16))
        self.play_btn.clicked.connect(self._on_play_clicked)
        dl.addWidget(self.play_btn)
        dock_v.addLayout(dl)

        # Wbudowany pasek statusu i postępu
        srow = QHBoxLayout()
        self.status_lbl = QLabel("Gotowy."); self.status_lbl.setObjectName("muted")
        self.uuid_lbl = QLabel("UUID: —"); self.uuid_lbl.setObjectName("muted")
        srow.addWidget(self.status_lbl, 1); srow.addWidget(self.uuid_lbl)
        dock_v.addLayout(srow)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100); self.progress_bar.setValue(0); self.progress_bar.setFormat("%p%")
        dock_v.addWidget(self.progress_bar)
        layout.addWidget(dock)

        # 4 kafelki statystyk z ikonami SVG
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self.stat_version = StatCard("cube", "WERSJA / SILNIK", "—")
        self.stat_ram = StatCard("cpu", "PRZYDZIELONY RAM", "4G")
        self.stat_mods = StatCard("puzzle", "AKTYWNE MODY", "0")
        self.stat_playtime = StatCard("clock", "CZAS GRY", "< 1 min")
        for sc in (self.stat_version, self.stat_ram, self.stat_mods, self.stat_playtime):
            stats_row.addWidget(sc, 1)
        layout.addLayout(stats_row)

        # Dolna sekcja bento (wypełnia okno 1240x800 idealnie bez pustej przestrzeni!)
        bento = QHBoxLayout()
        bento.setSpacing(12)

        # Lewa karta: Serwer SLP + Szybkie akcje 2x2
        left_card = QWidget(); left_card.setObjectName("card")
        ll = QVBoxLayout(left_card)
        ll.setContentsMargins(16, 14, 16, 14)
        ll.setSpacing(11)

        srv_h = QHBoxLayout()
        srv_t = QLabel("SERWER & STATUS NA ŻYWO"); srv_t.setObjectName("sectionTitle")
        srv_h.addWidget(srv_t); srv_h.addStretch()
        self.ping_pill = QLabel("—"); self.ping_pill.setObjectName("pillAccent"); self.ping_pill.setVisible(False)
        srv_h.addWidget(self.ping_pill)
        ll.addLayout(srv_h)

        srv_row = QHBoxLayout(); srv_row.setSpacing(8)
        self.quick_server_edit = QLineEdit()
        self.quick_server_edit.setPlaceholderText("np. play.example.com:25565")
        self.quick_server_edit.returnPressed.connect(self._ping_server)
        self.fav_srv_btn = QPushButton("★")
        self.fav_srv_btn.setFixedWidth(38)
        self.fav_srv_btn.setToolTip("Ulubione serwery (zapisz lub wybierz)")
        self.fav_srv_btn.clicked.connect(self._open_favorite_servers_menu)
        self.ping_btn = QPushButton("  Sprawdź")
        self.ping_btn.setIconSize(QSize(15, 15))
        self.ping_btn.clicked.connect(self._ping_server)
        srv_row.addWidget(self.quick_server_edit, 1); srv_row.addWidget(self.fav_srv_btn); srv_row.addWidget(self.ping_btn)
        ll.addLayout(srv_row)

        qa_t = QLabel("SZYBKIE AKCJE"); qa_t.setObjectName("sectionTitle")
        ll.addWidget(qa_t)

        qa_grid = QGridLayout(); qa_grid.setSpacing(8)
        self.qa_skin = QPushButton("  Zmień skin")
        self.qa_skin.setObjectName("quickTile"); self.qa_skin.setIconSize(QSize(16, 16))
        self.qa_skin.clicked.connect(lambda: self._pick_skin(str(self.cfg.get("username", "Steve"))))
        self.qa_dir = QPushButton("  Folder gry")
        self.qa_dir.setObjectName("quickTile"); self.qa_dir.setIconSize(QSize(16, 16))
        self.qa_dir.clicked.connect(lambda: self._open_dir(self._active_game_dir()))
        self.qa_mods = QPushButton("  Folder modów")
        self.qa_mods.setObjectName("quickTile"); self.qa_mods.setIconSize(QSize(16, 16))
        self.qa_mods.clicked.connect(lambda: self._open_dir(self._active_mods_dir()))
        self.qa_fps = QPushButton("  Mega FPS (40)")
        self.qa_fps.setObjectName("quickTile"); self.qa_fps.setIconSize(QSize(16, 16))
        self.qa_fps.clicked.connect(self._install_fps_pack)
        self.qa_opts = QPushButton("  Opcje gry")
        self.qa_opts.setObjectName("quickTile"); self.qa_opts.setIconSize(QSize(16, 16))
        self.qa_opts.clicked.connect(self._open_mc_options_dialog)
        self.qa_crash = QPushButton("  Ostatni crash")
        self.qa_crash.setObjectName("quickTile"); self.qa_crash.setIconSize(QSize(16, 16))
        self.qa_crash.clicked.connect(self._open_latest_crash)
        for btn, r, c in (
            (self.qa_skin, 0, 0), (self.qa_dir, 0, 1), (self.qa_mods, 0, 2),
            (self.qa_fps, 1, 0), (self.qa_opts, 1, 1), (self.qa_crash, 1, 2),
        ):
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            qa_grid.addWidget(btn, r, c)
        ll.addLayout(qa_grid)
        bento.addWidget(left_card, 3)

        # Prawa karta: Podgląd ostatnich logów
        right_card = QWidget(); right_card.setObjectName("card")
        rl = QVBoxLayout(right_card)
        rl.setContentsMargins(16, 14, 16, 14)
        rl.setSpacing(8)
        rh = QHBoxLayout()
        rt = QLabel("OSTATNIA AKTYWNOŚĆ"); rt.setObjectName("sectionTitle")
        self.mini_log_badge = QLabel("0 linii")
        self.mini_log_badge.setObjectName("pillAccent")
        rh.addWidget(rt); rh.addSpacing(6); rh.addWidget(self.mini_log_badge); rh.addStretch()
        open_con = QPushButton("Konsola →")
        open_con.setObjectName("ghostPill")
        open_con.setCursor(Qt.CursorShape.PointingHandCursor)
        open_con.clicked.connect(lambda: self._switch_page(7))
        rh.addWidget(open_con)
        rl.addLayout(rh)

        self.mini_console = QPlainTextEdit()
        self.mini_console.setReadOnly(True)
        self.mini_console.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.mini_console.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.mini_console.setMinimumHeight(96)
        self.mini_console.setMaximumHeight(130)
        mono = QFont("Monospace"); mono.setStyleHint(QFont.StyleHint.TypeWriter); mono.setPointSize(9)
        self.mini_console.setFont(mono)
        self._mini_hl = LogHighlighter(self.mini_console.document())
        rl.addWidget(self.mini_console, 1)
        bento.addWidget(right_card, 2)

        layout.addLayout(bento, 1)
        return page

    def _build_accounts_page(self) -> QWidget:
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        head = QHBoxLayout()
        self.accounts_count_pill = QLabel("1 konto"); self.accounts_count_pill.setObjectName("pillAccent")
        head.addWidget(QLabel("Dodaj kilka własnych nicków i przypisz każdemu własny skin PNG."))
        head.addStretch(); head.addWidget(self.accounts_count_pill)
        layout.addLayout(head)

        add_card = QWidget(); add_card.setObjectName("card")
        al = QHBoxLayout(add_card); al.setContentsMargins(14, 12, 14, 12); al.setSpacing(10)
        self.new_acct_nick = QLineEdit(); self.new_acct_nick.setMaxLength(16)
        self.new_acct_nick.setPlaceholderText("Nowy nick (np. ProximAlt)")
        self.new_acct_nick.returnPressed.connect(self._quick_add_account)
        self.new_acct_tag = QLineEdit(); self.new_acct_tag.setPlaceholderText("Etykieta (np. PvP, Survival, Alt)")
        self.new_acct_tag.returnPressed.connect(self._quick_add_account)
        add_btn = QPushButton("+ Dodaj i przełącz"); add_btn.setObjectName("accentBtn")
        add_btn.clicked.connect(self._quick_add_account)
        al.addWidget(self.new_acct_nick, 2); al.addWidget(self.new_acct_tag, 2); al.addWidget(add_btn)
        layout.addWidget(add_card)

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.accounts_container = self._transparent_page()
        self.accounts_grid = QGridLayout(self.accounts_container)
        self.accounts_grid.setContentsMargins(0, 0, 6, 0); self.accounts_grid.setSpacing(12)
        scroll.setWidget(self.accounts_container)
        layout.addWidget(scroll, 1)
        return page

    def _build_profiles_page(self) -> QWidget:
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20); layout.setSpacing(14)

        head = QHBoxLayout()
        sub = QLabel("Każdy profil może mieć inną wersję Minecrafta, silnik Fabric/Vanilla i RAM."); sub.setObjectName("muted")
        imp_btn = QPushButton("Importuj JSON"); imp_btn.clicked.connect(self._import_profile)
        ref_btn = QPushButton("↻ Odśwież wersje"); ref_btn.clicked.connect(lambda: self._fetch_manifest(refresh=True))
        new_btn = QPushButton("+ Nowy profil"); new_btn.setObjectName("accentBtn"); new_btn.clicked.connect(self._create_profile)
        head.addWidget(sub); head.addStretch(); head.addWidget(imp_btn); head.addWidget(ref_btn); head.addWidget(new_btn)
        layout.addLayout(head)

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.profiles_container = self._transparent_page()
        self.profiles_layout = QVBoxLayout(self.profiles_container)
        self.profiles_layout.setContentsMargins(0, 0, 6, 0); self.profiles_layout.setSpacing(10)
        scroll.setWidget(self.profiles_container)
        layout.addWidget(scroll, 1)
        return page

    def _build_versions_page(self) -> QWidget:
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(12)

        tabs = QTabWidget()

        # Tab 1: Wszystkie wersje MC
        all_tab = QWidget()
        al = QVBoxLayout(all_tab)
        al.setContentsMargins(14, 14, 14, 14)
        al.setSpacing(10)

        frow = QHBoxLayout()
        frow.setSpacing(8)
        self.ver_search_edit = QLineEdit()
        self.ver_search_edit.setPlaceholderText("Szukaj wersji (np. 1.21.4, 1.8.9, 1.12.2, b1.7.3, a1.2, 24w)...")
        self.ver_search_edit.textChanged.connect(self._render_all_versions)
        self.ver_filter_combo = QComboBox()
        self.ver_filter_combo.addItem("Release (stabilne)", "release")
        self.ver_filter_combo.addItem("Wszystkie", "all")
        self.ver_filter_combo.addItem("Snapshoty", "snapshot")
        self.ver_filter_combo.addItem("Old Beta", "old_beta")
        self.ver_filter_combo.addItem("Old Alpha", "old_alpha")
        self.ver_filter_combo.addItem("Zainstalowane", "installed")
        self.ver_filter_combo.setMinimumWidth(165)
        self.ver_filter_combo.currentIndexChanged.connect(self._render_all_versions)
        self.ver_count_pill = QLabel("0 wersji")
        self.ver_count_pill.setObjectName("pillAccent")
        ver_ref_btn = QPushButton("↻ Odśwież")
        ver_ref_btn.clicked.connect(lambda: self._fetch_manifest(refresh=True))
        frow.addWidget(self.ver_search_edit, 1)
        frow.addWidget(self.ver_filter_combo)
        frow.addWidget(self.ver_count_pill)
        frow.addWidget(ver_ref_btn)
        al.addLayout(frow)

        self.versions_scroll = QScrollArea()
        self.versions_scroll.setWidgetResizable(True)
        self.versions_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.versions_list_container = self._transparent_page()
        self.versions_list_layout = QVBoxLayout(self.versions_list_container)
        self.versions_list_layout.setContentsMargins(0, 0, 6, 0)
        self.versions_list_layout.setSpacing(8)
        self.versions_scroll.setWidget(self.versions_list_container)
        al.addWidget(self.versions_scroll, 1)
        tabs.addTab(all_tab, "Wszystkie wersje MC")

        # Tab 2: Historia Minecrafta
        mch_tab = QWidget()
        mcl = QVBoxLayout(mch_tab)
        mcl.setContentsMargins(14, 14, 14, 14)
        mcscroll = QScrollArea()
        mcscroll.setWidgetResizable(True)
        mcscroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.mc_history_container = self._transparent_page()
        self.mc_history_layout = QVBoxLayout(self.mc_history_container)
        self.mc_history_layout.setContentsMargins(0, 0, 6, 0)
        self.mc_history_layout.setSpacing(9)
        mcscroll.setWidget(self.mc_history_container)
        mcl.addWidget(mcscroll, 1)
        tabs.addTab(mch_tab, "Historia Minecrafta")

        # Tab 3: Historia ProximV Launchera
        lh_tab = QWidget()
        ll = QVBoxLayout(lh_tab)
        ll.setContentsMargins(14, 14, 14, 14)
        lscroll = QScrollArea()
        lscroll.setWidgetResizable(True)
        lscroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.launcher_history_container = self._transparent_page()
        self.launcher_history_layout = QVBoxLayout(self.launcher_history_container)
        self.launcher_history_layout.setContentsMargins(0, 0, 6, 0)
        self.launcher_history_layout.setSpacing(10)
        lscroll.setWidget(self.launcher_history_container)
        ll.addWidget(lscroll, 1)
        tabs.addTab(lh_tab, "Historia Launchera (v1–v7)")

        layout.addWidget(tabs, 1)
        attach_tab_animation(tabs, lambda: bool(self.cfg.get("animations", True)), lambda: THEMES[self.theme_key]["accent"], lambda: THEMES[self.theme_key]["card"])
        return page

    def _build_mods_page(self) -> QWidget:
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20); layout.setSpacing(12)

        head = QHBoxLayout()
        self.mods_profile_badge = QLabel("Profil"); self.mods_profile_badge.setObjectName("pillAccent")
        self.fps_pack_btn = QPushButton(f"  Mega Zestaw FPS ({len(core.FPS_BOOST_MODS_CATALOG)})")
        self.fps_pack_btn.setObjectName("accentBtn")
        self.fps_pack_btn.setToolTip("Wybierz i zainstaluj nawet 40 modów optymalizacyjnych z Modrinth (Fabric)")
        self.fps_pack_btn.clicked.connect(self._install_fps_pack)
        open_btn = QPushButton("Otwórz folder mods"); open_btn.clicked.connect(lambda: self._open_dir(self._active_mods_dir()))
        head.addWidget(self.mods_profile_badge); head.addStretch(); head.addWidget(self.fps_pack_btn); head.addWidget(open_btn)
        layout.addLayout(head)

        tabs = QTabWidget()
        local_tab = QWidget()
        ll = QVBoxLayout(local_tab); ll.setContentsMargins(14, 14, 14, 14); ll.setSpacing(10)

        lscroll = QScrollArea(); lscroll.setWidgetResizable(True)
        lscroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.local_mods_container = self._transparent_page()
        self.local_mods_layout = QVBoxLayout(self.local_mods_container)
        self.local_mods_layout.setContentsMargins(0, 0, 6, 0); self.local_mods_layout.setSpacing(8)
        lscroll.setWidget(self.local_mods_container)
        ll.addWidget(lscroll, 1)

        lrow = QHBoxLayout()
        b_add = QPushButton("+ Dodaj plik .jar"); b_add.setObjectName("accentBtn"); b_add.clicked.connect(self._add_local_mod_jar)
        b_exp = QPushButton("Eksportuj listę .txt"); b_exp.clicked.connect(self._export_mods_txt)
        self.local_mods_count_lbl = QLabel("0 modów"); self.local_mods_count_lbl.setObjectName("muted")
        b_ref = QPushButton("↻ Odśwież"); b_ref.clicked.connect(self._refresh_local_mods)
        lrow.addWidget(b_add); lrow.addWidget(b_exp); lrow.addSpacing(8); lrow.addWidget(self.local_mods_count_lbl); lrow.addStretch(); lrow.addWidget(b_ref)
        ll.addLayout(lrow); tabs.addTab(local_tab, "Zainstalowane mody")

        mr_tab = QWidget()
        ml = QVBoxLayout(mr_tab); ml.setContentsMargins(14, 14, 14, 14); ml.setSpacing(10)
        srow = QHBoxLayout(); srow.setSpacing(8)
        self.modrinth_type_combo = QComboBox()
        self.modrinth_type_combo.addItem("Mody", "mod")
        self.modrinth_type_combo.addItem("Shadery", "shader")
        self.modrinth_type_combo.addItem("Resourcepacki", "resourcepack")
        self.modrinth_type_combo.setMinimumWidth(135)
        self.modrinth_query = QLineEdit(); self.modrinth_query.setPlaceholderText("Szukaj na Modrinth (np. Sodium, Complementary, Faithful)...")
        self.modrinth_query.returnPressed.connect(self._search_modrinth)
        sbtn = QPushButton("Szukaj"); sbtn.setObjectName("accentBtn"); sbtn.clicked.connect(self._search_modrinth)
        srow.addWidget(self.modrinth_type_combo); srow.addWidget(self.modrinth_query, 1); srow.addWidget(sbtn); ml.addLayout(srow)
        self.modrinth_status = QLabel("Wyszukaj mody, shadery lub resourcepacki z Modrinth. Ikony ładują się automatycznie."); self.modrinth_status.setObjectName("muted")
        ml.addWidget(self.modrinth_status)

        mscroll = QScrollArea(); mscroll.setWidgetResizable(True)
        mscroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.modrinth_container = self._transparent_page()
        self.modrinth_layout = QVBoxLayout(self.modrinth_container)
        self.modrinth_layout.setContentsMargins(0, 0, 6, 0); self.modrinth_layout.setSpacing(8)
        mscroll.setWidget(self.modrinth_container)
        ml.addWidget(mscroll, 1)
        tabs.addTab(mr_tab, "Pobierz z Modrinth")

        # Zakładka 3: Resourcepacki
        rp_tab = QWidget()
        rpl = QVBoxLayout(rp_tab); rpl.setContentsMargins(14, 14, 14, 14); rpl.setSpacing(10)
        rpscroll = QScrollArea(); rpscroll.setWidgetResizable(True)
        rpscroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.rp_container = self._transparent_page()
        self.rp_layout = QVBoxLayout(self.rp_container)
        self.rp_layout.setContentsMargins(0, 0, 6, 0); self.rp_layout.setSpacing(8)
        rpscroll.setWidget(self.rp_container); rpl.addWidget(rpscroll, 1)
        rprow = QHBoxLayout()
        rp_add = QPushButton("+ Dodaj .zip"); rp_add.setObjectName("accentBtn"); rp_add.clicked.connect(lambda: self._add_pack_zip("resourcepacks"))
        rp_open = QPushButton("Otwórz folder"); rp_open.clicked.connect(lambda: self._open_dir(self._active_game_dir() / "resourcepacks"))
        rp_ref = QPushButton("↻ Odśwież"); rp_ref.clicked.connect(self._refresh_packs)
        rprow.addWidget(rp_add); rprow.addWidget(rp_open); rprow.addStretch(); rprow.addWidget(rp_ref)
        rpl.addLayout(rprow)
        tabs.addTab(rp_tab, "Resourcepacki")

        # Zakładka 4: Shadery
        sh_tab = QWidget()
        shl = QVBoxLayout(sh_tab); shl.setContentsMargins(14, 14, 14, 14); shl.setSpacing(10)
        shscroll = QScrollArea(); shscroll.setWidgetResizable(True)
        shscroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.sh_container = self._transparent_page()
        self.sh_layout = QVBoxLayout(self.sh_container)
        self.sh_layout.setContentsMargins(0, 0, 6, 0); self.sh_layout.setSpacing(8)
        shscroll.setWidget(self.sh_container); shl.addWidget(shscroll, 1)
        shrow = QHBoxLayout()
        sh_add = QPushButton("+ Dodaj .zip"); sh_add.setObjectName("accentBtn"); sh_add.clicked.connect(lambda: self._add_pack_zip("shaderpacks"))
        sh_open = QPushButton("Otwórz folder"); sh_open.clicked.connect(lambda: self._open_dir(self._active_game_dir() / "shaderpacks"))
        sh_ref = QPushButton("↻ Odśwież"); sh_ref.clicked.connect(self._refresh_packs)
        shrow.addWidget(sh_add); shrow.addWidget(sh_open); shrow.addStretch(); shrow.addWidget(sh_ref)
        shl.addLayout(shrow)
        tabs.addTab(sh_tab, "Shadery")

        layout.addWidget(tabs, 1)
        attach_tab_animation(tabs, lambda: bool(self.cfg.get("animations", True)), lambda: THEMES[self.theme_key]["accent"], lambda: THEMES[self.theme_key]["card"])
        return page

    def _build_worlds_page(self) -> QWidget:
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20); layout.setSpacing(14)

        head = QHBoxLayout()
        sub = QLabel("Kopie zapasowe światów singleplayer (.zip) oraz ostatnie screenshoty."); sub.setObjectName("muted")
        b_saves = QPushButton("Folder saves"); b_saves.clicked.connect(lambda: self._open_dir(self._active_game_dir() / "saves"))
        b_bk = QPushButton("Folder backupów"); b_bk.clicked.connect(lambda: self._open_dir(self._active_game_dir() / "backups"))
        b_ss = QPushButton("Screenshoty"); b_ss.clicked.connect(lambda: self._open_dir(self._active_game_dir() / "screenshots"))
        head.addWidget(sub); head.addStretch(); head.addWidget(b_saves); head.addWidget(b_bk); head.addWidget(b_ss)
        layout.addLayout(head)

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.worlds_container = self._transparent_page()
        self.worlds_layout = QVBoxLayout(self.worlds_container)
        self.worlds_layout.setContentsMargins(0, 0, 6, 0); self.worlds_layout.setSpacing(10)
        scroll.setWidget(self.worlds_container)
        layout.addWidget(scroll, 1)

        ss_card = QWidget(); ss_card.setObjectName("card")
        sl = QVBoxLayout(ss_card); sl.setContentsMargins(16, 12, 16, 12); sl.setSpacing(8)
        self.ss_title = QLabel("OSTATNIE SCREENSHOTY (0)"); self.ss_title.setObjectName("sectionTitle")
        sl.addWidget(self.ss_title)
        self.ss_row = QHBoxLayout(); self.ss_row.setSpacing(10); sl.addLayout(self.ss_row)
        layout.addWidget(ss_card)
        return page

    def _build_themes_page(self) -> QWidget:
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20); layout.setSpacing(14)

        head = QHBoxLayout()
        sub = QLabel("Kliknij motyw, aby natychmiast odmienić cały launcher."); sub.setObjectName("muted")
        rand_btn = QPushButton("Losuj motyw"); rand_btn.setObjectName("accentBtn"); rand_btn.clicked.connect(self._random_theme)
        head.addWidget(sub); head.addStretch(); head.addWidget(rand_btn)
        layout.addLayout(head)

        # Pasek personalizacji wyglądu (przejścia, glassmorphism, poświata)
        style_card = QWidget(); style_card.setObjectName("card")
        sl = QHBoxLayout(style_card); sl.setContentsMargins(14, 9, 14, 9); sl.setSpacing(12)
        trans_lbl = QLabel("Przejście:"); trans_lbl.setObjectName("muted")
        self.transition_combo = QComboBox()
        for tkey, tlabel in TRANSITION_STYLES:
            self.transition_combo.addItem(tlabel, tkey)
        tidx = self.transition_combo.findData(str(self.cfg.get("transition", "slide")))
        if tidx >= 0:
            self.transition_combo.setCurrentIndex(tidx)
        self.transition_combo.currentIndexChanged.connect(self._on_transition_changed)
        self.anim_cb = QCheckBox("Animacje UI")
        self.anim_cb.setChecked(bool(self.cfg.get("animations", True)))
        self.anim_cb.toggled.connect(self._toggle_animations)
        self.glass_cb = QCheckBox("Szklane karty")
        self.glass_cb.setChecked(bool(self.cfg.get("glass_cards", True)))
        self.glass_cb.toggled.connect(self._toggle_glass_cards)
        glow_lbl = QLabel("Poświata:"); glow_lbl.setObjectName("muted")
        self.glow_slider = QSlider(Qt.Orientation.Horizontal)
        self.glow_slider.setRange(40, 150)
        self.glow_slider.setValue(int(self.cfg.get("glow_intensity", 100)))
        self.glow_slider.setFixedWidth(120)
        self.glow_val_lbl = QLabel(f"{self.glow_slider.value()}%")
        self.glow_val_lbl.setObjectName("muted")
        self.glow_val_lbl.setFixedWidth(38)
        self.glow_slider.valueChanged.connect(self._on_glow_changed)
        sl.addWidget(trans_lbl); sl.addWidget(self.transition_combo)
        sl.addSpacing(4); sl.addWidget(self.anim_cb); sl.addWidget(self.glass_cb)
        sl.addStretch()
        sl.addWidget(glow_lbl); sl.addWidget(self.glow_slider); sl.addWidget(self.glow_val_lbl)
        layout.addWidget(style_card)

        # Pasek animacji startowej (Intro)
        intro_card = QWidget(); intro_card.setObjectName("card")
        il = QHBoxLayout(intro_card); il.setContentsMargins(14, 8, 14, 8); il.setSpacing(12)
        intro_lbl = QLabel("Animacja startowa (Intro):"); intro_lbl.setObjectName("muted")
        self.intro_combo = QComboBox()
        for ikey, ilabel in INTRO_STYLES:
            self.intro_combo.addItem(ilabel, ikey)
        iidx = self.intro_combo.findData(str(self.cfg.get("intro_style", "aurora")))
        if iidx >= 0:
            self.intro_combo.setCurrentIndex(iidx)
        self.intro_combo.currentIndexChanged.connect(self._on_intro_style_changed)
        self.replay_intro_btn = QPushButton("  Odtwórz intro")
        self.replay_intro_btn.setObjectName("accentBtn")
        self.replay_intro_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.replay_intro_btn.clicked.connect(lambda: self._play_intro())
        il.addWidget(intro_lbl); il.addWidget(self.intro_combo); il.addStretch(); il.addWidget(self.replay_intro_btn)
        layout.addWidget(intro_card)

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        container = self._transparent_page()
        grid = QGridLayout(container); grid.setContentsMargins(0, 0, 6, 0); grid.setSpacing(14)
        self.theme_preview_cards: dict[str, ThemePreviewCard] = {}
        for idx, key in enumerate(THEMES.keys()):
            card = ThemePreviewCard(key, active=(key == self.theme_key))
            card.selected.connect(lambda k: self._apply_theme(k, save=True))
            grid.addWidget(card, idx // 2, idx % 2)
            self.theme_preview_cards[key] = card
        grid.setColumnStretch(0, 1); grid.setColumnStretch(1, 1)
        scroll.setWidget(container)
        layout.addWidget(scroll, 1)
        return page

    def _build_console_page(self) -> QWidget:
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 20); layout.setSpacing(12)

        head = QHBoxLayout()
        head.setSpacing(8)
        self.console_filter = QLineEdit(); self.console_filter.setPlaceholderText("Filtruj logi...")
        self.console_filter.setMaximumWidth(250); self.console_filter.textChanged.connect(self._rebuild_console_view)
        head.addWidget(self.console_filter)
        self._console_level = "all"
        self.console_level_btns: dict[str, QPushButton] = {}
        for lkey, llabel in (("all", "Wszystkie"), ("err", "Błędy"), ("warn", "Ostrzeżenia"), ("ok", "OK")):
            lb = QPushButton(llabel)
            lb.setObjectName("ghostPill")
            lb.setCheckable(True)
            lb.setChecked(lkey == "all")
            lb.clicked.connect(lambda _c=False, k=lkey: self._set_console_level(k))
            self.console_level_btns[lkey] = lb
            head.addWidget(lb)
        head.addStretch()
        self.console_count_lbl = QLabel("0 linii")
        self.console_count_lbl.setObjectName("pillAccent")
        head.addWidget(self.console_count_lbl)
        b_crash = QPushButton("Ostatni crash")
        b_crash.setObjectName("dangerBtn")
        b_crash.clicked.connect(self._open_latest_crash)
        head.addWidget(b_crash)
        layout.addLayout(head)

        self.console = QPlainTextEdit(); self.console.setReadOnly(True)
        mono = QFont("Monospace"); mono.setStyleHint(QFont.StyleHint.TypeWriter); mono.setPointSize(10)
        self.console.setFont(mono)
        self._highlighter = LogHighlighter(self.console.document())
        layout.addWidget(self.console, 1)

        row = QHBoxLayout()
        self.autoscroll_cb = QCheckBox("Auto-przewijanie"); self.autoscroll_cb.setChecked(True)
        b_copy = QPushButton("Kopiuj"); b_copy.clicked.connect(lambda: QApplication.clipboard().setText(self.console.toPlainText()))
        b_save = QPushButton("Zapisz do pliku"); b_save.clicked.connect(self._save_console_log)
        b_clr = QPushButton("Wyczyść"); b_clr.clicked.connect(self._clear_console)
        row.addWidget(self.autoscroll_cb); row.addStretch(); row.addWidget(b_copy); row.addWidget(b_save); row.addWidget(b_clr)
        layout.addLayout(row)
        return page

    def _build_settings_page(self) -> QWidget:
        outer_page = self._transparent_page()
        outer_layout = QVBoxLayout(outer_page)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        page = self._transparent_page()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 18, 24, 20); layout.setSpacing(12)

        card = QWidget(); card.setObjectName("card")
        form = QFormLayout(card); form.setContentsMargins(18, 16, 18, 16); form.setSpacing(11)

        dr = QHBoxLayout()
        self.dir_edit = QLineEdit()
        b_db = QPushButton("Przeglądaj..."); b_db.clicked.connect(self._browse_game_dir)
        b_do = QPushButton("Otwórz"); b_do.clicked.connect(lambda: self._open_dir(Path(self.dir_edit.text() or core.DEFAULT_GAME_DIR).expanduser()))
        dr.addWidget(self.dir_edit, 1); dr.addWidget(b_db); dr.addWidget(b_do)
        form.addRow("Główny katalog gry:", dr)

        jr = QHBoxLayout()
        self.java_edit = QLineEdit(); self.java_edit.setPlaceholderText("Puste = automatyczny dobór")
        b_jb = QPushButton("Wybierz..."); b_jb.clicked.connect(self._browse_java)
        b_jc = QPushButton("Wykryj"); b_jc.clicked.connect(self._show_java_dialog)
        jr.addWidget(self.java_edit, 1); jr.addWidget(b_jb); jr.addWidget(b_jc)
        form.addRow("Domyślna Java:", jr)

        self.jvm_preset_combo = QComboBox()
        for pk, pv in core.JVM_PRESETS.items():
            self.jvm_preset_combo.addItem(pv["name"], pk)
        self.jvm_preset_combo.currentIndexChanged.connect(self._on_jvm_preset_changed)
        form.addRow("Preset flag JVM:", self.jvm_preset_combo)

        self.jvm_preset_desc = QLabel(""); self.jvm_preset_desc.setObjectName("muted")
        form.addRow("", self.jvm_preset_desc)

        self.jvm_edit = QLineEdit(); self.jvm_edit.setPlaceholderText("Dodatkowe własne flagi JVM...")
        form.addRow("Własne flagi JVM:", self.jvm_edit)

        self.env_edit = QLineEdit()
        self.env_edit.setPlaceholderText("np. __NV_PRIME_RENDER_OFFLOAD=1 MESA_GL_VERSION_OVERRIDE=4.6")
        form.addRow("Zmienne środowiskowe:", self.env_edit)

        rr = QHBoxLayout()
        self.width_spin = QSpinBox(); self.width_spin.setRange(0, 7680); self.width_spin.setSpecialValueText("domyślna")
        self.height_spin = QSpinBox(); self.height_spin.setRange(0, 4320); self.height_spin.setSpecialValueText("domyślna")
        rr.addWidget(self.width_spin); rr.addWidget(QLabel("×")); rr.addWidget(self.height_spin); rr.addStretch()
        form.addRow("Rozdzielczość okna:", rr)
        layout.addWidget(card)

        opt_card = QWidget(); opt_card.setObjectName("card")
        og = QGridLayout(opt_card); og.setContentsMargins(18, 12, 18, 12); og.setSpacing(10)
        self.fullscreen_cb = QCheckBox("Uruchamiaj w pełnym ekranie (--fullscreen)")
        after_row = QHBoxLayout(); after_row.addWidget(QLabel("Po starcie gry:"))
        self.after_launch_combo = QComboBox()
        self.after_launch_combo.addItem("Zostaw launcher otwarty", "keep")
        self.after_launch_combo.addItem("Zminimalizuj launcher", "minimize")
        self.after_launch_combo.addItem("Zamknij launcher", "close")
        after_row.addWidget(self.after_launch_combo, 1)
        is_linux = core.detect_mojang_os() == "linux"
        gm_txt = ("GameMode (gamemoderun — wykryto)" if self.has_gamemode else "GameMode (brak pakietu)") if is_linux else "GameMode (tylko Linux)"
        mh_txt = ("MangoHud (nakładka FPS — wykryto)" if self.has_mangohud else "MangoHud (brak pakietu)") if is_linux else "MangoHud (tylko Linux)"
        self.gamemode_cb = QCheckBox(gm_txt)
        self.gamemode_cb.setEnabled(self.has_gamemode)
        self.mangohud_cb = QCheckBox(mh_txt)
        self.mangohud_cb.setEnabled(self.has_mangohud)
        self.auto_backup_cb = QCheckBox("Auto-backup najnowszego świata przed startem (ZIP)")
        self.auto_crash_cb = QCheckBox("Automatycznie analizuj raport crasha po błędzie gry")
        og.addWidget(self.fullscreen_cb, 0, 0); og.addLayout(after_row, 0, 1)
        og.addWidget(self.gamemode_cb, 1, 0); og.addWidget(self.mangohud_cb, 1, 1)
        og.addWidget(self.auto_backup_cb, 2, 0); og.addWidget(self.auto_crash_cb, 2, 1)
        layout.addWidget(opt_card)

        # Zaawansowane hooki shell (pre-launch / post-exit)
        hooks_card = QWidget(); hooks_card.setObjectName("card")
        hf = QFormLayout(hooks_card); hf.setContentsMargins(18, 12, 18, 12); hf.setSpacing(9)
        self.pre_cmd_edit = QLineEdit(); self.pre_cmd_edit.setPlaceholderText("Opcjonalne polecenie uruchamiane przed startem gry...")
        self.post_cmd_edit = QLineEdit(); self.post_cmd_edit.setPlaceholderText("Opcjonalne polecenie uruchamiane po zamknięciu gry...")
        hf.addRow("Przed startem gry:", self.pre_cmd_edit)
        hf.addRow("Po wyjściu z gry:", self.post_cmd_edit)
        layout.addWidget(hooks_card)

        sr = QHBoxLayout(); sr.setSpacing(8)
        b_opts = QPushButton("Opcje gry"); b_opts.clicked.connect(self._open_mc_options_dialog)
        b_pl = QPushButton("Język PL"); b_pl.setToolTip("Ustawia lang:pl_pl w options.txt")
        b_pl.clicked.connect(self._set_polish_lang)
        b_logs = QPushButton("Wyczyść logi"); b_logs.clicked.connect(self._clean_game_logs)
        b_repair = QPushButton("Napraw pliki"); b_repair.setToolTip("Wymusza ponowne sprawdzenie zasobów i manifestu")
        b_repair.clicked.connect(self._repair_game_files)
        b_cache = QPushButton("Cache wersji"); b_cache.clicked.connect(self._clear_manifest_cache)
        b_diag = QPushButton("Diagnostyka"); b_diag.setToolTip("Kopiuje raport diagnostyczny systemu (gotowy na Discord)")
        b_diag.clicked.connect(self._copy_diagnostics)
        save_btn = QPushButton("Zapisz ustawienia"); save_btn.setObjectName("accentBtn"); save_btn.clicked.connect(self._save_settings)
        sr.addWidget(b_opts); sr.addWidget(b_pl); sr.addWidget(b_logs); sr.addWidget(b_repair); sr.addWidget(b_cache); sr.addWidget(b_diag); sr.addStretch(); sr.addWidget(save_btn)
        layout.addLayout(sr)

        # Karta aktualizacji launchera
        upd_card = QWidget(); upd_card.setObjectName("card")
        ul = QVBoxLayout(upd_card); ul.setContentsMargins(18, 12, 18, 12); ul.setSpacing(8)
        uh = QHBoxLayout(); uh.setSpacing(10)
        ui_v = QVBoxLayout(); ui_v.setSpacing(2)
        ut = QLabel("AKTUALIZACJE LAUNCHERA"); ut.setObjectName("sectionTitle")
        self.update_status_lbl = QLabel(f"Wersja: v{core.LAUNCHER_VERSION}  •  Nie sprawdzono jeszcze.")
        self.update_status_lbl.setObjectName("muted")
        self.update_status_lbl.setWordWrap(True)
        ui_v.addWidget(ut); ui_v.addWidget(self.update_status_lbl)
        uh.addLayout(ui_v, 1)
        self.check_upd_btn = QPushButton("Sprawdź aktualizacje")
        self.check_upd_btn.setObjectName("accentBtn")
        self.check_upd_btn.clicked.connect(lambda: self._check_for_updates(manual=True))
        b_gh = QPushButton("GitHub Releases")
        b_gh.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(core.GITHUB_RELEASES_URL)))
        uh.addWidget(self.check_upd_btn); uh.addWidget(b_gh)
        ul.addLayout(uh)
        u_cbs = QHBoxLayout(); u_cbs.setSpacing(18)
        self.auto_check_upd_cb = QCheckBox("Automatycznie sprawdzaj aktualizacje przy starcie")
        self.auto_install_upd_cb = QCheckBox("Automatycznie pobieraj i instaluj aktualizacje w tle")
        u_cbs.addWidget(self.auto_check_upd_cb); u_cbs.addWidget(self.auto_install_upd_cb); u_cbs.addStretch()
        ul.addLayout(u_cbs)
        layout.addWidget(upd_card)

        # Karta użycia dysku
        disk_card = QWidget(); disk_card.setObjectName("card")
        dl = QHBoxLayout(disk_card); dl.setContentsMargins(18, 12, 18, 12); dl.setSpacing(12)
        di = QVBoxLayout(); di.setSpacing(2)
        dt = QLabel("UŻYCIE DYSKU"); dt.setObjectName("sectionTitle")
        self.disk_stats_lbl = QLabel("Kliknij 'Przelicz', aby sprawdzić rozmiar plików gry.")
        self.disk_stats_lbl.setObjectName("muted")
        self.disk_stats_lbl.setWordWrap(True)
        di.addWidget(dt); di.addWidget(self.disk_stats_lbl)
        dl.addLayout(di, 1)
        b_dref = QPushButton("Przelicz"); b_dref.clicked.connect(self._refresh_disk_stats)
        b_dic = QPushButton("Wyczyść cache ikon"); b_dic.clicked.connect(self._clear_icons_cache)
        dl.addWidget(b_dref); dl.addWidget(b_dic)
        layout.addWidget(disk_card)

        # Karta Twórcy i Discord
        credits_card = QWidget(); credits_card.setObjectName("card")
        cl = QHBoxLayout(credits_card); cl.setContentsMargins(18, 14, 18, 14); cl.setSpacing(14)
        cr_av = PixelAvatar(46, radius=12); cr_av.set_username(core.LAUNCHER_CREATOR)
        cl.addWidget(cr_av)
        cr_info = QVBoxLayout(); cr_info.setSpacing(2)
        cr_h = QHBoxLayout(); cr_h.setSpacing(8)
        cr_name = QLabel(core.LAUNCHER_CREATOR); cr_name.setStyleSheet("font-size: 16px; font-weight: 800;")
        cr_badge = QLabel("TWÓRCA LAUNCHERA"); cr_badge.setObjectName("pillAccent")
        cr_h.addWidget(cr_name); cr_h.addWidget(cr_badge); cr_h.addStretch()
        cr_info.addLayout(cr_h)
        cr_url = QLabel(f"Discord twórców: {core.LAUNCHER_DISCORD_URL}"); cr_url.setObjectName("muted")
        cr_info.addWidget(cr_url)
        cl.addLayout(cr_info, 1)

        self.settings_copy_dc = QPushButton("  Kopiuj link"); self.settings_copy_dc.setIconSize(QSize(15, 15))
        self.settings_copy_dc.clicked.connect(lambda: (
            QApplication.clipboard().setText(core.LAUNCHER_DISCORD_URL),
            self._log(f"[OK] Skopiowano link Discord: {core.LAUNCHER_DISCORD_URL}"),
        ))
        self.settings_discord_btn = QPushButton("  Dołącz na Discord")
        self.settings_discord_btn.setObjectName("discordBtn"); self.settings_discord_btn.setIconSize(QSize(16, 16))
        self.settings_discord_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_discord_btn.clicked.connect(self._open_discord)
        cl.addWidget(self.settings_copy_dc); cl.addWidget(self.settings_discord_btn)
        layout.addWidget(credits_card)

        sys_lbl = QLabel(
            f"System: {core.platform_display_name()} ({core.detect_host_arch()})  •  RAM: {self.system_ram_mb / 1024:.1f} GB  •  "
            f"Konfiguracja: {core.CONFIG_FILE}"
        )
        sys_lbl.setObjectName("muted"); layout.addWidget(sys_lbl)
        layout.addStretch()

        scroll.setWidget(page)
        outer_layout.addWidget(scroll)
        return outer_page

    # --- Motywy i ikony SVG ---

    def _refresh_icons(self) -> None:
        t = THEMES[self.theme_key]
        cur_idx = self.stack.currentIndex()
        for idx, btn in self.nav_buttons.items():
            col = t["accent_text"] if idx == cur_idx else t["muted"]
            btn.setIcon(make_svg_icon(self.nav_icon_names[idx], col, 18))
        self.top_rand_btn.setIcon(make_svg_icon("sparkles", t["accent_text"], 14))
        self.search_cmd_btn.setIcon(make_svg_icon("search", t["muted"], 14))
        self.theme_pill_btn.setIcon(make_svg_icon("palette", t["accent_text"], 14))
        self.discord_top_btn.setIcon(make_svg_icon("discord", "#ffffff", 15))
        self.creator_discord_icon.setPixmap(make_svg_pixmap("discord", "#ffffff", 16))
        self.settings_discord_btn.setIcon(make_svg_icon("discord", "#ffffff", 16))
        self.settings_copy_dc.setIcon(make_svg_icon("copy", t["accent_text"], 14))
        self.play_btn.setIcon(make_svg_icon("play", t["btn_fg"], 15))
        self.install_btn.setIcon(make_svg_icon("download", t["text"], 15))
        self.ping_btn.setIcon(make_svg_icon("wifi", t["accent_text"], 15))
        self.qa_skin.setIcon(make_svg_icon("shirt", t["accent_text"], 15))
        self.qa_dir.setIcon(make_svg_icon("folder", t["accent_text"], 15))
        self.qa_mods.setIcon(make_svg_icon("puzzle", t["accent_text"], 15))
        self.qa_fps.setIcon(make_svg_icon("zap", t["accent_text"], 15))
        self.qa_opts.setIcon(make_svg_icon("sliders", t["accent_text"], 15))
        self.qa_crash.setIcon(make_svg_icon("bug", "#fda4af", 15))
        self.fps_pack_btn.setIcon(make_svg_icon("sparkles", t["accent_text"], 14))
        if hasattr(self, "replay_intro_btn"):
            self.replay_intro_btn.setIcon(make_svg_icon("play", t["accent_text"], 14))
        if hasattr(self, "update_pill_btn"):
            self.update_pill_btn.setIcon(make_svg_icon("arrow_up", t["accent_text"], 14))
        if hasattr(self, "brand_icon_box"):
            self.brand_icon_box.setStyleSheet(
                f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {_hex_rgba(t['accent'], 0.28)}, stop:1 {_hex_rgba(t['accent2'], 0.16)});"
                f"border: 1px solid {_hex_rgba(t['accent'], 0.65)}; border-radius: 13px;"
            )
        glass = bool(self.cfg.get("glass_cards", True))
        for sc in (self.stat_version, self.stat_ram, self.stat_mods, self.stat_playtime):
            sc.set_theme(self.theme_key, glass=glass)

    def _apply_theme(self, theme_key: str, save: bool = True) -> None:
        if theme_key not in THEMES:
            theme_key = "aurora"
        self.theme_key = theme_key
        t = THEMES[theme_key]
        glass = bool(self.cfg.get("glass_cards", True))
        glow = int(self.cfg.get("glow_intensity", 100))
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(build_stylesheet(theme_key, glass=glass))
        self.stage.set_theme(theme_key)
        self.stage.set_glow_intensity(glow)
        if hasattr(self, "_sidebar_widget") and isinstance(self._sidebar_widget, SidebarPanel):
            self._sidebar_widget.set_theme(theme_key)
        self.stack.accent_color = QColor(t["accent"])
        self.nav_indicator.set_colors(t["accent"], t["accent2"])
        self.top_header.set_theme_colors(t["text"], t["muted"])
        self.brand_ver_lbl.setStyleSheet(f"font-size: 9px; font-weight: 800; letter-spacing: 0.9px; color: {t['accent_text']};")
        self.theme_pill_btn.setText(f" {t['name']}")
        for key, card in self.theme_preview_cards.items():
            card.set_active(key == theme_key)
        self._refresh_icons()
        if save:
            self.cfg["theme"] = theme_key
            core.save_config(self.cfg)
            if self.cfg.get("animations", True) and self.isVisible():
                self._theme_flash_anim.stop()
                self._theme_flash_anim.start()
        self._refresh_home_cards()

    def _toggle_glass_cards(self, enabled: bool) -> None:
        self.cfg["glass_cards"] = enabled
        core.save_config(self.cfg)
        self._apply_theme(self.theme_key, save=False)

    def _on_glow_changed(self, value: int) -> None:
        self.glow_val_lbl.setText(f"{value}%")
        self.cfg["glow_intensity"] = int(value)
        self.stage.set_glow_intensity(int(value))
        core.save_config(self.cfg)

    def _on_theme_flash_step(self, v: Any) -> None:
        self._theme_flash = float(v)
        # Delikatne przyspieszenie poświaty banera podczas zmiany motywu
        self.hero.tick()

    def _on_transition_changed(self) -> None:
        style = str(self.transition_combo.currentData() or "slide")
        self.stack.transition_style = style
        self.cfg["transition"] = style
        core.save_config(self.cfg)

    def _on_intro_style_changed(self) -> None:
        style = str(self.intro_combo.currentData() or "aurora")
        self.cfg["intro_style"] = style
        core.save_config(self.cfg)

    def _random_theme(self) -> None:
        self._apply_theme(random.choice([k for k in THEMES if k != self.theme_key]), save=True)

    def _toggle_animations(self, enabled: bool) -> None:
        self.cfg["animations"] = enabled
        self.stack.animations_enabled = enabled
        core.save_config(self.cfg)
        self._anim_timer.start() if enabled else self._anim_timer.stop()

    def _on_jvm_preset_changed(self) -> None:
        pk = self.jvm_preset_combo.currentData() or "standard"
        self.jvm_preset_desc.setText(core.JVM_PRESETS.get(pk, {}).get("desc", ""))

    # --- Synchronizacja ---

    def _setup_shortcuts(self) -> None:
        for i in range(9):
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, activated=lambda idx=i: self._switch_page(idx))
        QShortcut(QKeySequence("Ctrl+Return"), self, activated=self._on_play_clicked)
        QShortcut(QKeySequence("Ctrl+T"), self, activated=self._random_theme)
        QShortcut(QKeySequence("Ctrl+K"), self, activated=self._open_command_palette)

    def _open_command_palette(self) -> None:
        actions: list[tuple[str, str, Any]] = [
            ("Uruchom / Zatrzymaj grę (Ctrl+Enter)", "Akcja", self._on_play_clicked),
            ("Zainstaluj / Sprawdź pliki profilu", "Akcja", lambda: self._start_install(launch_after=False)),
            ("Analizuj ostatni crash report", "Diagnoza", self._open_latest_crash),
            ("Mega Zestaw FPS (40 modów Fabric)", "Mody", self._install_fps_pack),
            ("Edytor opcji gry (options.txt)", "Ustawienia", self._open_mc_options_dialog),
            ("Ustaw język polski (pl_pl)", "Ustawienia", self._set_polish_lang),
            ("Napraw pliki gry (force assets)", "Naprawa", self._repair_game_files),
            ("Kopiuj diagnostykę systemu (Discord)", "Diagnoza", self._copy_diagnostics),
            ("Losuj motyw (Ctrl+T)", "Wygląd", self._random_theme),
            ("Odtwórz animację startową (Intro)", "Wygląd", lambda: self._play_intro()),
            ("Sprawdź aktualizacje launchera", "System", lambda: self._check_for_updates(manual=True)),
            ("Otwórz folder gry", "Folder", lambda: self._open_dir(self._active_game_dir())),
            ("Otwórz folder modów", "Folder", lambda: self._open_dir(self._active_mods_dir())),
            ("Otwórz Discord twórcy (Panixyu)", "Społeczność", self._open_discord),
        ]
        for idx, (title, _sub) in enumerate(PAGE_META):
            actions.append((f"Przejdź do: {title} (Ctrl+{idx + 1})", "Zakładka", lambda i=idx: self._switch_page(i)))
        for p in self.profiles:
            pid = p["id"]
            actions.append((f"Przełącz profil: {p['name']} ({p.get('mc_version') or 'latest'})", "Profil", lambda x=pid: self._activate_profile(x)))
        for a in core.list_accounts(self.cfg):
            un = a["username"]
            actions.append((f"Przełącz konto: {un}", "Konto", lambda u=un: self._switch_account(u)))
        for tk, tv in THEMES.items():
            actions.append((f"Ustaw motyw: {tv['name']}", "Motyw", lambda k=tk: self._apply_theme(k, save=True)))
        dlg = CommandPaletteDialog(self, actions, self.theme_key)
        if dlg.exec() == QDialog.DialogCode.Accepted and callable(dlg.chosen_callback):
            dlg.chosen_callback()

    def _open_latest_crash(self) -> None:
        info = core.analyze_latest_crash(self._active_game_dir())
        if not info:
            QMessageBox.information(
                self,
                "Brak crash reportów",
                f"Nie znaleziono żadnych raportów awarii w:\n{self._active_game_dir() / 'crash-reports'}",
            )
            return
        dlg = CrashReportDialog(self, info, self._active_mods_dir())
        dlg.exec()

    def _copy_diagnostics(self) -> None:
        txt = core.build_system_diagnostics(self.cfg, self._active_profile(), self._active_game_dir(), self.system_ram_mb)
        QApplication.clipboard().setText(txt)
        self._log("[OK] Skopiowano raport diagnostyczny systemu do schowka.")
        QMessageBox.information(self, "Diagnostyka skopiowana", txt)

    # --- Automatyczne aktualizacje (GitHub Releases) ---

    def _check_for_updates(self, manual: bool = False) -> None:
        if self._update_check_worker and self._update_check_worker.isRunning():
            return
        self._manual_update_check = manual
        if hasattr(self, "check_upd_btn"):
            self.check_upd_btn.setEnabled(False)
            self.check_upd_btn.setText("Sprawdzam...")
        if hasattr(self, "update_status_lbl"):
            self.update_status_lbl.setText(f"Wersja: v{core.LAUNCHER_VERSION}  •  Sprawdzam GitHub Releases...")
        self._update_check_worker = UpdateCheckWorker()
        self._update_check_worker.checked.connect(self._on_update_checked)
        self._update_check_worker.failed.connect(self._on_update_check_failed)
        self._update_check_worker.start()

    def _on_update_checked(self, info: dict[str, Any]) -> None:
        if hasattr(self, "check_upd_btn"):
            self.check_upd_btn.setEnabled(True)
            self.check_upd_btn.setText("Sprawdź aktualizacje")
        latest = info.get("latest_version", core.LAUNCHER_VERSION)
        if info.get("available"):
            self._pending_update = info
            self.update_pill_btn.setText(f"  ↑ v{latest}")
            self.update_pill_btn.setToolTip(f"Dostępna nowa wersja ProximV Launcher v{latest} — kliknij, aby zaktualizować!")
            self.update_pill_btn.setVisible(True)
            if hasattr(self, "update_status_lbl"):
                self.update_status_lbl.setText(f"Dostępna aktualizacja: v{core.LAUNCHER_VERSION} → v{latest}!")
            self._log(f"[INFO] Dostępna aktualizacja ProximV Launcher: v{latest}")
            if self.cfg.get("auto_install_updates") and info.get("asset_url") and not self._manual_update_check:
                self._start_silent_update(info)
            elif self._manual_update_check:
                self._open_update_dialog()
        else:
            self._pending_update = None
            self.update_pill_btn.setVisible(False)
            if hasattr(self, "update_status_lbl"):
                self.update_status_lbl.setText(f"Wersja: v{core.LAUNCHER_VERSION}  •  Masz najnowszą wersję ✔")
            if self._manual_update_check:
                self._log(f"[OK] Launcher jest aktualny (v{core.LAUNCHER_VERSION}).")
                QMessageBox.information(
                    self,
                    "Brak aktualizacji",
                    f"Korzystasz już z najnowszej wersji ProximV Launcher (v{core.LAUNCHER_VERSION}).",
                )

    def _on_update_check_failed(self, msg: str) -> None:
        if hasattr(self, "check_upd_btn"):
            self.check_upd_btn.setEnabled(True)
            self.check_upd_btn.setText("Sprawdź aktualizacje")
        if hasattr(self, "update_status_lbl"):
            self.update_status_lbl.setText(f"Wersja: v{core.LAUNCHER_VERSION}  •  Nie udało się sprawdzić.")
        if self._manual_update_check:
            self._log(f"[UWAGA] Nie udało się sprawdzić aktualizacji: {msg}")
            QMessageBox.warning(self, "Błąd sprawdzania aktualizacji", f"Nie udało się połączyć z GitHubem:\n{msg}")

    def _start_silent_update(self, info: dict[str, Any]) -> None:
        if self._update_install_worker and self._update_install_worker.isRunning():
            return
        latest = info.get("latest_version", "?")
        self._log(f"[INFO] Auto-aktualizacja: pobieram v{latest}...")
        self._update_install_worker = UpdateInstallWorker(info, SCRIPT_DIR)
        self._update_install_worker.installed.connect(self._on_silent_update_done)
        self._update_install_worker.failed.connect(lambda m: self._log(f"[UWAGA] Auto-aktualizacja nie powiodła się: {m}"))
        self._update_install_worker.start()

    def _on_silent_update_done(self, res: dict[str, Any]) -> None:
        ver = res.get("version", "?")
        self._log(f"[OK] Pobrano i zainstalowano aktualizację v{ver}! Zrestartuj launcher.")
        if hasattr(self, "update_status_lbl"):
            self.update_status_lbl.setText(f"Zainstalowano v{ver} — zrestartuj launcher, aby zastosować.")
        ans = QMessageBox.question(
            self,
            "Aktualizacja gotowa",
            f"ProximV Launcher został automatycznie zaktualizowany do wersji v{ver}.\n\nZrestartować teraz?",
        )
        if ans == QMessageBox.StandardButton.Yes:
            self._restart_launcher()

    def _open_update_dialog(self) -> None:
        if not self._pending_update:
            self._check_for_updates(manual=True)
            return
        dlg = UpdateDialog(self, self._pending_update, SCRIPT_DIR, self.theme_key)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.restart_requested:
            self._restart_launcher()

    def _restart_launcher(self) -> None:
        try:
            subprocess.Popen([sys.executable, str(SCRIPT_DIR / "mc_gui.py")], cwd=str(SCRIPT_DIR))
        except Exception as e:
            QMessageBox.warning(self, "Restart", f"Uruchom launcher ponownie ręcznie:\n{e}")
            return
        self.close()

    def _switch_page(self, idx: int) -> None:
        old_idx = self.stack.currentIndex()
        direction = 1 if idx >= old_idx else -1
        animate = bool(self.cfg.get("animations", True))

        # Najpierw przygotuj zawartość docelowej strony, żeby zrzut do animacji był świeży
        if idx == 1: self._render_accounts()
        elif idx == 2: self._render_profiles()
        elif idx == 3:
            self._render_all_versions()
            self._render_mc_history()
            self._render_launcher_history()
        elif idx == 4: self._refresh_local_mods(); self._refresh_packs()
        elif idx == 5: self._render_worlds()
        elif idx == 8: self._refresh_disk_stats()

        self.nav_buttons[idx].setChecked(True)
        self.nav_indicator.move_to_button(self.nav_buttons[idx], animate=animate)
        self.top_header.set_text(PAGE_META[idx][0], PAGE_META[idx][1], direction=direction, animate=animate)
        self.stack.set_animated_index(idx)
        self._refresh_icons()

    def resizeEvent(self, event: Any) -> None:
        super().resizeEvent(event)
        if hasattr(self, "nav_indicator") and hasattr(self, "nav_buttons"):
            btn = self.nav_buttons.get(self.stack.currentIndex())
            if btn is not None:
                self.nav_indicator.move_to_button(btn, animate=False)

    def _sync_ui_from_state(self) -> None:
        active_user = str(self.cfg.get("username", "Steve"))
        accounts = core.list_accounts(self.cfg)
        self.sidebar_nick.setText(active_user)
        self.sidebar_avatar.set_username(active_user)

        self.home_account_combo.blockSignals(True)
        self.home_account_combo.clear()
        for a in accounts:
            self.home_account_combo.addItem(a["username"], a["username"])
            if a.get("tag"):
                self.home_account_combo.setItemData(self.home_account_combo.count() - 1, a["tag"], Qt.ItemDataRole.ToolTipRole)
        ai = self.home_account_combo.findData(active_user)
        if ai >= 0: self.home_account_combo.setCurrentIndex(ai)
        self.home_account_combo.blockSignals(False)

        self.uuid_lbl.setText(
            f"UUID: {core.offline_uuid_dashed(active_user)}" if core.validate_username(active_user) else "Nick: 3–16 znaków (A-Z, a-z, 0-9, _)"
        )

        self.home_profile_combo.blockSignals(True)
        self.home_profile_combo.clear()
        for p in self.profiles:
            ver = p.get("mc_version") or "latest"
            sfx = " • F" if p.get("loader") == "fabric" else ""
            self.home_profile_combo.addItem(f"{p['name']} ({ver}{sfx})", p["id"])
        pi = self.home_profile_combo.findData(self._active_profile().get("id"))
        if pi >= 0: self.home_profile_combo.setCurrentIndex(pi)
        self.home_profile_combo.blockSignals(False)

        self.dir_edit.setText(str(self.cfg.get("game_dir", core.DEFAULT_GAME_DIR)))
        self.java_edit.setText(str(self.cfg.get("java_path", "")))
        self.jvm_edit.setText(str(self.cfg.get("extra_jvm_args", "")))
        self.env_edit.setText(str(self.cfg.get("custom_env", "")))
        self.pre_cmd_edit.setText(str(self.cfg.get("pre_launch_cmd", "")))
        self.post_cmd_edit.setText(str(self.cfg.get("post_exit_cmd", "")))
        pidx = self.jvm_preset_combo.findData(self.cfg.get("jvm_preset", "standard"))
        if pidx >= 0: self.jvm_preset_combo.setCurrentIndex(pidx)
        self._on_jvm_preset_changed()
        self.width_spin.setValue(int(self.cfg.get("width", 0) or 0))
        self.height_spin.setValue(int(self.cfg.get("height", 0) or 0))
        self.fullscreen_cb.setChecked(bool(self.cfg.get("fullscreen", False)))
        al_idx = self.after_launch_combo.findData(self.cfg.get("after_launch", "keep"))
        if al_idx >= 0: self.after_launch_combo.setCurrentIndex(al_idx)
        self.gamemode_cb.setChecked(bool(self.cfg.get("use_gamemode", False)) and self.has_gamemode)
        self.mangohud_cb.setChecked(bool(self.cfg.get("use_mangohud", False)) and self.has_mangohud)
        self.auto_backup_cb.setChecked(bool(self.cfg.get("auto_backup_world", False)))
        self.auto_crash_cb.setChecked(bool(self.cfg.get("auto_open_crash", True)))
        self.auto_check_upd_cb.setChecked(bool(self.cfg.get("auto_check_updates", True)))
        self.auto_install_upd_cb.setChecked(bool(self.cfg.get("auto_install_updates", False)))

        self._refresh_home_cards()
        self._render_accounts()
        self._render_profiles()
        self._render_all_versions()
        self._render_mc_history()
        self._render_launcher_history()
        self._refresh_local_mods()
        self._refresh_packs()
        self._render_worlds()

    def _refresh_home_cards(self) -> None:
        p = self._active_profile()
        mc_ver = p.get("mc_version") or self.manifest.get("latest", {}).get("release") or "latest"
        loader = p.get("loader", "vanilla")
        loader_lbl = f"Fabric {p.get('loader_version') or 'latest'}" if loader == "fabric" else "Vanilla"
        last = p.get("last_played") or "jeszcze nie uruchamiano"
        user = str(self.cfg.get("username", "Steve"))
        skin_p = core.account_skin_path(user)
        self.hero.set_state(
            profile_name=p.get("name", "Domyślny"),
            version_text=f"Minecraft {mc_ver}  •  {loader_lbl}",
            loader_badge="FABRIC" if loader == "fabric" else "VANILLA",
            subtitle=f"Ostatnia gra: {last}  •  Tryb offline",
            username=user,
            theme_key=self.theme_key,
            status_badge=self._hero_status[0],
            status_color=self._hero_status[1],
            skin_path=skin_p if skin_p.exists() else None,
        )
        self.stat_version.set_value(f"{mc_ver} ({'Fabric' if loader == 'fabric' else 'Vanilla'})")
        ram_str = str(p.get("ram", self.cfg.get("ram", "4G")))
        ram_mb = core.parse_ram_to_mb(ram_str)
        self.stat_ram.set_value(f"{ram_str} / {self.system_ram_mb / 1024:.0f}G")
        self.stat_ram.set_meter((ram_mb / self.system_ram_mb) if self.system_ram_mb > 0 else 0.25)
        self.stat_mods.set_value(str(sum(1 for m in core.list_local_mods(self._active_mods_dir()) if m["enabled"])))
        self.stat_playtime.set_value(core.format_playtime(int(p.get("playtime_sec", 0))))
        self.quick_server_edit.setText(str(p.get("server", "")))
        self.mods_profile_badge.setText(f"Profil: {p['name']} ({mc_ver} • {'Fabric' if loader == 'fabric' else 'Vanilla'})")

    # --- Ulubione serwery i ping ---

    def _open_favorite_servers_menu(self) -> None:
        menu = QMenu(self)
        cur = self.quick_server_edit.text().strip()
        favs: list[str] = [s for s in (self.cfg.get("favorite_servers") or []) if isinstance(s, str)]
        if cur and cur not in favs:
            menu.addAction(f"★ Zapisz '{cur}'").triggered.connect(lambda _c=False, addr=cur: self._save_favorite_server(addr))
            menu.addSeparator()
        if not favs:
            empty_act = menu.addAction("(brak zapisanych serwerów)")
            empty_act.setEnabled(False)
        else:
            for addr in favs:
                menu.addAction(f"● {addr}").triggered.connect(lambda _c=False, a=addr: (self.quick_server_edit.setText(a), self._ping_server()))
            if cur in favs:
                menu.addSeparator()
                menu.addAction(f"Usuń '{cur}' z ulubionych").triggered.connect(lambda _c=False, a=cur: self._remove_favorite_server(a))
        menu.exec(self.fav_srv_btn.mapToGlobal(self.fav_srv_btn.rect().bottomLeft()))

    def _save_favorite_server(self, addr: str) -> None:
        favs = list(self.cfg.get("favorite_servers") or [])
        if addr not in favs:
            favs.insert(0, addr)
            self.cfg["favorite_servers"] = favs[:25]
            core.save_config(self.cfg)
            self._log(f"[OK] Dodano serwer do ulubionych: {addr}")

    def _remove_favorite_server(self, addr: str) -> None:
        favs = [s for s in (self.cfg.get("favorite_servers") or []) if s != addr]
        self.cfg["favorite_servers"] = favs
        core.save_config(self.cfg)
        self._log(f"[INFO] Usunięto serwer z ulubionych: {addr}")

    def _ping_server(self) -> None:
        addr = self.quick_server_edit.text().strip()
        if not addr:
            self.ping_pill.setVisible(False); return
        self.ping_btn.setEnabled(False)
        self.ping_pill.setVisible(True); self.ping_pill.setObjectName("pillAccent"); self.ping_pill.setText("Sprawdzam...")
        self.ping_pill.style().unpolish(self.ping_pill); self.ping_pill.style().polish(self.ping_pill)
        self._ping_worker = ServerPingWorker(addr)
        self._ping_worker.done.connect(self._on_ping_done)
        self._ping_worker.start()

    def _on_ping_done(self, res: dict[str, Any]) -> None:
        self.ping_btn.setEnabled(True)
        if res.get("online"):
            self.ping_pill.setObjectName("pillOk")
            self.ping_pill.setText(f"● {res['players_online']}/{res['players_max']}  •  {res['latency_ms']} ms")
            self.ping_pill.setToolTip(f"{res.get('version', '')}\n{res.get('motd', '')}")
        else:
            self.ping_pill.setObjectName("pillWarn")
            self.ping_pill.setText("● Offline")
            self.ping_pill.setToolTip(str(res.get("error", "")))
        self.ping_pill.style().unpolish(self.ping_pill); self.ping_pill.style().polish(self.ping_pill)

    # --- Światy i screenshoty ---

    def _render_worlds(self) -> None:
        while self.worlds_layout.count():
            it = self.worlds_layout.takeAt(0); w = it.widget()
            if w is not None: w.setParent(None); w.deleteLater()
        gdir = self._active_game_dir()
        worlds = core.list_worlds(gdir)
        if not worlds:
            empty = QLabel(f"Brak światów singleplayer w {gdir / 'saves'}.\nŚwiaty pojawią się tutaj po utworzeniu ich w grze.")
            empty.setObjectName("muted"); self.worlds_layout.addWidget(empty)
        else:
            for wd in worlds:
                card = QWidget(); card.setObjectName("worldCard")
                hl = QHBoxLayout(card); hl.setContentsMargins(16, 12, 16, 12); hl.setSpacing(12)
                inf = QVBoxLayout(); inf.setSpacing(2)
                n = QLabel(wd["name"]); n.setStyleSheet("font-size: 14px; font-weight: 700;")
                m = QLabel(f"{wd['size_mb']} MB  •  Ostatnia zmiana: {wd['modified']}"); m.setObjectName("muted")
                inf.addWidget(n); inf.addWidget(m); hl.addLayout(inf, 1)
                bk_btn = QPushButton("Backup .zip"); bk_btn.setObjectName("accentBtn")
                bk_btn.clicked.connect(lambda _c=False, wp=wd["path"]: self._backup_world(wp))
                op_btn = QPushButton("Otwórz"); op_btn.clicked.connect(lambda _c=False, wp=wd["path"]: self._open_dir(wp))
                hl.addWidget(bk_btn); hl.addWidget(op_btn)
                self.worlds_layout.addWidget(card)
        self.worlds_layout.addStretch()

        while self.ss_row.count():
            it = self.ss_row.takeAt(0); w = it.widget()
            if w is not None: w.setParent(None); w.deleteLater()
        shots = core.list_screenshots(gdir)
        self.ss_title.setText(f"OSTATNIE SCREENSHOTY ({len(shots)})")
        if not shots:
            lbl = QLabel("Brak zrzutów ekranu (klawisz F2 w Minecraft)."); lbl.setObjectName("muted")
            self.ss_row.addWidget(lbl)
        else:
            for sp in shots[:6]:
                pix = QPixmap(str(sp))
                if not pix.isNull():
                    th = QLabel()
                    th.setPixmap(pix.scaled(132, 74, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation))
                    th.setFixedSize(132, 74); th.setToolTip(sp.name)
                    th.setStyleSheet("border-radius: 7px;")
                    self.ss_row.addWidget(th)
            self.ss_row.addStretch()

    def _backup_world(self, world_path: Path) -> None:
        try:
            arc = core.backup_world(world_path, self._active_game_dir() / "backups")
            self._log(f"[OK] Utworzono backup świata: {arc}")
            QMessageBox.information(self, "Backup gotowy", f"Zapisano kopię zapasową:\n{arc}")
        except Exception as e:
            self._log(f"[BŁĄD] Backup nieudany: {e}")
            QMessageBox.critical(self, "Błąd backupu", str(e))

    # --- Konta i Skiny ---

    def _open_quick_account_menu(self) -> None:
        menu = QMenu(self)
        active = str(self.cfg.get("username", "Steve"))
        for a in core.list_accounts(self.cfg):
            name = a["username"]
            tag = f"  ({a['tag']})" if a.get("tag") else ""
            menu.addAction(f"{'✓ ' if name == active else '   '}{name}{tag}").triggered.connect(lambda _c=False, u=name: self._switch_account(u))
        menu.addSeparator()
        menu.addAction("Zmień skin PNG...").triggered.connect(lambda: self._pick_skin(active))
        menu.addAction("Zarządzaj kontami...").triggered.connect(lambda: self._switch_page(1))
        menu.exec(self.player_chip.mapToGlobal(self.player_chip.rect().topLeft()))

    def _on_home_account_changed(self) -> None:
        u = self.home_account_combo.currentData()
        if u: self._switch_account(str(u))

    def _switch_account(self, username: str) -> None:
        core.set_active_account(self.cfg, username)
        core.save_config(self.cfg)
        self._log(f"[INFO] Przełączono konto: {username}")
        self._sync_ui_from_state()

    def _quick_add_account(self) -> None:
        nick = self.new_acct_nick.text().strip()
        if not nick:
            QMessageBox.warning(self, "Brak nicku", "Wpisz nick nowego konta."); return
        core.set_active_account(self.cfg, nick, tag=self.new_acct_tag.text().strip())
        core.save_config(self.cfg)
        self.new_acct_nick.clear(); self.new_acct_tag.clear()
        self._log(f"[OK] Dodano konto: {nick}")
        self._sync_ui_from_state()

    def _pick_skin(self, username: str) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self, f"Wybierz skin PNG dla {username} (64×64 lub 64×32)", str(Path.home()), "Obrazy PNG (*.png)"
        )
        if not chosen: return
        img = QImage(chosen)
        if img.isNull() or img.width() < 64 or img.height() not in (32, 64):
            QMessageBox.warning(self, "Nieprawidłowy skin", "Wybierz standardowy plik skina Minecraft PNG (64×64 lub 64×32).")
            return
        dest = core.account_skin_path(username)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(chosen, dest)
        self._log(f"[OK] Ustawiono skin dla {username}: {Path(chosen).name}")
        self._refresh_home_cards(); self._render_accounts()

    def _edit_account(self, acct: dict[str, Any]) -> None:
        dlg = AccountDialog(self, account=acct)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            new_nick, new_tag = dlg.values()
            old_nick = acct["username"]
            was_active = self.cfg.get("username") == old_nick
            accts = core.list_accounts(self.cfg)
            for a in accts:
                if a["username"] == old_nick:
                    a["username"], a["tag"] = new_nick, new_tag; break
            self.cfg["accounts_data"] = accts
            self.cfg["accounts"] = [a["username"] for a in accts]
            if was_active: self.cfg["username"] = new_nick
            core.save_config(self.cfg); self._sync_ui_from_state()

    def _delete_account(self, username: str) -> None:
        if len(core.list_accounts(self.cfg)) <= 1: return
        if QMessageBox.question(self, "Usuń konto", f"Usunąć konto '{username}'?") == QMessageBox.StandardButton.Yes:
            if core.remove_account(self.cfg, username):
                core.save_config(self.cfg); self._sync_ui_from_state()

    def _render_accounts(self) -> None:
        while self.accounts_grid.count():
            it = self.accounts_grid.takeAt(0); w = it.widget()
            if w is not None: w.setParent(None); w.deleteLater()
        accts = core.list_accounts(self.cfg)
        active = str(self.cfg.get("username", "Steve"))
        self.accounts_count_pill.setText(f"{len(accts)} {'konto' if len(accts) == 1 else ('konta' if 2 <= len(accts) <= 4 else 'kont')}")
        for idx, a in enumerate(accts):
            uname = a["username"]; is_act = uname == active
            card = QWidget(); card.setObjectName("accountCard"); card.setProperty("active", "true" if is_act else "false")
            vl = QVBoxLayout(card); vl.setContentsMargins(16, 14, 16, 14); vl.setSpacing(10)
            top = QHBoxLayout()
            av = PixelAvatar(50, radius=12); av.set_username(uname); top.addWidget(av)
            info = QVBoxLayout(); info.setSpacing(2)
            nr = QHBoxLayout()
            nl = QLabel(uname); nl.setStyleSheet("font-size: 16px; font-weight: 800;"); nr.addWidget(nl)
            if is_act:
                b = QLabel("AKTYWNE"); b.setObjectName("pillAccent"); nr.addWidget(b)
            nr.addStretch(); info.addLayout(nr)
            tl = QLabel(f"{a.get('tag') or 'Konto offline'}  •  {a.get('last_used', '—')}"); tl.setObjectName("muted"); info.addWidget(tl)
            uf = core.offline_uuid_dashed(uname)
            ul = QLabel(f"UUID: {uf[:18]}..."); ul.setObjectName("muted"); ul.setToolTip(uf); info.addWidget(ul)
            top.addLayout(info, 1); vl.addLayout(top)
            btns = QHBoxLayout(); btns.setSpacing(6); bp = "padding: 5px 10px; font-size: 12px;"
            if not is_act:
                ub = QPushButton("Użyj"); ub.setObjectName("accentBtn"); ub.setStyleSheet(bp)
                ub.clicked.connect(lambda _c=False, u=uname: self._switch_account(u)); btns.addWidget(ub)
            cb = QPushButton("UUID"); cb.setStyleSheet(bp); cb.setToolTip(f"Kopiuj UUID: {uf}")
            cb.clicked.connect(lambda _c=False, x=uf: (QApplication.clipboard().setText(x), self._log(f"[OK] Skopiowano UUID: {x}")))
            sb_skin = QPushButton("Skin"); sb_skin.setStyleSheet(bp); sb_skin.setToolTip("Wybierz plik skina PNG (64x64 lub 64x32)")
            sb_skin.clicked.connect(lambda _c=False, u=uname: self._pick_skin(u))
            eb = QPushButton("Edytuj"); eb.setStyleSheet(bp); eb.clicked.connect(lambda _c=False, acc=a: self._edit_account(acc))
            btns.addWidget(cb); btns.addWidget(sb_skin); btns.addWidget(eb)
            if len(accts) > 1:
                db = QPushButton("Usuń"); db.setObjectName("dangerBtn"); db.setStyleSheet(bp)
                db.clicked.connect(lambda _c=False, u=uname: self._delete_account(u)); btns.addWidget(db)
            btns.addStretch(); vl.addLayout(btns)
            self.accounts_grid.addWidget(card, idx // 2, idx % 2)
        self.accounts_grid.setColumnStretch(0, 1); self.accounts_grid.setColumnStretch(1, 1)
        self.accounts_grid.setRowStretch((len(accts) + 1) // 2 + 1, 1)

    # --- Profile ---

    def _on_home_profile_changed(self) -> None:
        pid = self.home_profile_combo.currentData()
        if pid:
            self.cfg["active_profile"] = pid; core.save_config(self.cfg)
            self._refresh_home_cards(); self._render_profiles(); self._refresh_local_mods(); self._render_worlds()

    def _render_profiles(self) -> None:
        while self.profiles_layout.count():
            it = self.profiles_layout.takeAt(0); w = it.widget()
            if w is not None: w.setParent(None); w.deleteLater()
        active_id = self._active_profile().get("id")
        for p in self.profiles:
            is_act = p.get("id") == active_id
            card = QWidget(); card.setObjectName("profileCard"); card.setProperty("active", "true" if is_act else "false")
            hl = QHBoxLayout(card); hl.setContentsMargins(14, 12, 14, 12); hl.setSpacing(10)
            dot = QLabel("●"); dot.setFixedWidth(18)
            dot.setStyleSheet(f"color: {p.get('accent', '#8b5cf6')}; font-size: 18px;"); hl.addWidget(dot)
            inf = QVBoxLayout(); inf.setSpacing(2)
            title = QLabel(f"{p['name']}{'  • aktywny' if is_act else ''}"); title.setStyleSheet("font-size: 14px; font-weight: 700;")
            ls = f"Fabric {p.get('loader_version') or 'latest'}" if p.get("loader") == "fabric" else "Vanilla"
            meta = QLabel(f"MC {p.get('mc_version') or 'latest'} • {ls} • {p.get('ram', '4G')} • {core.format_playtime(int(p.get('playtime_sec', 0)))}")
            meta.setObjectName("muted"); inf.addWidget(title); inf.addWidget(meta); hl.addLayout(inf, 1)
            bp = "padding: 5px 9px; font-size: 12px;"
            if not is_act:
                ub = QPushButton("Wybierz"); ub.setStyleSheet(bp)
                ub.clicked.connect(lambda _c=False, pid=p["id"]: self._select_profile(pid)); hl.addWidget(ub)
            fb = QPushButton("Folder"); fb.setStyleSheet(bp)
            fb.clicked.connect(lambda _c=False, prof=p: self._open_dir(core.profile_game_dir(prof, self._base_dir()))); hl.addWidget(fb)
            exb = QPushButton("Eksport"); exb.setStyleSheet(bp)
            exb.clicked.connect(lambda _c=False, prof=p: self._export_profile(prof)); hl.addWidget(exb)
            eb = QPushButton("Edytuj"); eb.setStyleSheet(bp); eb.clicked.connect(lambda _c=False, prof=p: self._edit_profile(prof))
            kb = QPushButton("Kopia"); kb.setStyleSheet(bp); kb.clicked.connect(lambda _c=False, prof=p: self._duplicate_profile(prof))
            hl.addWidget(eb); hl.addWidget(kb)
            if len(self.profiles) > 1:
                db = QPushButton("Usuń"); db.setObjectName("dangerBtn"); db.setStyleSheet(bp)
                db.clicked.connect(lambda _c=False, pid=p["id"]: self._delete_profile(pid)); hl.addWidget(db)
            self.profiles_layout.addWidget(card)
        self.profiles_layout.addStretch()

    def _export_profile(self, prof: dict[str, Any]) -> None:
        default_name = f"proximv-profile-{core.slugify(prof.get('name', 'profil'))}.json"
        dest, _ = QFileDialog.getSaveFileName(self, "Eksportuj profil", str(Path.home() / default_name), "Profil JSON (*.json)")
        if dest:
            core.export_profile_json(prof, Path(dest))
            self._log(f"[OK] Wyeksportowano profil '{prof['name']}' do {dest}")

    def _import_profile(self) -> None:
        src, _ = QFileDialog.getOpenFileName(self, "Importuj profil JSON", str(Path.home()), "Profil JSON (*.json)")
        if not src: return
        try:
            np = core.import_profile_json(Path(src), {p["id"] for p in self.profiles})
            self.profiles.append(np); core.save_profiles(self.profiles)
            self.cfg["active_profile"] = np["id"]; core.save_config(self.cfg)
            self._log(f"[OK] Zaimportowano profil: {np['name']}")
            self._sync_ui_from_state()
        except Exception as e:
            self._log(f"[BŁĄD] Import profilu nieudany: {e}")
            QMessageBox.critical(self, "Błąd importu", str(e))

    def _select_profile(self, pid: str) -> None:
        self.cfg["active_profile"] = pid; core.save_config(self.cfg); self._sync_ui_from_state()

    def _create_profile(self) -> None:
        dlg = ProfileDialog(self, self.manifest, self.system_ram_mb)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            np = dlg.get_profile({p["id"] for p in self.profiles})
            self.profiles.append(np); core.save_profiles(self.profiles)
            self.cfg["active_profile"] = np["id"]; core.save_config(self.cfg); self._sync_ui_from_state()

    def _edit_profile(self, prof: dict[str, Any]) -> None:
        dlg = ProfileDialog(self, self.manifest, self.system_ram_mb, profile=prof)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            up = dlg.get_profile({p["id"] for p in self.profiles})
            for i, p in enumerate(self.profiles):
                if p["id"] == prof["id"]: self.profiles[i] = up; break
            core.save_profiles(self.profiles); self._sync_ui_from_state()

    def _duplicate_profile(self, prof: dict[str, Any]) -> None:
        ids = {p["id"] for p in self.profiles}
        base, n = f"{prof['id']}-copy", 2; pid = base
        while pid in ids: pid = f"{base}-{n}"; n += 1
        dup = dict(prof); dup.update({"id": pid, "name": f"{prof['name']} (kopia)", "last_played": "", "playtime_sec": 0})
        self.profiles.append(dup); core.save_profiles(self.profiles); self._sync_ui_from_state()

    def _delete_profile(self, pid: str) -> None:
        if len(self.profiles) <= 1: return
        if QMessageBox.question(self, "Usuń profil", "Usunąć ten profil z listy?") == QMessageBox.StandardButton.Yes:
            self.profiles = [p for p in self.profiles if p["id"] != pid]; core.save_profiles(self.profiles)
            if self.cfg.get("active_profile") == pid:
                self.cfg["active_profile"] = self.profiles[0]["id"]; core.save_config(self.cfg)
            self._sync_ui_from_state()

    # --- Java & Manifest ---

    def _refresh_java_status(self) -> None:
        ex = self.java_edit.text().strip()
        if ex:
            v = core.probe_java_major(ex)
            ok, txt, tip = (v is not None), (f"Java {v} OK" if v else "Błędna Java"), ex
        else:
            ins = core.find_java_installations()
            ok = bool(ins)
            txt = f"Java {ins[0][0]} OK" if ins else "Brak Javy"
            tip = "\n".join(f"Java {v}: {p}" for v, p in ins) if ins else f"Zainstaluj: {core.java_install_hint(21)}"
        self.java_pill.setText(txt); self.java_pill.setObjectName("pillOk" if ok else "pillWarn")
        self.java_pill.setToolTip(tip)
        self.java_pill.style().unpolish(self.java_pill); self.java_pill.style().polish(self.java_pill)

    def _fetch_manifest(self, refresh: bool = False) -> None:
        if self._manifest_worker and self._manifest_worker.isRunning(): return
        self.status_lbl.setText("Pobieram listę wersji Mojang...")
        self._manifest_worker = ManifestWorker(refresh=refresh)
        self._manifest_worker.loaded.connect(self._on_manifest_loaded)
        self._manifest_worker.failed.connect(lambda m: (self.status_lbl.setText("Tryb lokalny."), self._log(f"[UWAGA] {m}")))
        self._manifest_worker.start()

    def _on_manifest_loaded(self, data: dict[str, Any]) -> None:
        self.manifest = data
        latest = data.get("latest", {}).get("release", "")
        if latest and not self._active_profile().get("mc_version"):
            self._active_profile()["mc_version"] = latest; core.save_profiles(self.profiles)
        self.status_lbl.setText(f"Gotowy (najnowszy release: {latest or '?'}).")
        self._refresh_home_cards(); self._render_profiles(); self._render_all_versions()

    # --- Wersje Minecrafta, Historia MC i Historia Launchera ---

    def _use_version_on_profile(self, version_id: str, switch_home: bool = True) -> None:
        prof = self._active_profile()
        prof["mc_version"] = version_id
        core.save_profiles(self.profiles)
        self._log(f"[OK] Ustawiono wersję {version_id} dla profilu '{prof['name']}'.")
        self._sync_ui_from_state()
        if switch_home:
            self._switch_page(0)

    def _install_specific_version(self, version_id: str) -> None:
        self._use_version_on_profile(version_id, switch_home=True)
        self._start_install(launch_after=False)

    def _remove_installed_version(self, version_id: str) -> None:
        if QMessageBox.question(self, "Usuń wersję", f"Usunąć pobrane pliki wersji '{version_id}' z dysku?") != QMessageBox.StandardButton.Yes:
            return
        if core.delete_installed_version(self._base_dir(), version_id):
            self._log(f"[INFO] Usunięto wersję {version_id}.")
            self._render_all_versions()

    def _render_all_versions(self) -> None:
        old_container = self.versions_scroll.takeWidget()
        if old_container is not None:
            old_container.deleteLater()
        self.versions_list_container = self._transparent_page()
        self.versions_list_layout = QVBoxLayout(self.versions_list_container)
        self.versions_list_layout.setContentsMargins(0, 0, 6, 0)
        self.versions_list_layout.setSpacing(8)
        q = self.ver_search_edit.text().strip().lower()
        flt = str(self.ver_filter_combo.currentData() or "release")
        installed_set = set(core.list_installed_versions(self._base_dir()))

        raw_versions = list(self.manifest.get("versions", []))
        if not raw_versions:
            # Fallback offline: zainstalowane + znane wersje z historii
            for vid in sorted(installed_set, reverse=True):
                raw_versions.append({"id": vid, "type": "release", "releaseTime": ""})
            for h in core.MC_VERSION_HISTORY:
                if h["id"] not in installed_set:
                    vt = "old_beta" if h["era"] == "Beta" else ("old_alpha" if h["era"] == "Alpha" else "release")
                    raw_versions.append({"id": h["id"], "type": vt, "releaseTime": h["date"]})

        filtered: list[dict[str, Any]] = []
        for v in raw_versions:
            vid = str(v.get("id", ""))
            vtype = str(v.get("type", "release"))
            if flt == "installed" and vid not in installed_set:
                continue
            elif flt not in ("all", "installed") and vtype != flt:
                continue
            if q:
                note = core.get_mc_version_note(vid).lower()
                if q not in vid.lower() and q not in note:
                    continue
            filtered.append(v)

        self.ver_count_pill.setText(f"{len(filtered)} wersji")
        if not filtered:
            empty = QLabel("Brak wersji pasujących do filtra.")
            empty.setObjectName("muted")
            self.versions_list_layout.addWidget(empty)
            self.versions_list_layout.addStretch()
            self.versions_scroll.setWidget(self.versions_list_container)
            return

        shown = filtered[:120]
        type_labels = {
            "release": ("RELEASE", "pillOk"),
            "snapshot": ("SNAPSHOT", "pillAccent"),
            "old_beta": ("BETA", "pillWarn"),
            "old_alpha": ("ALPHA", "pillWarn"),
        }
        for v in shown:
            vid = str(v.get("id", ""))
            vtype = str(v.get("type", "release"))
            date = str(v.get("releaseTime", ""))[:10]
            is_inst = vid in installed_set
            note = core.get_mc_version_note(vid)

            card = QWidget()
            card.setObjectName("versionCard")
            card.setMinimumHeight(62)
            hl = QHBoxLayout(card)
            hl.setContentsMargins(14, 10, 14, 10)
            hl.setSpacing(12)

            inf = QVBoxLayout()
            inf.setSpacing(2)
            top = QHBoxLayout()
            top.setSpacing(8)
            nl = QLabel(vid)
            nl.setStyleSheet("font-size: 14px; font-weight: 800;")
            top.addWidget(nl)
            tlbl_txt, tlbl_obj = type_labels.get(vtype, (vtype.upper(), "pillAccent"))
            tb = QLabel(tlbl_txt)
            tb.setObjectName(tlbl_obj)
            tb.setStyleSheet("font-size: 9px; padding: 2px 7px;")
            top.addWidget(tb)
            if is_inst:
                ib = QLabel("ZAINSTALOWANA")
                ib.setObjectName("pillAccent")
                ib.setStyleSheet("font-size: 9px; padding: 2px 7px;")
                top.addWidget(ib)
            if date:
                dl = QLabel(date)
                dl.setObjectName("muted")
                dl.setStyleSheet("font-size: 11px;")
                top.addWidget(dl)
            top.addStretch()
            inf.addLayout(top)
            if note:
                nt = QLabel(note[:125] + ("..." if len(note) > 125 else ""))
                nt.setObjectName("muted")
                nt.setStyleSheet("font-size: 11px;")
                inf.addWidget(nt)
            hl.addLayout(inf, 1)

            bp = "padding: 5px 10px; font-size: 12px;"
            use_btn = QPushButton("Użyj")
            use_btn.setObjectName("accentBtn")
            use_btn.setStyleSheet(bp)
            use_btn.clicked.connect(lambda _c=False, vv=vid: self._use_version_on_profile(vv))
            hl.addWidget(use_btn)
            inst_btn = QPushButton("Pobierz")
            inst_btn.setStyleSheet(bp)
            inst_btn.clicked.connect(lambda _c=False, vv=vid: self._install_specific_version(vv))
            hl.addWidget(inst_btn)
            wiki_btn = QPushButton("Wiki")
            wiki_btn.setStyleSheet(bp)
            wiki_btn.clicked.connect(lambda _c=False, vv=vid: QDesktopServices.openUrl(QUrl(f"https://minecraft.wiki/w/Java_Edition_{vv}")))
            hl.addWidget(wiki_btn)
            if is_inst:
                del_btn = QPushButton("Usuń")
                del_btn.setObjectName("dangerBtn")
                del_btn.setStyleSheet(bp)
                del_btn.clicked.connect(lambda _c=False, vv=vid: self._remove_installed_version(vv))
                hl.addWidget(del_btn)
            self.versions_list_layout.addWidget(card)

        if len(filtered) > len(shown):
            more = QLabel(f"Wyświetlono {len(shown)} z {len(filtered)} wersji — wpisz tekst w wyszukiwarkę, aby zawęzić listę.")
            more.setObjectName("muted")
            more.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.versions_list_layout.addWidget(more)
        self.versions_list_layout.addStretch()
        self.versions_scroll.setWidget(self.versions_list_container)

    def _render_mc_history(self) -> None:
        self._clear_layout(self.mc_history_layout)
        t = THEMES[self.theme_key]
        for item in core.MC_VERSION_HISTORY:
            card = QWidget()
            card.setObjectName("timelineCard")
            card.setMinimumHeight(66)
            hl = QHBoxLayout(card)
            hl.setContentsMargins(16, 12, 16, 12)
            hl.setSpacing(14)

            dot = QLabel("●")
            dot.setFixedWidth(18)
            dot.setStyleSheet(f"color: {t['accent'] if item['era'] == 'Release' else t['accent2']}; font-size: 18px;")
            hl.addWidget(dot)

            inf = QVBoxLayout()
            inf.setSpacing(3)
            top = QHBoxLayout()
            top.setSpacing(8)
            vid = QLabel(f"{item['id']}  —  {item['name']}")
            vid.setStyleSheet("font-size: 14px; font-weight: 800;")
            top.addWidget(vid)
            era_b = QLabel(item["era"].upper())
            era_b.setObjectName("pillOk" if item["era"] == "Release" else "pillWarn")
            era_b.setStyleSheet("font-size: 9px; padding: 2px 7px;")
            top.addWidget(era_b)
            dt = QLabel(item["date"])
            dt.setObjectName("muted")
            dt.setStyleSheet("font-size: 11px;")
            top.addWidget(dt)
            top.addStretch()
            inf.addLayout(top)
            desc = QLabel(item["desc"])
            desc.setObjectName("muted")
            desc.setWordWrap(True)
            inf.addWidget(desc)
            hl.addLayout(inf, 1)

            btn = QPushButton("Wybierz")
            btn.setObjectName("accentBtn")
            btn.setStyleSheet("padding: 6px 12px; font-size: 12px;")
            btn.clicked.connect(lambda _c=False, vv=item["id"]: self._use_version_on_profile(vv))
            hl.addWidget(btn)
            self.mc_history_layout.addWidget(card)
        self.mc_history_layout.addStretch()

    def _render_launcher_history(self) -> None:
        self._clear_layout(self.launcher_history_layout)
        t = THEMES[self.theme_key]
        for idx, entry in enumerate(core.LAUNCHER_CHANGELOG):
            is_cur = idx == 0
            card = QWidget()
            card.setObjectName("timelineCard")
            card.setProperty("current", "true" if is_cur else "false")
            vl = QVBoxLayout(card)
            vl.setContentsMargins(18, 14, 18, 14)
            vl.setSpacing(6)

            top = QHBoxLayout()
            top.setSpacing(10)
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {t['accent'] if is_cur else t['muted']}; font-size: 16px;")
            top.addWidget(dot)
            ver = QLabel(f"{entry['version']}  •  {entry['title']}")
            ver.setStyleSheet("font-size: 15px; font-weight: 800;")
            top.addWidget(ver)
            badge = QLabel(entry["badge"])
            badge.setObjectName("pillAccent" if is_cur else "pillOk")
            badge.setStyleSheet("font-size: 9px; padding: 2px 8px;")
            top.addWidget(badge)
            top.addStretch()
            dt = QLabel(entry["date"])
            dt.setObjectName("muted")
            dt.setStyleSheet("font-size: 11px;")
            top.addWidget(dt)
            vl.addLayout(top)

            for bullet in entry["items"]:
                bl = QLabel(f"  •  {bullet}")
                bl.setObjectName("muted")
                bl.setWordWrap(True)
                bl.setStyleSheet("font-size: 12px;")
                vl.addWidget(bl)
            self.launcher_history_layout.addWidget(card)
        self.launcher_history_layout.addStretch()

    def _export_mods_txt(self) -> None:
        dest, _ = QFileDialog.getSaveFileName(self, "Eksportuj listę modów", str(Path.home() / "proximv-mods.txt"), "Plik tekstowy (*.txt)")
        if dest:
            core.export_mods_list(self._active_mods_dir(), Path(dest))
            self._log(f"[OK] Wyeksportowano listę modów do {dest}")

    def _open_discord(self) -> None:
        QDesktopServices.openUrl(QUrl(core.LAUNCHER_DISCORD_URL))
        self._log(f"[INFO] Otwieram Discord twórcy ({core.LAUNCHER_CREATOR}): {core.LAUNCHER_DISCORD_URL}")

    # --- Mody z ikonami ---

    def _clear_layout(self, layout: QVBoxLayout) -> None:
        while layout.count():
            it = layout.takeAt(0)
            w = it.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
            elif it.layout() is not None:
                self._clear_layout(it.layout())  # type: ignore[arg-type]

    def _refresh_local_mods(self) -> None:
        self._clear_layout(self.local_mods_layout)
        mods = core.list_local_mods(self._active_mods_dir(), with_metadata=True)
        enabled_count = sum(1 for m in mods if m["enabled"])
        self.stat_mods.set_value(str(enabled_count))
        self.local_mods_count_lbl.setText(f"{len(mods)} modów ({enabled_count} aktywnych)")

        if not mods:
            empty = QLabel(
                f"Brak modów w folderze {self._active_mods_dir()}.\n"
                "Dodaj plik .jar przyciskiem poniżej lub pobierz mody w zakładce 'Pobierz z Modrinth'."
            )
            empty.setObjectName("muted")
            self.local_mods_layout.addWidget(empty)
            self.local_mods_layout.addStretch()
            return

        for m in mods:
            card = QWidget()
            card.setObjectName("modCard")
            card.setProperty("disabled_mod", "false" if m["enabled"] else "true")
            hl = QHBoxLayout(card)
            hl.setContentsMargins(12, 10, 12, 10)
            hl.setSpacing(12)

            # Ikona moda (prawdziwa z .jar lub stylowy monogram)
            icon_lbl = QLabel()
            icon_lbl.setFixedSize(44, 44)
            icon_lbl.setPixmap(
                make_mod_icon_pixmap(
                    m.get("display_name") or m["name"],
                    self.theme_key,
                    icon_bytes=m.get("icon_bytes", b""),
                    size=44,
                    radius=11.0,
                )
            )
            hl.addWidget(icon_lbl)

            inf = QVBoxLayout()
            inf.setSpacing(2)
            top = QHBoxLayout()
            top.setSpacing(7)
            name_lbl = QLabel(m.get("display_name") or m["name"])
            name_lbl.setStyleSheet(f"font-size: 14px; font-weight: 700;{' color: #7f8796;' if not m['enabled'] else ''}")
            top.addWidget(name_lbl)
            if m.get("version"):
                v_lbl = QLabel(f"v{m['version']}")
                v_lbl.setObjectName("muted")
                top.addWidget(v_lbl)
            st_lbl = QLabel("AKTYWNY" if m["enabled"] else "WYŁĄCZONY")
            st_lbl.setObjectName("pillOk" if m["enabled"] else "pillWarn")
            st_lbl.setStyleSheet("font-size: 9px; padding: 2px 7px;")
            top.addWidget(st_lbl)
            top.addStretch()
            inf.addLayout(top)

            desc = m.get("description") or ""
            sub_parts = []
            if m.get("authors"):
                sub_parts.append(f"autor: {m['authors']}")
            sub_parts.append(f"{m['filename']} • {m['size_kb']} KB")
            meta_lbl = QLabel("  •  ".join(sub_parts))
            meta_lbl.setObjectName("muted")
            meta_lbl.setStyleSheet("font-size: 11px;")
            inf.addWidget(meta_lbl)
            if desc:
                dl = QLabel(desc[:105] + ("..." if len(desc) > 105 else ""))
                dl.setObjectName("muted")
                dl.setStyleSheet("font-size: 11px;")
                inf.addWidget(dl)
            hl.addLayout(inf, 1)

            bp = "padding: 5px 11px; font-size: 12px;"
            tog_btn = QPushButton("Wyłącz" if m["enabled"] else "Włącz")
            tog_btn.setStyleSheet(bp)
            if not m["enabled"]:
                tog_btn.setObjectName("accentBtn")
            tog_btn.clicked.connect(lambda _c=False, p=m["path"]: (core.toggle_local_mod(p), self._refresh_local_mods()))
            del_btn = QPushButton("Usuń")
            del_btn.setObjectName("dangerBtn")
            del_btn.setStyleSheet(bp)
            del_btn.clicked.connect(lambda _c=False, p=m["path"], fn=m["filename"]: self._delete_mod_path(p, fn))
            hl.addWidget(tog_btn)
            hl.addWidget(del_btn)
            self.local_mods_layout.addWidget(card)
        self.local_mods_layout.addStretch()

    def _add_local_mod_jar(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, "Wybierz mody (.jar)", str(Path.home()), "Pliki modów (*.jar)")
        if not files: return
        md = self._active_mods_dir(); md.mkdir(parents=True, exist_ok=True)
        for f in files:
            src = Path(f); shutil.copy2(src, md / src.name); self._log(f"[OK] Dodano mod: {src.name}")
        self._refresh_local_mods()

    def _delete_mod_path(self, p: Path, filename: str) -> None:
        if p.exists() and QMessageBox.question(self, "Usuń mod", f"Usunąć {filename}?") == QMessageBox.StandardButton.Yes:
            p.unlink(); self._log(f"[INFO] Usunięto mod: {filename}"); self._refresh_local_mods()

    def _install_fps_pack(self) -> None:
        prof = self._active_profile()
        mc_ver = prof.get("mc_version") or self.manifest.get("latest", {}).get("release", "")
        if prof.get("loader") != "fabric":
            QMessageBox.information(
                self,
                "Wymagany profil Fabric",
                f"Mega Zestaw FPS ({len(core.FPS_BOOST_MODS_CATALOG)} modów optymalizacyjnych z Modrinth)\n"
                "wymaga profilu z silnikiem Fabric.\n\nUtwórz lub edytuj profil i wybierz Fabric!",
            )
            return
        if self._fps_pack_worker and self._fps_pack_worker.isRunning():
            return
        dlg = FpsPackDialog(self, mc_ver, self._active_mods_dir(), self.theme_key)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return
        selected = dlg.get_selected()
        if not selected:
            return
        self.fps_pack_btn.setEnabled(False)
        self.fps_pack_btn.setText(f"  0/{len(selected)}: Start...")
        self._log(f"=== Instalacja Mega Zestawu FPS ({len(selected)} modów) dla MC {mc_ver} ===")
        self._fps_pack_worker = FpsPackWorker(mc_ver, self._active_mods_dir(), selected)
        self._fps_pack_worker.log.connect(self._log)
        self._fps_pack_worker.progress.connect(lambda i, tot, lbl: self.fps_pack_btn.setText(f"  {i}/{tot}: {lbl}"))
        self._fps_pack_worker.finished_all.connect(self._on_fps_pack_done)
        self._fps_pack_worker.start()

    def _on_fps_pack_done(self, ok_count: int, fail_count: int) -> None:
        self.fps_pack_btn.setEnabled(True)
        self.fps_pack_btn.setText(f"  Mega Zestaw FPS ({len(core.FPS_BOOST_MODS_CATALOG)})")
        self._refresh_local_mods()
        QMessageBox.information(
            self,
            "Mega Zestaw FPS gotowy",
            f"Zainstalowano: {ok_count} modów\nPominięto/brak wersji: {fail_count}\n\nSzczegóły znajdziesz w zakładce Konsola.",
        )

    def _refresh_packs(self) -> None:
        for folder_name, target_layout in (("resourcepacks", self.rp_layout), ("shaderpacks", self.sh_layout)):
            self._clear_layout(target_layout)
            pdir = self._active_game_dir() / folder_name
            packs = core.list_pack_files(pdir)
            if not packs:
                empty = QLabel(f"Brak plików w {pdir}.\nDodaj plik .zip albo pobierz z zakładki 'Pobierz z Modrinth'.")
                empty.setObjectName("muted")
                target_layout.addWidget(empty)
                target_layout.addStretch()
                continue
            for pk in packs:
                card = QWidget(); card.setObjectName("modCard")
                hl = QHBoxLayout(card); hl.setContentsMargins(12, 10, 12, 10); hl.setSpacing(12)
                ic = QLabel(); ic.setFixedSize(44, 44)
                ic.setPixmap(make_mod_icon_pixmap(pk["name"], self.theme_key, icon_bytes=pk["icon_bytes"], size=44, radius=10.0))
                hl.addWidget(ic)
                inf = QVBoxLayout(); inf.setSpacing(2)
                nl = QLabel(pk["name"]); nl.setStyleSheet("font-size: 14px; font-weight: 700;")
                inf.addWidget(nl)
                ml = QLabel(f"{pk['filename']}  •  {pk['size_kb']} KB"); ml.setObjectName("muted"); ml.setStyleSheet("font-size: 11px;")
                inf.addWidget(ml)
                if pk["description"]:
                    dl = QLabel(pk["description"][:110]); dl.setObjectName("muted"); dl.setStyleSheet("font-size: 11px;")
                    inf.addWidget(dl)
                hl.addLayout(inf, 1)
                db = QPushButton("Usuń"); db.setObjectName("dangerBtn")
                db.setStyleSheet("padding: 5px 11px; font-size: 12px;")
                db.clicked.connect(lambda _c=False, p=pk["path"], fn=pk["filename"]: self._delete_pack(p, fn))
                hl.addWidget(db)
                target_layout.addWidget(card)
            target_layout.addStretch()

    def _add_pack_zip(self, folder_name: str) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, "Wybierz paczki (.zip)", str(Path.home()), "Archiwa ZIP (*.zip)")
        if not files: return
        dest_dir = self._active_game_dir() / folder_name; dest_dir.mkdir(parents=True, exist_ok=True)
        for f in files:
            src = Path(f); shutil.copy2(src, dest_dir / src.name); self._log(f"[OK] Dodano paczkę: {src.name}")
        self._refresh_packs()

    def _delete_pack(self, p: Path, filename: str) -> None:
        if QMessageBox.question(self, "Usuń paczkę", f"Usunąć {filename}?") != QMessageBox.StandardButton.Yes:
            return
        try:
            shutil.rmtree(p) if p.is_dir() else p.unlink()
            self._log(f"[INFO] Usunięto: {filename}")
            self._refresh_packs()
        except OSError as e:
            self._log(f"[BŁĄD] Nie udało się usunąć {filename}: {e}")

    def _search_modrinth(self) -> None:
        prof = self._active_profile()
        mc_ver = prof.get("mc_version") or self.manifest.get("latest", {}).get("release", "")
        ptype = str(self.modrinth_type_combo.currentData() or "mod")
        loader = prof.get("loader", "vanilla")
        if ptype == "mod" and loader == "vanilla":
            QMessageBox.information(self, "Profil Vanilla", "Aby instalować mody, wybierz profil z silnikiem Fabric!\nShadery i resourcepacki możesz szukać bez zmiany silnika."); return
        self.modrinth_status.setText(f"Szukam ({ptype}) dla MC {mc_ver}...")
        self._mod_search_worker = ModSearchWorker(self.modrinth_query.text().strip(), mc_ver, loader, project_type=ptype)
        self._mod_search_worker.loaded.connect(self._on_modrinth_results)
        self._mod_search_worker.failed.connect(lambda e: self.modrinth_status.setText(f"Błąd: {e}"))
        self._mod_search_worker.start()

    def _on_modrinth_results(self, hits: list[dict[str, Any]], project_type: str = "mod") -> None:
        if self._mod_icon_worker and self._mod_icon_worker.isRunning():
            self._mod_icon_worker.requestInterruption()
            self._mod_icon_worker.wait(500)
        self._clear_layout(self.modrinth_layout)
        self._modrinth_icon_labels.clear()
        self._modrinth_titles.clear()
        to_fetch: list[tuple[str, str]] = []

        for h in hits:
            pid = str(h.get("project_id") or "")
            title = str(h.get("title") or "?")
            author = str(h.get("author") or "")
            desc = (h.get("description") or "").replace("\n", " ")[:120]
            dls = int(h.get("downloads", 0))
            icon_url = str(h.get("icon_url") or "")

            card = QWidget()
            card.setObjectName("modCard")
            hl = QHBoxLayout(card)
            hl.setContentsMargins(12, 10, 12, 10)
            hl.setSpacing(12)

            icon_lbl = QLabel()
            icon_lbl.setFixedSize(46, 46)
            icon_lbl.setPixmap(make_mod_icon_pixmap(title, self.theme_key, size=46, radius=11.0))
            hl.addWidget(icon_lbl)
            if pid:
                self._modrinth_icon_labels[pid] = icon_lbl
                self._modrinth_titles[pid] = title
                if icon_url:
                    to_fetch.append((pid, icon_url))

            inf = QVBoxLayout()
            inf.setSpacing(2)
            top = QHBoxLayout()
            top.setSpacing(8)
            tl = QLabel(title)
            tl.setStyleSheet("font-size: 14px; font-weight: 700;")
            top.addWidget(tl)
            dl_pill = QLabel(f"↓ {format_downloads(dls)}")
            dl_pill.setObjectName("pillAccent")
            dl_pill.setStyleSheet("font-size: 10px; padding: 2px 8px;")
            top.addWidget(dl_pill)
            if author:
                al = QLabel(f"by {author}")
                al.setObjectName("muted")
                al.setStyleSheet("font-size: 11px;")
                top.addWidget(al)
            top.addStretch()
            inf.addLayout(top)
            descl = QLabel(desc)
            descl.setObjectName("muted")
            descl.setStyleSheet("font-size: 11px;")
            descl.setWordWrap(True)
            inf.addWidget(descl)
            hl.addLayout(inf, 1)

            ibtn = QPushButton("  Zainstaluj")
            ibtn.setObjectName("accentBtn")
            ibtn.setIcon(make_svg_icon("download", THEMES[self.theme_key]["accent_text"], 14))
            ibtn.setStyleSheet("padding: 6px 12px; font-size: 12px;")
            ibtn.clicked.connect(lambda _c=False, p_id=pid, t_n=title, b=ibtn, pt=project_type: self._install_modrinth_project(p_id, t_n, b, pt))
            hl.addWidget(ibtn)
            self.modrinth_layout.addWidget(card)

        self.modrinth_layout.addStretch()
        self.modrinth_status.setText(f"Znaleziono {len(hits)} modów.")

        if to_fetch:
            self._mod_icon_worker = ModIconLoaderWorker(to_fetch)
            self._mod_icon_worker.icon_ready.connect(self._on_modrinth_icon_ready)
            self._mod_icon_worker.start()

    def _on_modrinth_icon_ready(self, project_id: str, local_path: str) -> None:
        lbl = self._modrinth_icon_labels.get(project_id)
        if lbl is not None:
            title = self._modrinth_titles.get(project_id, "M")
            lbl.setPixmap(make_mod_icon_pixmap(title, self.theme_key, icon_path=Path(local_path), size=46, radius=11.0))

    def _install_modrinth_project(self, project_id: str, title: str, btn: QPushButton, project_type: str = "mod") -> None:
        if not project_id:
            return
        prof = self._active_profile()
        mc_ver = prof.get("mc_version") or self.manifest.get("latest", {}).get("release", "")
        sub_dir = "mods" if project_type == "mod" else ("shaderpacks" if project_type == "shader" else "resourcepacks")
        dest_dir = self._active_game_dir() / sub_dir
        btn.setEnabled(False)
        btn.setText("Pobieram...")
        self.modrinth_status.setText(f"Pobieram {title} z Modrinth...")
        self._mod_install_worker = ModInstallWorker(project_id, mc_ver, prof.get("loader", "fabric"), dest_dir, project_type=project_type)
        self._mod_install_worker.installed.connect(lambda fn: (
            btn.setText("✔ Gotowe"),
            self.modrinth_status.setText(f"Zainstalowano w {sub_dir}/: {fn}"),
            self._log(f"[OK] Modrinth ({sub_dir}): {fn}"),
            self._refresh_local_mods(),
            self._refresh_packs(),
        ))
        self._mod_install_worker.failed.connect(lambda m: (
            btn.setEnabled(True),
            btn.setText("  Zainstaluj"),
            self.modrinth_status.setText(f"Błąd: {m}"),
            self._log(f"[BŁĄD] {m}"),
        ))
        self._mod_install_worker.start()

    # --- Uruchamianie ---

    def _set_busy(self, busy: bool) -> None:
        self.install_btn.setEnabled(not busy); self.home_profile_combo.setEnabled(not busy)
        self.home_account_combo.setEnabled(not busy); self.play_btn.setEnabled(not busy)

    def _on_play_clicked(self) -> None:
        if self._game_runner and self._game_runner.isRunning():
            self.status_lbl.setText("Zatrzymuję Minecrafta..."); self._game_runner.stop(); return
        self._start_install(launch_after=True)

    def _start_install(self, launch_after: bool) -> None:
        prof = self._active_profile()
        mc_ver = prof.get("mc_version") or self.manifest.get("latest", {}).get("release", "")
        if not mc_ver:
            QMessageBox.warning(self, "Brak wersji", "Wybierz wersję Minecrafta w zakładce Profile."); return
        prof["server"] = self.quick_server_edit.text().strip(); prof["mc_version"] = mc_ver
        core.save_profiles(self.profiles)
        fl = str(prof.get("loader_version") or "latest") if prof.get("loader") == "fabric" else ""
        self._launch_after_install = launch_after
        self._set_busy(True); self._hero_status = ("POBIERANIE", "#fbbf24"); self._refresh_home_cards()
        self.progress_bar.setValue(0); self.status_lbl.setText(f"Przygotowuję {mc_ver}...")
        self._log(f"=== {'Uruchamianie' if launch_after else 'Instalacja'}: {prof['name']} ({mc_ver}) ===")
        self._install_worker = InstallWorker(mc_ver, self._base_dir(), fabric_loader=fl)
        self._install_worker.log.connect(self._log)
        self._install_worker.progress.connect(self._on_install_progress)
        self._install_worker.finished_ok.connect(self._on_install_done)
        self._install_worker.failed.connect(self._on_install_failed)
        self._install_worker.start()

    def _on_install_progress(self, label: str, done: int, total: int) -> None:
        pct = int((done / total) * 100) if total else 100
        self.progress_bar.setValue(pct); self.progress_bar.setFormat(f"{label}: {done}/{total} ({pct}%)")
        self.status_lbl.setText(f"Pobieranie: {label} ({done}/{total})")

    def _on_install_failed(self, msg: str) -> None:
        self._set_busy(False); self._hero_status = ("BŁĄD", "#f87171"); self._refresh_home_cards()
        self.progress_bar.setValue(0); self.status_lbl.setText("Błąd instalacji — zobacz zakładkę Konsola.")
        self._log(f"[BŁĄD] {msg}"); QMessageBox.critical(self, "Błąd instalacji", msg)

    def _on_install_done(self, vjson: dict[str, Any]) -> None:
        self.progress_bar.setValue(100); self.progress_bar.setFormat("Gotowe (100%)")
        if not self._launch_after_install:
            self._set_busy(False); self._hero_status = ("GOTOWY", "#4ade80"); self._refresh_home_cards()
            self.status_lbl.setText(f"Zainstalowano {vjson['id']}."); return
        prof = self._active_profile()
        req_java = int(vjson.get("javaVersion", {}).get("majorVersion", 8))
        try:
            java_bin = core.select_java(req_java, self.cfg.get("java_path", ""))
            java_major = core.probe_java_major(java_bin) or req_java
            ram_mb = core.parse_ram_to_mb(str(prof.get("ram", self.cfg.get("ram", "4G"))))
            base_dir = self._base_dir(); game_dir = core.profile_game_dir(prof, base_dir)
            game_dir.mkdir(parents=True, exist_ok=True)
            if prof.get("loader") == "fabric":
                java_issues = core.check_mods_java_compat(game_dir / "mods", java_major)
                if java_issues:
                    lines = "\n".join(
                        f"• {it['filename']} (wymaga Java {it['required_java']}+, wykryto Java {it['current_java']})"
                        for it in java_issues
                    )
                    ans = QMessageBox.question(
                        self,
                        "Niezgodne mody z wersją Javy",
                        f"Te mody wymagają nowszej Javy i spowodują crash gry:\n\n{lines}\n\n"
                        "Czy wyłączyć je automatycznie (.disabled) i uruchomić grę?",
                    )
                    if ans == QMessageBox.StandardButton.Yes:
                        for it in java_issues:
                            core.toggle_local_mod(it["path"])
                            self._log(f"[UWAGA] Auto-wyłączono mod (wymaga Java {it['required_java']}+): {it['filename']}")
                        self._refresh_local_mods()
                    else:
                        self._set_busy(False); self._hero_status = ("GOTOWY", "#4ade80"); self._refresh_home_cards()
                        return
            preset_args = core.JVM_PRESETS.get(str(self.cfg.get("jvm_preset", "standard")), {}).get("args", "").split()
            custom_args = (prof.get("extra_jvm_args") or self.cfg.get("extra_jvm_args") or "").split()
            wrapper: list[str] = []
            if self.cfg.get("use_gamemode") and self.has_gamemode: wrapper.append("gamemoderun")
            if self.cfg.get("use_mangohud") and self.has_mangohud: wrapper.append("mangohud")
            cmd = core.build_launch_command(
                vjson=vjson, game_dir=game_dir, username=self.cfg["username"],
                ram_mb=ram_mb, java_bin=java_bin, assets_root_dir=base_dir,
                extra_jvm_args=preset_args + custom_args,
                width=int(prof.get("width") or self.cfg.get("width") or 0),
                height=int(prof.get("height") or self.cfg.get("height") or 0),
                server=str(prof.get("server", "")),
                fullscreen=bool(self.cfg.get("fullscreen", False)),
                wrapper_prefix=wrapper or None,
            )
        except Exception as e:
            self._set_busy(False); self._hero_status = ("GOTOWY", "#4ade80"); self._refresh_home_cards()
            self._log(f"[BŁĄD] {e}"); QMessageBox.warning(self, "Nie można uruchomić Minecrafta", str(e)); return

        core.mark_profile_played(prof["id"], 0)
        self._hero_status = ("DZIAŁA", "#38bdf8"); self._refresh_home_cards()
        self.status_lbl.setText(f"Minecraft ({prof['name']}) działa...")
        self.play_btn.setText("  ZATRZYMAJ"); self.play_btn.setObjectName("stopBtn")
        self.play_btn.style().unpolish(self.play_btn); self.play_btn.style().polish(self.play_btn)
        self.play_btn.setEnabled(True)

        env_overrides = core.parse_env_vars(str(self.cfg.get("custom_env", "")))
        run_env = os.environ.copy()
        run_env.update(env_overrides)
        pre_cmd = str(self.cfg.get("pre_launch_cmd", "")).strip()
        post_cmd = str(self.cfg.get("post_exit_cmd", "")).strip()
        if pre_cmd:
            self._log(f"[INFO] Polecenie przed startem: {pre_cmd}")
            try:
                subprocess.run(pre_cmd, shell=True, cwd=str(game_dir), env=run_env, timeout=30, check=False)
            except Exception as pe:
                self._log(f"[UWAGA] Błąd polecenia przed startem: {pe}")

        if self.cfg.get("auto_backup_world"):
            try:
                worlds = core.list_worlds(game_dir)
                if worlds:
                    newest = max(worlds, key=lambda w: w["path"].stat().st_mtime)
                    bp = core.backup_world(newest["path"], game_dir / "backups")
                    self._log(f"[OK] Auto-backup świata przed startem: {bp.name}")
            except Exception as be:
                self._log(f"[UWAGA] Nie udało się zrobić auto-backupu: {be}")

        self._game_runner = GameRunner(cmd, game_dir, env=run_env, post_cmd=post_cmd)
        self._game_runner.log.connect(self._log)
        self._game_runner.exited.connect(self._on_game_exited)
        self._game_runner.failed.connect(self._on_game_failed)
        self._game_runner.start()
        after = str(self.cfg.get("after_launch", "keep"))
        if after == "minimize":
            self.showMinimized()
        elif after == "close":
            QTimer.singleShot(400, self.close)

    def _reset_play_btn(self) -> None:
        self.play_btn.setText("  GRAJ"); self.play_btn.setObjectName("playBtn")
        self.play_btn.style().unpolish(self.play_btn); self.play_btn.style().polish(self.play_btn)
        self._hero_status = ("GOTOWY", "#4ade80"); self._set_busy(False)

    def _on_game_exited(self, code: int, elapsed_sec: int) -> None:
        self._reset_play_btn()
        core.mark_profile_played(self._active_profile()["id"], elapsed_sec)
        self.profiles = core.load_profiles(self.cfg); self._refresh_home_cards()
        self.status_lbl.setText(f"Gra zakończona (kod: {code}, czas: {core.format_playtime(elapsed_sec)}).")
        self._log(f"[INFO] Gra zakończona (kod: {code}, sesja: {core.format_playtime(elapsed_sec)}).")
        if self.isMinimized(): self.showNormal()
        if code != 0 and self.cfg.get("auto_open_crash", True):
            crash = core.analyze_latest_crash(self._active_game_dir())
            if crash and (time.time() - float(crash.get("mtime_ts", 0))) < 180:
                self._log(f"[BŁĄD] Wykryto crash: {crash['summary_title']}")
                CrashReportDialog(self, crash, self._active_mods_dir()).exec()

    def _on_game_failed(self, msg: str) -> None:
        self._reset_play_btn(); self._refresh_home_cards()
        self._log(f"[BŁĄD] {msg}"); QMessageBox.critical(self, "Błąd uruchamiania", msg)

    # --- Konsola ---

    def _console_matches(self, text: str) -> bool:
        lvl = getattr(self, "_console_level", "all")
        low = text.lower()
        if lvl == "err" and not any(k in low for k in ("[błąd]", "error", "exception", "crash", "failed")):
            return False
        if lvl == "warn" and not any(k in low for k in ("[uwaga]", "warn")):
            return False
        if lvl == "ok" and "[ok]" not in low:
            return False
        flt = self.console_filter.text().strip().lower()
        return (not flt) or (flt in low)

    def _set_console_level(self, level: str) -> None:
        self._console_level = level
        for k, btn in self.console_level_btns.items():
            btn.setChecked(k == level)
        self._rebuild_console_view()

    def _log(self, text: str) -> None:
        self._console_all_lines.append(text)
        if len(self._console_all_lines) > 5000:
            self._console_all_lines = self._console_all_lines[-4000:]
        if self._console_matches(text):
            self.console.appendPlainText(text)
            if self.autoscroll_cb.isChecked():
                self.console.moveCursor(QTextCursor.MoveOperation.End)
        total_cnt = len(self._console_all_lines)
        if hasattr(self, "console_count_lbl"):
            self.console_count_lbl.setText(f"{total_cnt} linii")
        if hasattr(self, "mini_log_badge"):
            self.mini_log_badge.setText(f"{total_cnt} linii")
        tail: list[str] = []
        for line in self._console_all_lines[-5:]:
            if len(line) <= 44:
                tail.append(line)
            else:
                cut = line[:42]
                if " " in cut[22:]:
                    cut = cut.rsplit(" ", 1)[0]
                tail.append(cut.rstrip(" ,;:(") + "…")
        self.mini_console.setPlainText("\n".join(tail))
        self.mini_console.moveCursor(QTextCursor.MoveOperation.Start)

    def _rebuild_console_view(self) -> None:
        shown = [l for l in self._console_all_lines if self._console_matches(l)]
        self.console.setPlainText("\n".join(shown))
        if hasattr(self, "console_count_lbl"):
            self.console_count_lbl.setText(f"{len(shown)}/{len(self._console_all_lines)}")
        if self.autoscroll_cb.isChecked():
            self.console.moveCursor(QTextCursor.MoveOperation.End)

    def _clear_console(self) -> None:
        self._console_all_lines.clear(); self.console.clear(); self.mini_console.clear()
        if hasattr(self, "console_count_lbl"):
            self.console_count_lbl.setText("0 linii")
        if hasattr(self, "mini_log_badge"):
            self.mini_log_badge.setText("0 linii")

    def _save_console_log(self) -> None:
        dest, _ = QFileDialog.getSaveFileName(self, "Zapisz logi", str(Path.home() / "proximv-log.txt"), "Plik tekstowy (*.txt)")
        if dest:
            Path(dest).write_text("\n".join(self._console_all_lines) + "\n", encoding="utf-8")
            self._log(f"[OK] Zapisano logi do {dest}")

    # --- Ustawienia ---

    def _set_polish_lang(self) -> None:
        opt = core.set_minecraft_option(self._active_game_dir(), "lang", "pl_pl")
        self._log(f"[OK] Ustawiono język polski (lang:pl_pl) w {opt}")
        QMessageBox.information(self, "Język polski", f"Ustawiono lang:pl_pl w:\n{opt}")

    def _clean_game_logs(self) -> None:
        removed = core.clear_old_logs(self._active_game_dir())
        self._log(f"[OK] Usunięto {removed} starych plików logów.")

    def _repair_game_files(self) -> None:
        prof = self._active_profile()
        mc_ver = prof.get("mc_version") or self.manifest.get("latest", {}).get("release", "")
        if not mc_ver:
            QMessageBox.warning(self, "Brak wersji", "Najpierw wybierz wersję w zakładce Profile."); return
        fl = str(prof.get("loader_version") or "latest") if prof.get("loader") == "fabric" else ""
        self._launch_after_install = False
        self._set_busy(True); self._hero_status = ("NAPRAWA", "#fbbf24"); self._refresh_home_cards()
        self._log(f"=== Naprawa plików gry: {mc_ver} ===")
        self._install_worker = InstallWorker(mc_ver, self._base_dir(), fabric_loader=fl, force_assets=True)
        self._install_worker.log.connect(self._log)
        self._install_worker.progress.connect(self._on_install_progress)
        self._install_worker.finished_ok.connect(self._on_install_done)
        self._install_worker.failed.connect(self._on_install_failed)
        self._install_worker.start()

    def _clear_manifest_cache(self) -> None:
        if core.MANIFEST_CACHE.exists():
            core.MANIFEST_CACHE.unlink(); self._log("[OK] Wyczyszczono cache manifestu wersji.")
        self._fetch_manifest(refresh=True)

    def _open_mc_options_dialog(self) -> None:
        dlg = McOptionsDialog(self, self._active_game_dir())
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._log(f"[OK] Zapisano opcje gry w {self._active_game_dir() / 'options.txt'}")

    def _refresh_disk_stats(self) -> None:
        st = core.get_storage_stats(self._base_dir())
        total = st["assets_mb"] + st["versions_mb"] + st["libraries_mb"] + st["mods_mb"] + st["saves_mb"] + st["backups_mb"] + st["icons_cache_mb"]
        self.disk_stats_lbl.setText(
            f"Łącznie: {total:.1f} MB  •  Zasoby: {st['assets_mb']} MB  •  Wersje: {st['versions_mb']} MB  •  "
            f"Biblioteki: {st['libraries_mb']} MB  •  Mody: {st['mods_mb']} MB  •  "
            f"Światy: {st['saves_mb']} MB  •  Backupy: {st['backups_mb']} MB  •  Ikony: {st['icons_cache_mb']} MB"
        )

    def _clear_icons_cache(self) -> None:
        removed = core.clear_mod_icons_cache()
        self._log(f"[OK] Wyczyszczono {removed} ikon z cache.")
        self._refresh_disk_stats()

    def _save_settings(self) -> None:
        self.cfg["game_dir"] = self.dir_edit.text().strip() or str(core.DEFAULT_GAME_DIR)
        self.cfg["java_path"] = self.java_edit.text().strip()
        self.cfg["jvm_preset"] = str(self.jvm_preset_combo.currentData() or "standard")
        self.cfg["extra_jvm_args"] = self.jvm_edit.text().strip()
        self.cfg["custom_env"] = self.env_edit.text().strip()
        self.cfg["pre_launch_cmd"] = self.pre_cmd_edit.text().strip()
        self.cfg["post_exit_cmd"] = self.post_cmd_edit.text().strip()
        self.cfg["width"] = self.width_spin.value(); self.cfg["height"] = self.height_spin.value()
        self.cfg["fullscreen"] = self.fullscreen_cb.isChecked()
        after = str(self.after_launch_combo.currentData() or "keep")
        self.cfg["after_launch"] = after
        self.cfg["minimize_on_launch"] = (after == "minimize")
        self.cfg["use_gamemode"] = self.gamemode_cb.isChecked()
        self.cfg["use_mangohud"] = self.mangohud_cb.isChecked()
        self.cfg["auto_backup_world"] = self.auto_backup_cb.isChecked()
        self.cfg["auto_open_crash"] = self.auto_crash_cb.isChecked()
        self.cfg["auto_check_updates"] = self.auto_check_upd_cb.isChecked()
        self.cfg["auto_install_updates"] = self.auto_install_upd_cb.isChecked()
        core.save_config(self.cfg)
        self._refresh_java_status(); self._refresh_home_cards()
        self._log(f"[OK] Zapisano ustawienia w {core.CONFIG_FILE}")

    def _browse_game_dir(self) -> None:
        c = QFileDialog.getExistingDirectory(self, "Wybierz główny katalog gry", self.dir_edit.text())
        if c: self.dir_edit.setText(c)

    def _browse_java(self) -> None:
        c, _ = QFileDialog.getOpenFileName(self, "Wybierz plik wykonywalny java", core.default_java_browse_dir())
        if c: self.java_edit.setText(c); self._refresh_java_status()

    def _show_java_dialog(self) -> None:
        ins = core.find_java_installations(); self._refresh_java_status()
        if not ins:
            QMessageBox.information(
                self,
                "Wykryte wersje Javy",
                f"Nie znaleziono Javy ({core.platform_display_name()}).\n\nZainstaluj:\n  {core.java_install_hint(21)}",
            )
            return
        QMessageBox.information(self, "Wykryte wersje Javy", "\n".join(f"• Java {v} — {p}" for v, p in ins))

    @staticmethod
    def _open_dir(path: Path) -> None:
        core.open_directory(path)

    def closeEvent(self, event: Any) -> None:
        self._anim_timer.stop()
        if self._mod_icon_worker and self._mod_icon_worker.isRunning():
            self._mod_icon_worker.requestInterruption()
            self._mod_icon_worker.wait(400)
        if self._game_runner and self._game_runner.isRunning():
            if QMessageBox.question(self, "Gra wciąż działa", "Minecraft działa. Zamknąć ProximV Launcher?") != QMessageBox.StandardButton.Yes:
                event.ignore(); return
            self._game_runner.stop()
            if not self._game_runner.wait(3000): self._game_runner.kill()
        event.accept()


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("ProximV Launcher")
    app.setDesktopFileName("proximv-launcher")
    if ICON_PATH.exists():
        app.setWindowIcon(QIcon(str(ICON_PATH)))
    win = LauncherWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
