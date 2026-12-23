#!/usr/bin/env python3
"""ProximV Launcher v2.0 — silnik + launcher terminalowy (tryb offline / non-premium).

Obsługuje:
- Vanilla (nowe i starsze wersje z manifestu Mojang)
- Fabric Loader (oficjalne Meta API Fabric + deduplikacja bibliotek Maven)
- Profile / instancje (izolowane katalogi, własny RAM, wersja, serwer, czas gry)
- Mody lokalne + wyszukiwanie i instalacja z Modrinth API
- Automatyczny dobór Javy i wykrywanie RAM systemu
Wyłącznie standardowa biblioteka Pythona 3 (bez pip / venv).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import platform
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

LAUNCHER_NAME = "proximv-launcher"
LAUNCHER_VERSION = "7.5.0"
GITHUB_REPO = "konradwruk04-spec/ProximV-Launcher"
GITHUB_RELEASES_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
GITHUB_RELEASES_URL = f"https://github.com/{GITHUB_REPO}/releases"

LAUNCHER_CHANGELOG: list[dict[str, Any]] = [
    {
        "version": "v7.5.0",
        "date": "2026-12-23",
        "title": "Automatyczne aktualizacje z GitHub Releases",
        "badge": "AKTUALNA",
        "items": [
            "Automatyczne sprawdzanie nowych wersji ProximV Launchera w tle (GitHub Releases API).",
            "Pobieranie i instalacja aktualizacji 1-kliknięciem z weryfikacją sumy SHA-256 oraz ochroną przed uszkodzonymi archiwami.",
            "Opcjonalna w pełni automatyczna instalacja aktualizacji i natychmiastowy restart launchera.",
            "Przycisk powiadomienia '↑ vX.Y.Z' w górnym pasku, karta Aktualizacje w Ustawieniach oraz skrót w palecie Ctrl+K.",
        ],
    },
    {
        "version": "v7.4.0",
        "date": "2026-12-23",
        "title": "Animacje startowe, Portal Intro i 12 motywów",
        "badge": "INTRO",
        "items": [
            "Nowe kinowe intro przy uruchamianiu launchera (3 style: Zorza + Logo, Portal Warp, Minimalistyczne) + przycisk 'Odtwórz intro' w Motywach i Ctrl+K.",
            "Płynna animacja wejścia pulpitu (kaskadowe odsłonięcie interfejsu po zniknięciu ekranu startowego).",
            "Ulepszony HeroBanner: podwójna orbitalna aureola za skinem 3D, unoszące się iskry, szklany połysk i delikatne oddychanie zorzy w całym oknie.",
            "2 nowe motywy (razem 12!): Tokyo Night i Synthwave Dusk oraz ulepszone karty podglądu motywów.",
            "Czytelne przycinanie długich podtytułów w górnym pasku i gładsza mini-konsola na pulpicie.",
        ],
    },
    {
        "version": "v7.3.0",
        "date": "2026-12-23",
        "title": "Glass Studio UI, Paleta Ctrl+K i Analizator Crashów",
        "badge": "UI",
        "items": [
            "Nowy styl szklanych kart (Glassmorphism), ambientowe zorze polarne w HeroBanner, prawdziwa perspektywa i holograficzny podest pod skinem 3D.",
            "2 nowe motywy (razem 10!): Midnight Glass i Obsidian Ember + regulacja intensywności poświaty i przełącznik Szklanych kart.",
            "Paleta poleceń Ctrl+K (szybkie wyszukiwanie akcji, profili, kont, motywów i zakładek).",
            "Automatyczny analizator ostatniego crasha (wykrywa brakujące zależności, złą wersję Javy, błędy Mixin / OOM / OpenGL).",
            "Szybkie akcje 2×3 (m.in. Mega FPS 40, Opcje gry, Ostatni crash), pasek zużycia RAM, filtry logów w Konsoli, auto-backup świata przed startem i Diagnostyka systemu.",
        ],
    },
    {
        "version": "v7.2.1",
        "date": "2026-12-23",
        "title": "Auto-zależności modów i ochrona wersji Javy",
        "badge": "FIX",
        "items": [
            "Automatyczne pobieranie wymaganych zależności z Modrinth (np. Forge Config API Port dla Remove Reloading Screen).",
            "Sprawdzanie zgodności modów Fabric (również zagnieżdżonych w META-INF/jars) z wersją Javy przed startem gry.",
            "C2ME przeniesiony z 'Polecane' do opcjonalnych (z ostrzeżeniem o Java 22+).",
        ],
    },
    {
        "version": "v7.2.0",
        "date": "2026-12-23",
        "title": "Płynne animacje przejść między opcjami",
        "badge": "ANIMACJE",
        "items": [
            "Animowane przejścia między wszystkimi zakładkami (4 style: Slajd + Fade, Pionowy, Zoom + Fade, Przenikanie).",
            "Płynnie przesuwający się świetlisty wskaźnik aktywnej opcji w panelu bocznym.",
            "Animowana zmiana tytułu w górnym pasku, podzakładek (Wersje/Mody) i delikatny błysk przy zmianie motywu.",
            "Przełącznik stylu animacji i 'Animacje UI' bezpośrednio w zakładce Motywy.",
        ],
    },
    {
        "version": "v7.1.0",
        "date": "2026-12-23",
        "title": "Mega Zestaw FPS (40 modów z wyborem)",
        "badge": "FPS",
        "items": [
            "Rozbudowano Zestaw FPS z 6 do aż 40 popularnych modów optymalizacyjnych z Modrinth (Fabric).",
            "Nowe okno wyboru modów FPS z presetami: Core (12), Polecane (26), Wszystkie (40), wyszukiwarką i opisem każdego moda.",
            "Automatyczne pomijanie modów niedostępnych dla wybranej wersji MC z czytelnym raportem w konsoli.",
        ],
    },
    {
        "version": "v7.0.0",
        "date": "2026-12-23",
        "title": "Wersje, Historia MC i Historia Launchera",
        "badge": "WERSJE",
        "items": [
            "Nowa zakładka 'Wersje': wszystkie wersje Minecrafta (Release, Snapshot, Beta, Alpha, Zainstalowane) z wyszukiwarką i filtrem.",
            "Historia aktualizacji Minecrafta (od Alpha/Beta/1.0 do 1.21+) z opisami najważniejszych nowości.",
            "Oś czasu (timeline) historii ProximV Launchera od v1.0 do v7.0.",
            "Usuwanie pobranych wersji z dysku, szybki wybór wersji dla profilu oraz eksport listy modów do .txt.",
            "Dopracowane karty, odznaki i przejrzysta hierarchia wizualna w całym oknie.",
        ],
    },
    {
        "version": "v6.0.0",
        "date": "2026-12-23",
        "title": "Wieloplatformowość (Linux, Windows, macOS)",
        "badge": "CROSS-OS",
        "items": [
            "Pełne wsparcie Linux, Windows 10/11 i macOS (Intel oraz Apple Silicon).",
            "Automatyczne wykrywanie katalogów danych, Javy, RAM-u i separatora classpath.",
            "Instalatory install-app.sh, install-windows.bat, install-macos.command oraz build-release.py (PyInstaller).",
            "Gotowy workflow GitHub Actions oraz paczki do pobrania w dist-site/ (z SHA256SUMS.txt i downloads.json).",
        ],
    },
    {
        "version": "v5.3.0",
        "date": "2026-12-23",
        "title": "Zestaw FPS, edytor options.txt i statystyki dysku",
        "badge": "POWER",
        "items": [
            "Zestaw FPS (1-klik) dla Fabric: Fabric API, Sodium, Lithium, FerriteCore, Entity Culling, ImmediatelyFast.",
            "Graficzny edytor opcji gry (options.txt): język, render/simulation distance, FPS, FOV, jasność, GUI, VSync.",
            "Zmienne środowiskowe (Linux), hooki przed startem / po wyjściu i karta użycia dysku z czyszczeniem cache ikon.",
        ],
    },
    {
        "version": "v5.2.0",
        "date": "2026-12-23",
        "title": "Resourcepacki, Shadery, ulubione serwery i skróty",
        "badge": "DODATKI",
        "items": [
            "Nowe zakładki Resourcepacki i Shadery z ikonami pack.png oraz wyszukiwanie ich na Modrinth.",
            "Ulubione serwery (★) na pulpicie, eksport / import profili JSON i przyciski Napraw pliki / Wyczyść logi / Język PL.",
            "Skróty klawiszowe: Ctrl+1..9, Ctrl+Return (GRAJ), Ctrl+T (losuj motyw).",
        ],
    },
    {
        "version": "v5.1.0",
        "date": "2026-12-23",
        "title": "Twórca Panixyu, Discord i ikony modów",
        "badge": "MODY",
        "items": [
            "Karty modów z prawdziwymi ikonami z fabric.mod.json / quilt.mod.json oraz cache'owanymi ikonami z Modrinth.",
            "Nowa wektorowa ikona ProximV (biało-fioletowe orbitalne P) w aplikacji i menu systemu.",
            "Sekcja twórcy Panixyu z bezpośrednim linkiem i przyciskiem Discord.",
        ],
    },
    {
        "version": "v5.0.0",
        "date": "2026-12-23",
        "title": "Wielka przebudowa wizualna i skin 3D",
        "badge": "DESIGN",
        "items": [
            "Ambientowe tło, górny pasek nagłówka, dynamiczne ikony SVG i większe okno 1240×800.",
            "Postać / skin Minecraft 3D na świetlistym podeście z wgrywaniem własnych skinów PNG (64×64 / 64×32).",
            "Bento dashboard z kartami statystyk, szybkimi akcjami 2×2 i podglądem ostatnich logów.",
        ],
    },
    {
        "version": "v4.0.0",
        "date": "2026-12-21",
        "title": "Galeria 8 motywów, ping SLP i Światy",
        "badge": "MOTYWY",
        "items": [
            "8 motywów z podglądem na żywo i animowany baner QPainter.",
            "Prawdziwy ping serwera Minecraft (SLP), zakładka Światy z backupem ZIP i mini galerią screenshotów.",
            "Presety flag JVM (Aikar's, ZGC Java 21+, Lekkie), Fullscreen, GameMode i MangoHud.",
        ],
    },
    {
        "version": "v3.0.0",
        "date": "2026-12-21",
        "title": "Menedżer wielu kont offline",
        "badge": "KONTA",
        "items": [
            "Dedykowana zakładka Konta z etykietami, awatarami 8×8, UUID i szybkim przełączaniem z 3 miejsc.",
            "Pierwsze 4 motywy kolorystyczne i gradientowy przycisk GRAJ.",
        ],
    },
    {
        "version": "v2.0.0",
        "date": "2026-12-21",
        "title": "Profile, Fabric Loader i Modrinth",
        "badge": "SILNIK",
        "items": [
            "Wsparcie dla Fabric Loader z oficjalnego Meta API i izolowanych profili / instancji.",
            "Wbudowana wyszukiwarka i instalator modów z Modrinth API oraz kolorowana konsola.",
        ],
    },
    {
        "version": "v1.0.0",
        "date": "2026-12-20",
        "title": "Pierwsze wydanie ProximV Launcher",
        "badge": "START",
        "items": [
            "Lekki launcher CLI + pierwsze okno PySide6 dla Minecrafta w trybie offline (non-premium).",
            "Pobieranie oficjalnych plików z manifestu Mojang z weryfikacją SHA-1 i automatycznym doborem Javy.",
        ],
    },
]

MC_VERSION_HISTORY: list[dict[str, str]] = [
    {"id": "1.21.4", "era": "Release", "name": "The Garden Awakens", "date": "2024-12", "desc": "Blady ogród (Pale Garden), Creaking, żywica i cegły z żywicy."},
    {"id": "1.21.2", "era": "Release", "name": "Bundles of Bravery", "date": "2024-10", "desc": "Woreczki (Bundles) w grze i tryb Hardcore."},
    {"id": "1.21", "era": "Release", "name": "Tricky Trials", "date": "2024-06", "desc": "Komnaty prób (Trial Chambers), Breeze, Bogged, Mace i Crafter."},
    {"id": "1.20.5", "era": "Release", "name": "Armored Paws", "date": "2024-04", "desc": "Pancerniki, wilcza zbroja i nowe odmiany wilków (Java 21)."},
    {"id": "1.20", "era": "Release", "name": "Trails & Tales", "date": "2023-06", "desc": "Biom wiśniowy (Cherry Grove), archeologia, Sniffer, wielbłądy i bambus."},
    {"id": "1.19", "era": "Release", "name": "The Wild Update", "date": "2022-06", "desc": "Deep Dark, Warden, Ancient City, las namorzynowy, żaby i Allay."},
    {"id": "1.18", "era": "Release", "name": "Caves & Cliffs: Part II", "date": "2021-11", "desc": "Nowa generacja świata, wysokie góry i ogromne jaskinie (Java 17)."},
    {"id": "1.17", "era": "Release", "name": "Caves & Cliffs: Part I", "date": "2021-06", "desc": "Miedź, ametyst, axolotl, kozice, Glow Squid i Deepslate."},
    {"id": "1.16", "era": "Release", "name": "Nether Update", "date": "2020-06", "desc": "Nowe biomy Netheru, Pigliny, Netherite, Bastiony i Respawn Anchor."},
    {"id": "1.15", "era": "Release", "name": "Buzzy Bees", "date": "2019-12", "desc": "Pszczoły, miód, ule i duże poprawki wydajności."},
    {"id": "1.14", "era": "Release", "name": "Village & Pillage", "date": "2019-04", "desc": "Przebudowa wiosek, handel, Pillagerzy, rajdy, kusze i pandy."},
    {"id": "1.13", "era": "Release", "name": "Update Aquatic", "date": "2018-07", "desc": "Nowe oceany, rafy koralowe, delfiny, trójząb, Phantom i wraki."},
    {"id": "1.12", "era": "Release", "name": "World of Color", "date": "2017-06", "desc": "Beton, terakota, papugi, księga receptur i Advancements."},
    {"id": "1.11", "era": "Release", "name": "Exploration Update", "date": "2016-11", "desc": "Woodland Mansion, lamy, Shulker Box i Totem Nieśmiertelności."},
    {"id": "1.10", "era": "Release", "name": "Frostburn Update", "date": "2016-06", "desc": "Niedźwiedzie polarne, Stray, Husk i Magma Block."},
    {"id": "1.9", "era": "Release", "name": "Combat Update", "date": "2016-02", "desc": "Tarcze, czas odnowienia ataku, Elytra, druga ręka i nowy End."},
    {"id": "1.8", "era": "Release", "name": "Bountiful Update", "date": "2014-09", "desc": "Ocean Monument, Guardians, slime block i kultowe PvP (1.8.9)."},
    {"id": "1.7.2", "era": "Release", "name": "The Update that Changed the World", "date": "2013-10", "desc": "Mesa, Savanna, Roofed Forest, kolorowe szkło i nowa generacja biomów."},
    {"id": "1.6", "era": "Release", "name": "Horse Update", "date": "2013-07", "desc": "Konie, osły, muły, smycz, dywany i utwardzona glina."},
    {"id": "1.5", "era": "Release", "name": "Redstone Update", "date": "2013-03", "desc": "Hoppery, komparatory, bloki redstone i kwarc."},
    {"id": "1.4", "era": "Release", "name": "Pretty Scary Update", "date": "2012-10", "desc": "Wither, Beacon, kowadła, wiedźmy i nietoperze."},
    {"id": "1.3", "era": "Release", "name": "Aktualizacja 1.3", "date": "2012-08", "desc": "Szmaragdy, handel z wieśniakami, świątynie i książki z piórem."},
    {"id": "1.2", "era": "Release", "name": "Aktualizacja 1.2", "date": "2012-03", "desc": "Dżungla, oceloty, Iron Golem i wysokość świata 256 bloków."},
    {"id": "1.0", "era": "Release", "name": "Adventure Update (Premiera)", "date": "2011-11", "desc": "Oficjalna premiera Minecrafta: End, Ender Dragon, zaklinanie i alchemia."},
    {"id": "b1.7.3", "era": "Beta", "name": "Beta 1.7.3", "date": "2011-07", "desc": "Kultowa wersja Beta — tłoki (pistony) i nożyce bez paska głodu."},
    {"id": "b1.0", "era": "Beta", "name": "Minecraft Beta 1.0", "date": "2010-12", "desc": "Początek ery Beta, działające liście i ulepszone wyposażenie."},
    {"id": "a1.2.0", "era": "Alpha", "name": "Halloween Update", "date": "2010-10", "desc": "Dodano Nether, biomy, dynie, zegarek i wędki."},
    {"id": "a1.0.4", "era": "Alpha", "name": "Minecraft Alpha", "date": "2010-07", "desc": "Klasyczne początki survivalu, pierwsze kopalnie, potwory i redstone."},
]


def get_mc_version_note(version_id: str) -> str:
    vid = version_id.strip()
    for item in MC_VERSION_HISTORY:
        if vid == item["id"]:
            return f"{item['name']} — {item['desc']}"
    for item in MC_VERSION_HISTORY:
        if vid.startswith(item["id"] + ".") or vid.startswith(item["id"] + "-"):
            return f"{item['name']} ({item['id']}) — {item['desc']}"
    parts = vid.split(".")
    if len(parts) >= 2:
        minor = ".".join(parts[:2])
        for item in MC_VERSION_HISTORY:
            if item["id"] == minor:
                return f"{item['name']} ({minor}) — {item['desc']}"
    return ""


def delete_installed_version(game_dir: Path, version_id: str) -> bool:
    vdir = game_dir / "versions" / version_id
    if vdir.exists() and vdir.is_dir():
        shutil.rmtree(vdir)
        return True
    return False


def export_mods_list(mods_dir: Path, dest: Path) -> Path:
    mods = list_local_mods(mods_dir, with_metadata=True)
    lines = [
        f"ProximV Launcher v{LAUNCHER_VERSION} — Lista modów",
        f"Folder: {mods_dir}",
        f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Liczba modów: {len(mods)}",
        "-" * 52,
    ]
    for m in mods:
        state = "ON " if m["enabled"] else "OFF"
        ver = f" v{m['version']}" if m.get("version") else ""
        lines.append(f"[{state}] {m.get('display_name') or m['name']}{ver} ({m['filename']})")
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dest
LAUNCHER_CREATOR = "Panixyu"
LAUNCHER_DISCORD_URL = "https://discord.gg/ybRFgZDyQ"

JVM_PRESETS: dict[str, dict[str, str]] = {
    "standard": {
        "name": "Standardowe",
        "desc": "Czyste ustawienia JVM (bez dodatkowych flag).",
        "args": "",
    },
    "aikars": {
        "name": "Aikar's Flags (G1GC)",
        "desc": "Popularne flagi optymalizujące GC — stabilniejsze FPS przy 4–12 GB RAM.",
        "args": (
            "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 "
            "-XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC -XX:+AlwaysPreTouch "
            "-XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 -XX:G1HeapRegionSize=8M "
            "-XX:G1ReservePercent=20 -XX:G1HeapWastePercent=5 -XX:G1MixedGCCountTarget=4 "
            "-XX:InitiatingHeapOccupancyPercent=15 -XX:G1MixedGCLiveThresholdPercent=90 "
            "-XX:G1RSetUpdatingPauseTimePercent=5 -XX:SurvivorRatio=32 "
            "-XX:+PerfDisableSharedMem -XX:MaxTenuringThreshold=1"
        ),
    },
    "zgc": {
        "name": "Generational ZGC (Java 21+)",
        "desc": "Bardzo niskie opóźnienia GC dla nowoczesnego Minecrafta (1.20.5+).",
        "args": "-XX:+UseZGC -XX:+ZGenerational -XX:+AlwaysPreTouch",
    },
    "balanced": {
        "name": "Lekkie / Zbalansowane",
        "desc": "Kompaktowe flagi G1GC dobre na słabszy komputer.",
        "args": "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=50 -XX:+UnlockExperimentalVMOptions",
    },
}

MANIFEST_URL = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
RESOURCES_BASE_URL = "https://resources.download.minecraft.net"
FABRIC_META_URL = "https://meta.fabricmc.net/v2"
MODRINTH_API_URL = "https://api.modrinth.com/v2"
DEFAULT_MAVEN_URL = "https://libraries.minecraft.net/"

def detect_mojang_os() -> str:
    """Zwraca identyfikator systemu zgodny z manifestem Mojang: 'windows', 'osx' lub 'linux'."""
    sys_name = platform.system().lower()
    if sys_name.startswith("win"):
        return "windows"
    if sys_name == "darwin":
        return "osx"
    return "linux"


def platform_display_name() -> str:
    os_key = detect_mojang_os()
    return {"windows": "Windows", "osx": "macOS", "linux": "Linux"}.get(os_key, os_key)


def _default_dirs() -> tuple[Path, Path]:
    os_key = detect_mojang_os()
    if os_key == "windows":
        appdata = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        return appdata / "ProximVLauncher", appdata / ".proximv-minecraft"
    if os_key == "osx":
        sup = Path.home() / "Library" / "Application Support"
        return sup / "ProximVLauncher", sup / "proximv-minecraft"
    xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return xdg / "mc-launcher", Path.home() / ".minecraft-cli"


CONFIG_DIR, DEFAULT_GAME_DIR = _default_dirs()
CONFIG_FILE = CONFIG_DIR / "config.json"
PROFILES_FILE = CONFIG_DIR / "profiles.json"
SKINS_DIR = CONFIG_DIR / "skins"
MOD_ICONS_CACHE_DIR = CONFIG_DIR / "mod_icons"
MANIFEST_CACHE = CONFIG_DIR / "version_manifest_v2.json"

USER_AGENT = f"{LAUNCHER_NAME}/{LAUNCHER_VERSION} ({platform_display_name()}; Python3)"
MAX_WORKERS = 12
HTTP_TIMEOUT = 30
HTTP_RETRIES = 3

USE_COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def _c(text: str, code: str) -> str:
    if not USE_COLOR:
        return text
    return f"\033[{code}m{text}\033[0m"


def info(msg: str) -> None:
    print(f"{_c('[INFO]', '36')} {msg}")


def ok(msg: str) -> None:
    print(f"{_c('[OK]', '32')} {msg}")


def warn(msg: str) -> None:
    print(f"{_c('[UWAGA]', '33')} {msg}", file=sys.stderr)


def err(msg: str) -> None:
    print(f"{_c('[BŁĄD]', '31')} {msg}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Pomocnicze: UUID, walidacja, RAM, architektura
# ---------------------------------------------------------------------------

def offline_uuid(username: str) -> str:
    """Generuje deterministyczne UUID v3 zgodne z Minecraft OfflinePlayer."""
    digest = bytearray(hashlib.md5(f"OfflinePlayer:{username}".encode("utf-8")).digest())
    digest[6] = (digest[6] & 0x0F) | 0x30
    digest[8] = (digest[8] & 0x3F) | 0x80
    return uuid.UUID(bytes=bytes(digest)).hex


def offline_uuid_dashed(username: str) -> str:
    return str(uuid.UUID(hex=offline_uuid(username)))


def validate_username(username: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_]{3,16}", username))


def detect_system_ram_mb() -> int:
    os_key = detect_mojang_os()
    if os_key == "linux":
        try:
            for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
                if line.startswith("MemTotal:"):
                    return max(2048, int(line.split()[1]) // 1024)
        except (OSError, ValueError, IndexError):
            pass
    elif os_key == "osx":
        try:
            res = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, timeout=3, check=False)
            if res.returncode == 0 and res.stdout.strip().isdigit():
                return max(2048, int(res.stdout.strip()) // (1024 * 1024))
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    elif os_key == "windows":
        try:
            import ctypes

            class _MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            stat = _MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
                return max(2048, int(stat.ullTotalPhys // (1024 * 1024)))
        except Exception:
            pass
    return 16384


def open_directory(path: Path) -> None:
    """Otwiera katalog w systemowym menedżerze plików (Linux / Windows / macOS)."""
    path.mkdir(parents=True, exist_ok=True)
    os_key = detect_mojang_os()
    if os_key == "windows":
        os.startfile(str(path))  # type: ignore[attr-defined]
    elif os_key == "osx":
        subprocess.Popen(["open", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        subprocess.Popen(["xdg-open", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def parse_ram_to_mb(ram_str: str) -> int:
    s = ram_str.strip().upper()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([GMK]?)B?", s)
    if not m:
        raise ValueError(f"Nieprawidłowy format RAM: '{ram_str}' (użyj np. 2G, 4G, 4096M)")
    val = float(m.group(1))
    unit = m.group(2)
    if unit == "G":
        mb = int(val * 1024)
    elif unit == "M":
        mb = int(val)
    elif unit == "K":
        mb = max(256, int(val / 1024))
    else:
        mb = int(val * 1024) if val <= 64 else int(val)
    if mb < 512:
        raise ValueError(f"Za mało RAM: {mb} MB (minimum 512 MB)")
    return mb


def format_playtime(seconds: int) -> str:
    if seconds < 60:
        return "< 1 min"
    mins = seconds // 60
    if mins < 60:
        return f"{mins} min"
    hours = mins // 60
    rem = mins % 60
    return f"{hours}h {rem}m" if rem else f"{hours}h"


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", text.strip().lower()).strip("-")
    return s or "profil"


def detect_host_arch() -> str:
    machine = platform.machine().lower()
    if machine in ("x86_64", "amd64"):
        return "x86_64"
    if machine in ("aarch64", "arm64"):
        return "arm64"
    if machine in ("i386", "i686", "x86"):
        return "x86"
    if "arm" in machine:
        return "arm"
    return machine


def arch_bits() -> str:
    return "64" if platform.architecture()[0].startswith("64") else "32"


# ---------------------------------------------------------------------------
# Konfiguracja i profile / instancje
# ---------------------------------------------------------------------------

def load_config() -> dict[str, Any]:
    defaults: dict[str, Any] = {
        "username": "Steve",
        "accounts": ["Steve"],
        "accounts_data": [],
        "theme": "aurora",
        "animations": True,
        "transition": "slide",
        "intro_style": "aurora",
        "glass_cards": True,
        "glow_intensity": 100,
        "auto_backup_world": False,
        "auto_open_crash": True,
        "auto_check_updates": True,
        "auto_install_updates": False,
        "fullscreen": False,
        "minimize_on_launch": False,
        "after_launch": "keep",
        "use_gamemode": False,
        "use_mangohud": False,
        "jvm_preset": "standard",
        "favorite_servers": [],
        "custom_env": "",
        "pre_launch_cmd": "",
        "post_exit_cmd": "",
        "version": "",
        "ram": "4G",
        "game_dir": str(DEFAULT_GAME_DIR),
        "java_path": "",
        "extra_jvm_args": "",
        "width": 0,
        "height": 0,
        "active_profile": "default",
    }
    if not CONFIG_FILE.exists():
        defaults["accounts_data"] = [make_account("Steve", tag="Główne konto")]
        return defaults
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            defaults.update(data)
            if not isinstance(defaults.get("favorite_servers"), list):
                defaults["favorite_servers"] = []
            if defaults.get("after_launch") not in ("keep", "minimize", "close"):
                defaults["after_launch"] = "minimize" if defaults.get("minimize_on_launch") else "keep"
            accts = defaults.get("accounts")
            if not isinstance(accts, list) or not accts:
                defaults["accounts"] = [defaults["username"]]
            elif defaults["username"] not in accts:
                defaults["accounts"].insert(0, defaults["username"])
            adata = defaults.get("accounts_data")
            if not isinstance(adata, list) or not adata:
                defaults["accounts_data"] = [
                    make_account(name, tag="Główne konto" if i == 0 else "")
                    for i, name in enumerate(defaults["accounts"])
                ]
            else:
                names = {a.get("username") for a in adata if isinstance(a, dict)}
                for name in defaults["accounts"]:
                    if name not in names:
                        adata.append(make_account(name))
    except (OSError, json.JSONDecodeError) as e:
        warn(f"Nie udało się odczytać konfiguracji ({e}), używam domyślnej.")
        defaults["accounts_data"] = [make_account(defaults["username"], tag="Główne konto")]
    return defaults


def save_config(cfg: dict[str, Any]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(
        json.dumps(cfg, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def account_skin_path(username: str) -> Path:
    return SKINS_DIR / f"{slugify(username or 'steve')}.png"


def make_account(username: str, tag: str = "", last_used: str = "") -> dict[str, Any]:
    return {
        "username": username.strip() or "Steve",
        "tag": tag.strip(),
        "last_used": last_used or datetime.now().strftime("%Y-%m-%d %H:%M"),
        "type": "offline",
    }


def list_accounts(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    raw = cfg.get("accounts_data")
    if isinstance(raw, list) and raw:
        return [a for a in raw if isinstance(a, dict) and a.get("username")]
    names = cfg.get("accounts") or [cfg.get("username", "Steve")]
    out = [make_account(n, tag="Główne konto" if i == 0 else "") for i, n in enumerate(names)]
    cfg["accounts_data"] = out
    return out


def set_active_account(cfg: dict[str, Any], username: str, tag: str | None = None) -> dict[str, Any]:
    u = username.strip()
    if not u:
        return make_account(cfg.get("username", "Steve"))
    accts = list_accounts(cfg)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    found: dict[str, Any] | None = None
    for a in accts:
        if a["username"].lower() == u.lower():
            a["username"] = u
            a["last_used"] = now
            if tag is not None:
                a["tag"] = tag.strip()
            found = a
            break
    if found is None:
        found = make_account(u, tag=(tag or ""), last_used=now)
        accts.insert(0, found)
    cfg["accounts_data"] = accts[:30]
    cfg["accounts"] = [a["username"] for a in cfg["accounts_data"]]
    cfg["username"] = u
    return found


def remove_account(cfg: dict[str, Any], username: str) -> bool:
    accts = list_accounts(cfg)
    if len(accts) <= 1:
        return False
    remaining = [a for a in accts if a["username"] != username]
    if len(remaining) == len(accts):
        return False
    cfg["accounts_data"] = remaining
    cfg["accounts"] = [a["username"] for a in remaining]
    if cfg.get("username") == username:
        cfg["username"] = remaining[0]["username"]
    return True


def add_saved_account(cfg: dict[str, Any], username: str) -> None:
    set_active_account(cfg, username)


def make_profile(
    profile_id: str,
    name: str,
    mc_version: str = "",
    loader: str = "vanilla",
    loader_version: str = "",
    ram: str = "4G",
    server: str = "",
    accent: str = "#22c55e",
    isolated: bool = False,
    extra_jvm_args: str = "",
    width: int = 0,
    height: int = 0,
) -> dict[str, Any]:
    return {
        "id": profile_id,
        "name": name,
        "mc_version": mc_version,
        "loader": loader,  # "vanilla" | "fabric"
        "loader_version": loader_version,
        "ram": ram,
        "server": server,
        "accent": accent,
        "isolated": isolated,
        "extra_jvm_args": extra_jvm_args,
        "width": width,
        "height": height,
        "last_played": "",
        "playtime_sec": 0,
    }


def load_profiles(cfg: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    if PROFILES_FILE.exists():
        try:
            data = json.loads(PROFILES_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list) and data:
                return data
        except (OSError, json.JSONDecodeError):
            pass
    c = cfg or load_config()
    default_profile = make_profile(
        profile_id="default",
        name="Domyślny",
        mc_version=str(c.get("version", "")),
        loader="vanilla",
        ram=str(c.get("ram", "4G")),
        extra_jvm_args=str(c.get("extra_jvm_args", "")),
        width=int(c.get("width", 0) or 0),
        height=int(c.get("height", 0) or 0),
        isolated=False,
    )
    return [default_profile]


def save_profiles(profiles: list[dict[str, Any]]) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    PROFILES_FILE.write_text(
        json.dumps(profiles, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def profile_game_dir(profile: dict[str, Any], base_dir: Path) -> Path:
    if profile.get("isolated"):
        return base_dir / "instances" / slugify(profile.get("id", "default"))
    return base_dir


def effective_version_id(profile: dict[str, Any]) -> str:
    mc_ver = str(profile.get("mc_version", "")).strip()
    if profile.get("loader") == "fabric" and profile.get("loader_version"):
        return f"fabric-loader-{profile['loader_version']}-{mc_ver}"
    return mc_ver


def mark_profile_played(profile_id: str, elapsed_sec: int = 0) -> None:
    profiles = load_profiles()
    changed = False
    for p in profiles:
        if p.get("id") == profile_id:
            p["last_played"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            if elapsed_sec > 0:
                p["playtime_sec"] = int(p.get("playtime_sec", 0)) + int(elapsed_sec)
            changed = True
            break
    if changed:
        save_profiles(profiles)


# ---------------------------------------------------------------------------
# Sieć / pobieranie
# ---------------------------------------------------------------------------

def sha1_file(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def http_get_bytes(url: str, timeout: int = HTTP_TIMEOUT, retries: int = HTTP_RETRIES) -> bytes:
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last_err = e
            if attempt < retries:
                time.sleep(0.5 * attempt)
    raise RuntimeError(f"Nie udało się pobrać {url}: {last_err}")


def http_get_json(url: str, timeout: int = HTTP_TIMEOUT) -> Any:
    return json.loads(http_get_bytes(url, timeout=timeout).decode("utf-8"))


def download_file(
    url: str,
    dest: Path,
    expected_sha1: str | None = None,
    force: bool = False,
) -> bool:
    """Pobiera plik do dest z opcjonalną weryfikacją SHA-1. Zwraca True jeśli pobrano."""
    if not force and dest.exists():
        if not expected_sha1:
            return False
        if sha1_file(dest) == expected_sha1.lower():
            return False

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f".{dest.name}.part.{threading.get_ident()}")
    last_err: Exception | None = None
    for attempt in range(1, HTTP_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            h = hashlib.sha1()
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp, tmp.open("wb") as out:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    h.update(chunk)
                    out.write(chunk)
            if expected_sha1 and h.hexdigest().lower() != expected_sha1.lower():
                raise RuntimeError(
                    f"Niezgodne SHA-1 dla {dest.name}: "
                    f"jest {h.hexdigest()}, oczekiwano {expected_sha1}"
                )
            tmp.replace(dest)
            return True
        except Exception as e:
            last_err = e
            if tmp.exists():
                try:
                    tmp.unlink()
                except OSError:
                    pass
            if attempt < HTTP_RETRIES:
                time.sleep(0.5 * attempt)
    raise RuntimeError(f"Błąd pobierania {url} -> {dest}: {last_err}")


# ---------------------------------------------------------------------------
# Manifest Mojang & Fabric Meta API
# ---------------------------------------------------------------------------

def fetch_manifest(use_cache: bool = True, max_age_sec: int = 3600) -> dict[str, Any]:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if use_cache and MANIFEST_CACHE.exists():
        age = time.time() - MANIFEST_CACHE.stat().st_mtime
        if age < max_age_sec:
            try:
                return json.loads(MANIFEST_CACHE.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                pass
    try:
        raw = http_get_bytes(MANIFEST_URL)
        data = json.loads(raw.decode("utf-8"))
        MANIFEST_CACHE.write_bytes(raw)
        return data
    except Exception as e:
        if MANIFEST_CACHE.exists():
            warn(f"Brak połączenia z manifestem ({e}), używam lokalnego cache.")
            return json.loads(MANIFEST_CACHE.read_text(encoding="utf-8"))
        raise


def list_installed_versions(game_dir: Path) -> list[str]:
    versions_dir = game_dir / "versions"
    if not versions_dir.exists():
        return []
    result: list[str] = []
    for entry in sorted(versions_dir.iterdir()):
        if not entry.is_dir():
            continue
        vjson_path = entry / f"{entry.name}.json"
        if not vjson_path.exists():
            continue
        if (entry / f"{entry.name}.jar").exists():
            result.append(entry.name)
            continue
        # Wersje Fabric dziedziczą jar po wersji bazowej (inheritsFrom)
        try:
            data = json.loads(vjson_path.read_text(encoding="utf-8"))
            base = data.get("inheritsFrom")
            if base and (versions_dir / base / f"{base}.jar").exists():
                result.append(entry.name)
        except (OSError, json.JSONDecodeError):
            pass
    return result


def get_version_json(version_id: str, game_dir: Path, manifest: dict[str, Any] | None = None) -> dict[str, Any]:
    vdir = game_dir / "versions" / version_id
    vjson_path = vdir / f"{version_id}.json"
    if vjson_path.exists():
        return json.loads(vjson_path.read_text(encoding="utf-8"))
    if manifest is None:
        manifest = fetch_manifest()
    entry = next((v for v in manifest.get("versions", []) if v["id"] == version_id), None)
    if not entry:
        raise ValueError(f"Nie znaleziono wersji '{version_id}' w manifeście Mojang.")
    raw = http_get_bytes(entry["url"])
    vdir.mkdir(parents=True, exist_ok=True)
    vjson_path.write_bytes(raw)
    return json.loads(raw.decode("utf-8"))


def fetch_fabric_loaders(mc_version: str) -> list[dict[str, Any]]:
    """Zwraca listę wersji Fabric Loader dla danej wersji MC."""
    encoded = urllib.parse.quote(mc_version, safe="")
    url = f"{FABRIC_META_URL}/versions/loader/{encoded}"
    data = http_get_json(url)
    if not isinstance(data, list):
        return []
    return data


def get_latest_stable_fabric_loader(mc_version: str) -> str:
    loaders = fetch_fabric_loaders(mc_version)
    if not loaders:
        raise RuntimeError(f"Fabric nie wspiera wersji Minecraft {mc_version}.")
    for item in loaders:
        loader = item.get("loader", {})
        if loader.get("stable"):
            return str(loader["version"])
    return str(loaders[0]["loader"]["version"])


def fetch_fabric_profile_json(mc_version: str, loader_version: str, base_dir: Path) -> dict[str, Any]:
    enc_mc = urllib.parse.quote(mc_version, safe="")
    enc_loader = urllib.parse.quote(loader_version, safe="")
    url = f"{FABRIC_META_URL}/versions/loader/{enc_mc}/{enc_loader}/profile/json"
    profile_id = f"fabric-loader-{loader_version}-{mc_version}"
    vdir = base_dir / "versions" / profile_id
    vjson_path = vdir / f"{profile_id}.json"
    if vjson_path.exists():
        return json.loads(vjson_path.read_text(encoding="utf-8"))
    raw = http_get_bytes(url)
    vdir.mkdir(parents=True, exist_ok=True)
    vjson_path.write_bytes(raw)
    return json.loads(raw.decode("utf-8"))


def merge_version_json(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    """Łączy profil loadera (np. Fabric) z bazowym JSON Mojang."""
    merged = dict(base)
    merged["id"] = overlay.get("id", base["id"])
    merged["inheritsFrom"] = base["id"]
    if overlay.get("mainClass"):
        merged["mainClass"] = overlay["mainClass"]
    if overlay.get("releaseTime"):
        merged["releaseTime"] = overlay["releaseTime"]
    if overlay.get("type"):
        merged["type"] = overlay["type"]

    # Połącz biblioteki: wpis z overlay nadpisuje tę samą parę (group, artifact, classifier)
    overlay_libs = overlay.get("libraries", [])
    overlay_keys = {maven_coord_key(lib.get("name", "")) for lib in overlay_libs if lib.get("name")}
    combined_libs = [
        lib for lib in base.get("libraries", [])
        if maven_coord_key(lib.get("name", "")) not in overlay_keys
    ]
    combined_libs.extend(overlay_libs)
    merged["libraries"] = combined_libs

    # Połącz argumenty JVM i game
    base_args = base.get("arguments")
    over_args = overlay.get("arguments")
    if isinstance(base_args, dict) or isinstance(over_args, dict):
        b_jvm = list((base_args or {}).get("jvm", []))
        b_game = list((base_args or {}).get("game", []))
        o_jvm = list((over_args or {}).get("jvm", []))
        o_game = list((over_args or {}).get("game", []))
        merged["arguments"] = {"jvm": b_jvm + o_jvm, "game": b_game + o_game}

    return merged


# ---------------------------------------------------------------------------
# Reguły OS, Maven coords, biblioteki i natywne pliki
# ---------------------------------------------------------------------------

def maven_coord_key(name: str) -> str:
    if not name or ":" not in name:
        return name
    clean = name.split("@", 1)[0]
    parts = clean.split(":")
    if len(parts) < 3:
        return clean
    group, artifact = parts[0], parts[1]
    classifier = parts[3] if len(parts) >= 4 else ""
    return f"{group}:{artifact}:{classifier}"


def maven_to_path_and_url(name: str, base_url: str = DEFAULT_MAVEN_URL) -> tuple[str, str] | None:
    if not name or ":" not in name:
        return None
    ext = "jar"
    coord = name
    if "@" in coord:
        coord, ext = coord.split("@", 1)
    parts = coord.split(":")
    if len(parts) < 3:
        return None
    group, artifact, version = parts[0], parts[1], parts[2]
    classifier = f"-{parts[3]}" if len(parts) >= 4 and parts[3] else ""
    rel = f"{group.replace('.', '/')}/{artifact}/{version}/{artifact}-{version}{classifier}.{ext}"
    url = f"{base_url.rstrip('/')}/{rel}"
    return rel, url


def rule_matches_os(os_rule: dict[str, Any], target_os: str | None = None) -> bool:
    current_os = target_os or detect_mojang_os()
    name = os_rule.get("name")
    if name:
        norm = "osx" if name == "macos" else name
        if norm != current_os:
            return False
    arch_pattern = os_rule.get("arch")
    if arch_pattern:
        host = detect_host_arch()
        candidates = {host}
        if host == "x86_64":
            candidates.update({"x64", "amd64"})
        elif host == "arm64":
            candidates.update({"aarch64"})
        elif host == "x86":
            candidates.update({"i386", "i686"})
        if not any(re.search(arch_pattern, c) for c in candidates):
            return False
    version_pattern = os_rule.get("version")
    if version_pattern:
        ver_str = platform.version() if current_os == "windows" else platform.release()
        if not re.search(version_pattern, ver_str):
            return False
    return True


def rules_allow(rules: list[dict[str, Any]] | None, enabled_features: set[str] | None = None) -> bool:
    if not rules:
        return True
    features = enabled_features or set()
    allowed = False
    for rule in rules:
        matches = True
        if "os" in rule and not rule_matches_os(rule["os"]):
            matches = False
        if matches and "features" in rule:
            for feat_name, required in rule["features"].items():
                if (feat_name in features) != bool(required):
                    matches = False
                    break
        if matches:
            allowed = rule.get("action") == "allow"
    return allowed


def library_matches_host_arch(lib_name: str, target_os: str | None = None, target_arch: str | None = None) -> bool:
    current_os = target_os or detect_mojang_os()
    host = target_arch or detect_host_arch()
    lower = lib_name.lower()

    if "natives-" not in lower:
        return True

    if current_os == "windows":
        if "natives-linux" in lower or "natives-macos" in lower or "natives-osx" in lower:
            return False
        if "natives-windows-arm64" in lower:
            return host == "arm64"
        if "natives-windows-x86" in lower and "x86_64" not in lower:
            return host == "x86"
        return True

    if current_os == "osx":
        if "natives-linux" in lower or "natives-windows" in lower:
            return False
        if "natives-macos-arm64" in lower:
            return host == "arm64"
        if "natives-macos" in lower and "arm64" not in lower:
            return host in ("x86_64", "arm64")
        return True

    if "natives-windows" in lower or "natives-macos" in lower or "natives-osx" in lower:
        return False
    if "natives-linux-arm64" in lower:
        return host == "arm64"
    if "natives-linux-arm32" in lower:
        return host == "arm"
    if "natives-linux-x86" in lower and "x86_64" not in lower:
        return host == "x86"
    return True


def extract_natives(jar_path: Path, natives_dir: Path, exclude: list[str] | None = None) -> None:
    excludes = exclude or ["META-INF/"]
    natives_dir.mkdir(parents=True, exist_ok=True)
    resolved_root = natives_dir.resolve()
    with zipfile.ZipFile(jar_path, "r") as zf:
        for member in zf.namelist():
            if member.endswith("/"):
                continue
            if any(member.startswith(ex) for ex in excludes):
                continue
            target = (natives_dir / member).resolve()
            if not target.is_relative_to(resolved_root):
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)


def resolve_libraries(
    vjson: dict[str, Any],
    assets_root_dir: Path,
) -> tuple[list[tuple[str, Path, str | None]], list[tuple[str, Path, str | None, list[str]]]]:
    """Zwraca (biblioteki_do_pobrania_i_cp, natywne_jary_do_rozpakowania)."""
    libs_dir = assets_root_dir / "libraries"
    artifacts: list[tuple[str, Path, str | None]] = []
    natives: list[tuple[str, Path, str | None, list[str]]] = []
    seen_paths: set[Path] = set()
    bits = arch_bits()

    for lib in vjson.get("libraries", []):
        name = lib.get("name", "")
        if not rules_allow(lib.get("rules")):
            continue
        if not library_matches_host_arch(name):
            continue

        downloads = lib.get("downloads", {})
        art = downloads.get("artifact")
        if art and art.get("path") and art.get("url"):
            dest = libs_dir / art["path"]
            if dest not in seen_paths:
                seen_paths.add(dest)
                artifacts.append((art["url"], dest, art.get("sha1")))
        elif not downloads.get("classifiers") and name:
            # Maven-style library (np. Fabric / Sponge Mixin / ASM)
            base_url = lib.get("url", DEFAULT_MAVEN_URL)
            resolved = maven_to_path_and_url(name, base_url)
            if resolved:
                rel, url = resolved
                dest = libs_dir / rel
                if dest not in seen_paths:
                    seen_paths.add(dest)
                    artifacts.append((url, dest, lib.get("sha1")))

        native_keys = lib.get("natives", {})
        cur_os = detect_mojang_os()
        os_native_key = native_keys.get(cur_os) or (native_keys.get("macos") if cur_os == "osx" else None)
        if os_native_key:
            classifier_key = os_native_key.replace("${arch}", bits)
            classifiers = downloads.get("classifiers", {})
            cinfo = classifiers.get(classifier_key)
            if cinfo and cinfo.get("path") and cinfo.get("url"):
                dest = libs_dir / cinfo["path"]
                excludes = lib.get("extract", {}).get("exclude", ["META-INF/"])
                natives.append((cinfo["url"], dest, cinfo.get("sha1"), excludes))

    return artifacts, natives


def _progress_bar(done: int, total: int, label: str) -> None:
    if not sys.stdout.isatty():
        if done == total:
            print(f"  {label}: {done}/{total}")
        return
    width = 28
    ratio = (done / total) if total else 1.0
    filled = int(width * ratio)
    bar = "#" * filled + "-" * (width - filled)
    sys.stdout.write(f"\r  {label}: [{bar}] {done}/{total} ({int(ratio * 100)}%)")
    sys.stdout.flush()
    if done >= total:
        sys.stdout.write("\n")
        sys.stdout.flush()


def download_batch(
    items: list[tuple[str, Path, str | None]],
    label: str,
    progress_cb: Callable[[str, int, int], None] | None = None,
) -> int:
    if not items:
        return 0
    total = len(items)
    done = 0
    downloaded = 0
    lock = threading.Lock()
    if progress_cb:
        progress_cb(label.strip(), 0, total)
    else:
        _progress_bar(0, total, label)

    def worker(item: tuple[str, Path, str | None]) -> bool:
        url, dest, sha1 = item
        return download_file(url, dest, expected_sha1=sha1)

    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futures = [ex.submit(worker, item) for item in items]
        for fut in concurrent.futures.as_completed(futures):
            did = fut.result()
            with lock:
                done += 1
                if did:
                    downloaded += 1
                if progress_cb:
                    progress_cb(label.strip(), done, total)
                else:
                    _progress_bar(done, total, label)
    return downloaded


def install_version(
    version_id: str,
    game_dir: Path,
    force_assets: bool = False,
    fabric_loader: str = "",
    progress_cb: Callable[[str, int, int], None] | None = None,
    log_cb: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Instaluje wersję Vanilla lub Vanilla + Fabric. Zwraca gotowy (ew. zmergowany) vjson."""
    emit_info = log_cb or info
    emit_ok = log_cb or ok

    # Wspólna baza plików (versions/libraries/assets) — nawet gdy profil jest izolowany
    emit_info(f"Przygotowuję instalację Minecraft {version_id}" + (f" + Fabric {fabric_loader}" if fabric_loader else "") + "...")
    manifest = fetch_manifest()
    base_vjson = get_version_json(version_id, game_dir, manifest=manifest)

    if fabric_loader:
        if fabric_loader == "latest":
            emit_info("Szukam najnowszej stabilnej wersji Fabric Loader...")
            fabric_loader = get_latest_stable_fabric_loader(version_id)
        emit_info(f"Pobieram profil Fabric Loader {fabric_loader}...")
        fabric_json = fetch_fabric_profile_json(version_id, fabric_loader, game_dir)
        vjson = merge_version_json(base_vjson, fabric_json)
    else:
        vjson = base_vjson

    base_vdir = game_dir / "versions" / version_id
    natives_dir = game_dir / "versions" / vjson["id"] / "natives"

    # 1. Klient JAR (zawsze bazowy jar Mojang)
    client_dl = base_vjson["downloads"]["client"]
    client_jar = base_vdir / f"{version_id}.jar"
    emit_info("Sprawdzam plik klienta (client.jar)...")
    if progress_cb:
        progress_cb("Klient JAR", 0, 1)
    if download_file(client_dl["url"], client_jar, expected_sha1=client_dl.get("sha1")):
        emit_ok(f"Pobrano {client_jar.name}")
    else:
        emit_ok(f"{client_jar.name} jest aktualny")
    if progress_cb:
        progress_cb("Klient JAR", 1, 1)

    # 2. Biblioteki (Vanilla + ew. Fabric Maven) + natywne
    artifacts, natives = resolve_libraries(vjson, game_dir)
    emit_info(f"Sprawdzam biblioteki ({len(artifacts)} + {len(natives)} natywnych)...")
    dl_libs = download_batch(artifacts, "Biblioteki", progress_cb=progress_cb)
    native_items = [(u, p, s) for u, p, s, _ in natives]
    dl_natives = download_batch(native_items, "Natywne   ", progress_cb=progress_cb)
    if dl_libs or dl_natives:
        emit_ok(f"Pobrano {dl_libs} bibliotek i {dl_natives} paczek natywnych")

    if natives:
        emit_info("Rozpakowuję biblioteki natywne...")
        if natives_dir.exists():
            shutil.rmtree(natives_dir)
        natives_dir.mkdir(parents=True, exist_ok=True)
        for _, jar_path, _, excludes in natives:
            if jar_path.exists():
                extract_natives(jar_path, natives_dir, excludes)
    else:
        natives_dir.mkdir(parents=True, exist_ok=True)

    # 3. Logging config
    logging_cfg = base_vjson.get("logging", {}).get("client", {}).get("file")
    if logging_cfg and logging_cfg.get("url") and logging_cfg.get("id"):
        log_path = game_dir / "assets" / "log_configs" / logging_cfg["id"]
        download_file(logging_cfg["url"], log_path, expected_sha1=logging_cfg.get("sha1"))

    # 4. Asset index i zasoby
    asset_index_info = base_vjson["assetIndex"]
    index_path = game_dir / "assets" / "indexes" / f"{asset_index_info['id']}.json"
    emit_info(f"Sprawdzam indeks zasobów ({asset_index_info['id']})...")
    download_file(
        asset_index_info["url"],
        index_path,
        expected_sha1=asset_index_info.get("sha1"),
        force=force_assets,
    )
    index_data = json.loads(index_path.read_text(encoding="utf-8"))
    objects: dict[str, dict[str, Any]] = index_data.get("objects", {})
    asset_items: list[tuple[str, Path, str | None]] = []
    seen_hashes: set[str] = set()
    for meta in objects.values():
        h = meta["hash"]
        if h in seen_hashes:
            continue
        seen_hashes.add(h)
        prefix = h[:2]
        url = f"{RESOURCES_BASE_URL}/{prefix}/{h}"
        dest = game_dir / "assets" / "objects" / prefix / h
        asset_items.append((url, dest, h))

    emit_info(f"Sprawdzam zasoby gry ({len(asset_items)} unikalnych plików)...")
    dl_assets = download_batch(asset_items, "Zasoby    ", progress_cb=progress_cb)
    emit_ok(f"Zasoby gotowe (pobrano {dl_assets} nowych plików)")

    if index_data.get("virtual") or index_data.get("map_to_resources"):
        target_root = (
            game_dir / "resources"
            if index_data.get("map_to_resources")
            else game_dir / "assets" / "virtual" / "legacy"
        )
        for rel_path, meta in objects.items():
            h = meta["hash"]
            src = game_dir / "assets" / "objects" / h[:2] / h
            dst = target_root / rel_path
            if src.exists() and not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                try:
                    os.symlink(src, dst)
                except OSError:
                    shutil.copy2(src, dst)

    emit_ok(f"{vjson['id']} jest zainstalowany w {game_dir}")
    return vjson


# ---------------------------------------------------------------------------
# Zarządzanie modami + Modrinth API
# ---------------------------------------------------------------------------

def read_mod_metadata(jar_path: Path) -> dict[str, Any]:
    """Odczytuje nazwę, wersję, opis, autora i bajty ikony z fabric.mod.json / quilt.mod.json."""
    meta: dict[str, Any] = {
        "display_name": "",
        "version": "",
        "description": "",
        "authors": "",
        "icon_bytes": b"",
    }
    try:
        with zipfile.ZipFile(jar_path, "r") as zf:
            names = set(zf.namelist())
            data: dict[str, Any] | None = None
            if "fabric.mod.json" in names:
                raw = zf.read("fabric.mod.json")
                if len(raw) <= 512_000:
                    data = json.loads(raw.decode("utf-8", errors="replace"))
            elif "quilt.mod.json" in names:
                raw = zf.read("quilt.mod.json")
                if len(raw) <= 512_000:
                    qd = json.loads(raw.decode("utf-8", errors="replace"))
                    ql = qd.get("quilt_loader", {})
                    qm = ql.get("metadata", {})
                    data = {
                        "name": qm.get("name", ""),
                        "version": ql.get("version", ""),
                        "description": qm.get("description", ""),
                        "icon": qm.get("icon", ""),
                        "authors": list((qm.get("contributors") or {}).keys()),
                    }
            if isinstance(data, dict):
                meta["display_name"] = str(data.get("name") or data.get("id") or "").strip()
                meta["version"] = str(data.get("version") or "").strip()
                meta["description"] = str(data.get("description") or "").replace("\n", " ").strip()
                authors = data.get("authors") or []
                if isinstance(authors, list):
                    names_list = []
                    for a in authors[:3]:
                        if isinstance(a, str):
                            names_list.append(a)
                        elif isinstance(a, dict) and a.get("name"):
                            names_list.append(str(a["name"]))
                    meta["authors"] = ", ".join(names_list)
                icon_field = data.get("icon")
                icon_rel = ""
                if isinstance(icon_field, str):
                    icon_rel = icon_field
                elif isinstance(icon_field, dict) and icon_field:
                    # Preferuj największą ikonę
                    def _size_key(k: str) -> int:
                        try:
                            return int(k)
                        except ValueError:
                            return 0
                    best_k = max(icon_field.keys(), key=_size_key)
                    icon_rel = str(icon_field[best_k])
                if icon_rel:
                    icon_rel = icon_rel.lstrip("/")
                    if icon_rel in names:
                        info_z = zf.getinfo(icon_rel)
                        if 0 < info_z.file_size <= 1_048_576:
                            meta["icon_bytes"] = zf.read(icon_rel)
    except Exception:
        pass
    return meta


def cache_modrinth_icon(url: str) -> Path | None:
    """Pobiera i zapisuje w cache ikonę moda z Modrinth."""
    u = url.strip()
    if not u or not u.startswith(("https://", "http://")):
        return None
    MOD_ICONS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ext = Path(urllib.parse.urlparse(u).path).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
        ext = ".png"
    key = hashlib.sha1(u.encode("utf-8")).hexdigest()
    dest = MOD_ICONS_CACHE_DIR / f"{key}{ext}"
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    try:
        raw = http_get_bytes(u, timeout=8, retries=2)
        if 0 < len(raw) <= 2_097_152:
            dest.write_bytes(raw)
            return dest
    except Exception:
        return None
    return None


def list_local_mods(mods_dir: Path, with_metadata: bool = False) -> list[dict[str, Any]]:
    if not mods_dir.exists():
        return []
    result: list[dict[str, Any]] = []
    for p in sorted(mods_dir.iterdir(), key=lambda x: x.name.lower()):
        if not p.is_file():
            continue
        if p.name.endswith(".jar"):
            base_name = p.name[:-4]
            enabled = True
        elif p.name.endswith(".jar.disabled"):
            base_name = p.name[:-13]
            enabled = False
        else:
            continue
        item: dict[str, Any] = {
            "name": base_name,
            "filename": p.name,
            "path": p,
            "enabled": enabled,
            "size_kb": max(1, p.stat().st_size // 1024),
        }
        if with_metadata:
            meta = read_mod_metadata(p)
            item.update(meta)
            if not item.get("display_name"):
                item["display_name"] = base_name
        result.append(item)
    return result


def toggle_local_mod(path: Path) -> Path:
    if path.name.endswith(".jar.disabled"):
        new_path = path.with_name(path.name[:-9])
    elif path.name.endswith(".jar"):
        new_path = path.with_name(path.name + ".disabled")
    else:
        return path
    path.rename(new_path)
    return new_path


def modrinth_search(
    query: str,
    mc_version: str = "",
    loader: str = "fabric",
    limit: int = 20,
    project_type: str = "mod",
) -> list[dict[str, Any]]:
    facets: list[list[str]] = [[f"project_type:{project_type}"]]
    if project_type == "mod" and loader and loader != "vanilla":
        facets.append([f"categories:{loader}"])
    if mc_version:
        facets.append([f"versions:{mc_version}"])
    params = urllib.parse.urlencode({
        "query": query.strip(),
        "limit": limit,
        "facets": json.dumps(facets),
    })
    data = http_get_json(f"{MODRINTH_API_URL}/search?{params}")
    hits = data.get("hits", [])
    return hits if isinstance(hits, list) else []


def modrinth_install_project(
    project_id: str,
    mc_version: str,
    loader: str,
    dest_dir: Path,
    project_type: str = "mod",
    install_deps: bool = True,
    _seen: set[str] | None = None,
) -> Path:
    seen = _seen if _seen is not None else set()
    seen.add(project_id)

    query_params: dict[str, str] = {}
    if project_type == "mod" and loader and loader != "vanilla":
        query_params["loaders"] = json.dumps([loader])
    if mc_version:
        query_params["game_versions"] = json.dumps([mc_version])
    url_base = f"{MODRINTH_API_URL}/project/{urllib.parse.quote(project_id, safe='')}/version"
    url = f"{url_base}?{urllib.parse.urlencode(query_params)}" if query_params else url_base
    versions = http_get_json(url)
    # Fallback bez filtra wersji gry dla shaderów / resourcepacków
    if not versions and project_type != "mod":
        versions = http_get_json(url_base)
    if not versions:
        raise RuntimeError(f"Brak zgodnej wersji dla Minecraft {mc_version or '?'}.")
    if project_type == "mod" and mc_version:
        def _ver_rank(item: tuple[int, dict[str, Any]]) -> tuple[int, int, int]:
            idx, v = item
            is_release = 1 if v.get("version_type", "release") == "release" else 0
            gvs = v.get("game_versions") or []
            exact_only = 1 if gvs == [mc_version] else 0
            return (is_release, exact_only, -idx)
        chosen = max(enumerate(versions), key=_ver_rank)[1]
    else:
        chosen = versions[0]
    files = chosen.get("files", [])
    if not files:
        raise RuntimeError("Wybrana wersja nie zawiera żadnych plików.")
    finfo = next((f for f in files if f.get("primary")), files[0])
    filename = Path(finfo["filename"]).name
    dl_url = finfo["url"]
    sha1 = finfo.get("hashes", {}).get("sha1")
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / filename
    download_file(dl_url, dest, expected_sha1=sha1)

    # Automatycznie pobierz wymagane zależności (np. Forge Config API Port dla rrls)
    if install_deps and project_type == "mod":
        for dep in chosen.get("dependencies", []):
            if dep.get("dependency_type") != "required":
                continue
            dep_pid = str(dep.get("project_id") or "")
            if not dep_pid or dep_pid in seen:
                continue
            seen.add(dep_pid)
            try:
                modrinth_install_project(
                    dep_pid,
                    mc_version,
                    loader,
                    dest_dir,
                    project_type="mod",
                    install_deps=True,
                    _seen=seen,
                )
            except Exception as e:
                warn(f"Nie udało się pobrać wymaganej zależności ({dep_pid}): {e}")
    return dest


def _parse_min_java_version(spec: Any) -> int:
    """Wyciąga minimalną wymaganą wersję Javy z pola depends.java w fabric.mod.json."""
    if isinstance(spec, list):
        vals = [_parse_min_java_version(x) for x in spec]
        return max(vals) if vals else 0
    s = str(spec or "").strip()
    m = re.search(r">=\s*(\d+)", s)
    if m:
        return int(m.group(1))
    m2 = re.search(r">\s*(\d+)", s)
    if m2:
        return int(m2.group(1)) + 1
    return 0


def check_mods_java_compat(mods_dir: Path, java_major: int) -> list[dict[str, Any]]:
    """Sprawdza aktywne mody (.jar i META-INF/jars/*.jar) pod kątem wymaganej wersji Javy."""
    if not mods_dir.exists() or java_major <= 0:
        return []
    import io

    issues: list[dict[str, Any]] = []
    for jar in sorted(mods_dir.glob("*.jar")):
        try:
            with zipfile.ZipFile(jar, "r") as zf:
                names = zf.namelist()
                worst_req = 0
                worst_id = jar.stem
                if "fabric.mod.json" in names:
                    raw = zf.read("fabric.mod.json").decode("utf-8", errors="replace")
                    d = json.loads(raw, strict=False)
                    req = _parse_min_java_version(d.get("depends", {}).get("java", ""))
                    if req > worst_req:
                        worst_req = req
                        worst_id = str(d.get("name") or d.get("id") or jar.stem)
                for n in names:
                    if n.startswith("META-INF/jars/") and n.endswith(".jar"):
                        try:
                            with zipfile.ZipFile(io.BytesIO(zf.read(n)), "r") as nzf:
                                if "fabric.mod.json" in nzf.namelist():
                                    nraw = nzf.read("fabric.mod.json").decode("utf-8", errors="replace")
                                    nd = json.loads(nraw, strict=False)
                                    nreq = _parse_min_java_version(nd.get("depends", {}).get("java", ""))
                                    if nreq > worst_req:
                                        worst_req = nreq
                                        worst_id = str(nd.get("id") or nd.get("name") or n)
                        except Exception:
                            pass
                if worst_req > java_major:
                    issues.append({
                        "path": jar,
                        "filename": jar.name,
                        "mod_id": worst_id,
                        "required_java": worst_req,
                        "current_java": java_major,
                    })
        except Exception:
            pass
    return issues


def modrinth_install_mod(
    project_id: str,
    mc_version: str,
    loader: str,
    mods_dir: Path,
) -> Path:
    return modrinth_install_project(project_id, mc_version, loader, mods_dir, project_type="mod")


def list_pack_files(pack_dir: Path) -> list[dict[str, Any]]:
    """Zwraca listę resourcepacków / shaderpacków (.zip i katalogów) wraz z pack.png i opisem."""
    if not pack_dir.exists():
        return []
    items: list[dict[str, Any]] = []
    for p in sorted(pack_dir.iterdir(), key=lambda x: x.name.lower()):
        if not (p.is_dir() or (p.is_file() and p.suffix.lower() == ".zip")):
            continue
        desc = ""
        icon_bytes = b""
        try:
            if p.is_file():
                with zipfile.ZipFile(p, "r") as zf:
                    names = set(zf.namelist())
                    if "pack.mcmeta" in names:
                        meta = json.loads(zf.read("pack.mcmeta").decode("utf-8", errors="replace"))
                        desc = _extract_motd(meta.get("pack", {}).get("description", ""))
                    if "pack.png" in names and zf.getinfo("pack.png").file_size <= 1_048_576:
                        icon_bytes = zf.read("pack.png")
            else:
                mcmeta = p / "pack.mcmeta"
                if mcmeta.exists():
                    meta = json.loads(mcmeta.read_text(encoding="utf-8", errors="replace"))
                    desc = _extract_motd(meta.get("pack", {}).get("description", ""))
                png = p / "pack.png"
                if png.exists() and png.stat().st_size <= 1_048_576:
                    icon_bytes = png.read_bytes()
        except Exception:
            pass
        size_kb = max(1, (_dir_size_bytes(p) if p.is_dir() else p.stat().st_size) // 1024)
        items.append({
            "name": p.stem if p.is_file() else p.name,
            "filename": p.name,
            "path": p,
            "size_kb": size_kb,
            "description": desc,
            "icon_bytes": icon_bytes,
            "is_dir": p.is_dir(),
        })
    return items


def set_minecraft_option(game_dir: Path, key: str, value: str) -> Path:
    """Ustawia pojedynczy klucz w options.txt (np. lang -> pl_pl)."""
    game_dir.mkdir(parents=True, exist_ok=True)
    opt_path = game_dir / "options.txt"
    lines: list[str] = []
    if opt_path.exists():
        lines = opt_path.read_text(encoding="utf-8", errors="replace").splitlines()
    prefix = f"{key}:"
    found = False
    new_lines: list[str] = []
    for line in lines:
        if line.startswith(prefix):
            new_lines.append(f"{prefix}{value}")
            found = True
        else:
            new_lines.append(line)
    if not found:
        new_lines.append(f"{prefix}{value}")
    opt_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return opt_path


def read_minecraft_options(game_dir: Path) -> dict[str, str]:
    opt_path = game_dir / "options.txt"
    result: dict[str, str] = {}
    if not opt_path.exists():
        return result
    try:
        for line in opt_path.read_text(encoding="utf-8", errors="replace").splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                result[k.strip()] = v.strip()
    except OSError:
        pass
    return result


def set_minecraft_options_bulk(game_dir: Path, updates: dict[str, str]) -> Path:
    game_dir.mkdir(parents=True, exist_ok=True)
    opt_path = game_dir / "options.txt"
    lines: list[str] = []
    if opt_path.exists():
        lines = opt_path.read_text(encoding="utf-8", errors="replace").splitlines()
    seen: set[str] = set()
    new_lines: list[str] = []
    for line in lines:
        if ":" in line:
            k = line.split(":", 1)[0].strip()
            if k in updates:
                new_lines.append(f"{k}:{updates[k]}")
                seen.add(k)
                continue
        new_lines.append(line)
    for k, v in updates.items():
        if k not in seen:
            new_lines.append(f"{k}:{v}")
    opt_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    return opt_path


def parse_env_vars(raw: str) -> dict[str, str]:
    """Parsuje ciąg typu 'KEY=VAL OTHER=123' do słownika zmiennych środowiskowych."""
    env: dict[str, str] = {}
    if not raw.strip():
        return env
    import shlex
    try:
        tokens = shlex.split(raw)
    except ValueError:
        tokens = raw.split()
    for tok in tokens:
        if "=" in tok:
            k, v = tok.split("=", 1)
            k = k.strip()
            if k:
                env[k] = v
    return env


def get_storage_stats(game_dir: Path) -> dict[str, float]:
    """Zwraca rozmiar katalogów gry w MB."""
    def mb(p: Path) -> float:
        return round(_dir_size_bytes(p) / (1024 * 1024), 1) if p.exists() else 0.0
    return {
        "assets_mb": mb(game_dir / "assets"),
        "versions_mb": mb(game_dir / "versions"),
        "libraries_mb": mb(game_dir / "libraries"),
        "mods_mb": mb(game_dir / "mods"),
        "saves_mb": mb(game_dir / "saves"),
        "backups_mb": mb(game_dir / "backups"),
        "icons_cache_mb": mb(MOD_ICONS_CACHE_DIR),
    }


def clear_mod_icons_cache() -> int:
    if not MOD_ICONS_CACHE_DIR.exists():
        return 0
    removed = 0
    for p in MOD_ICONS_CACHE_DIR.iterdir():
        if p.is_file():
            try:
                p.unlink()
                removed += 1
            except OSError:
                pass
    return removed


def analyze_latest_crash(game_dir: Path) -> dict[str, Any] | None:
    """Wyszukuje najnowszy raport crasha i zwraca zwięzłą diagnozę po polsku."""
    cr_dir = game_dir / "crash-reports"
    if not cr_dir.exists():
        return None
    reports = sorted(cr_dir.glob("crash-*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not reports:
        reports = sorted(cr_dir.glob("*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not reports:
        return None
    latest = reports[0]
    try:
        full_text = latest.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    low = full_text.lower()
    if "no refmap loaded" in low or "invalidinjectionexception" in low or "mixinapplyerror" in low:
        mod_match = re.search(r"from mod ([a-z0-9_.-]+)", full_text, re.IGNORECASE)
        culprit = mod_match.group(1) if mod_match else "jeden z modów Fabric"
        title = f"Błąd Mixin w modzie: {culprit}"
        hint = (
            f"Mod '{culprit}' prawdopodobnie nie pasuje dokładnie do tej wersji Minecrafta. "
            "Zaktualizuj lub zamień go na build dokładnie pod Twoją wersję gry, albo wyłącz go w zakładce Mody."
        )
    elif "requires version" in low and "java" in low:
        title = "Niezgodna wersja Javy dla modu"
        hint = "Jeden z modów wymaga nowszej wersji Javy (np. Java 22+). Wyłącz ten mod w zakładce Mody albo zainstaluj nowszą Javę."
    elif "missing" in low and "requires version" in low:
        title = "Brakuje wymaganej biblioteki / zależności"
        hint = "Sprawdź sekcję 'A potential solution' na początku raportu i doinstaluj brakujący mod z zakładki Mody → Modrinth."
    elif "outofmemoryerror" in low:
        title = "Brak pamięci RAM (OutOfMemoryError)"
        hint = "Zwiększ przydzielony RAM w ustawieniach aktywnego profilu (np. z 4G na 6G–8G)."
    elif "glfw" in low or "opengl" in low or "pixel format" in low:
        title = "Problem ze sterownikiem grafiki / OpenGL"
        hint = "Zaktualizuj sterowniki GPU lub sprawdź ustawienia zmiennych środowiskowych / Wayland-X11."
    else:
        title = "Wykryto awarię gry (Crash Report)"
        hint = "Zobacz szczegóły stosu błędów poniżej. Możesz skopiować raport jednym kliknięciem i wysłać na Discord twórcy."
    st = latest.stat()
    return {
        "path": latest,
        "filename": latest.name,
        "mtime": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
        "mtime_ts": st.st_mtime,
        "summary_title": title,
        "hint": hint,
        "full_text": full_text,
        "excerpt": "\n".join(full_text.splitlines()[:55]),
    }


def build_system_diagnostics(
    cfg: dict[str, Any],
    profile: dict[str, Any],
    game_dir: Path,
    system_ram_mb: int,
) -> str:
    """Tworzy krótki raport diagnostyczny gotowy do wklejenia na Discord."""
    javas = find_java_installations()
    java_txt = ", ".join(f"Java {v} ({p})" for v, p in javas[:4]) if javas else "brak"
    mods = list_local_mods(game_dir / "mods")
    enabled_mods = sum(1 for m in mods if m["enabled"])
    crash = analyze_latest_crash(game_dir)
    lines = [
        f"=== ProximV Launcher v{LAUNCHER_VERSION} — Diagnostyka ===",
        f"System: {platform_display_name()} ({detect_host_arch()}) | Python: {platform.python_version()}",
        f"RAM systemu: {system_ram_mb / 1024:.1f} GB",
        f"Java: {java_txt}",
        f"Profil: {profile.get('name', '?')} | MC: {profile.get('mc_version') or 'latest'} | Silnik: {profile.get('loader', 'vanilla')}",
        f"RAM profilu: {profile.get('ram', cfg.get('ram', '4G'))} | Preset JVM: {cfg.get('jvm_preset', 'standard')}",
        f"Katalog gry: {game_dir}",
        f"Mody: {enabled_mods} aktywnych / {len(mods)} wszystkich",
        f"Ostatni crash: {crash['filename'] + ' (' + crash['summary_title'] + ')' if crash else 'brak'}",
    ]
    return "\n".join(lines)


def _parse_version_tuple(ver: str) -> tuple[int, ...]:
    clean = str(ver or "").strip().lstrip("vV")
    parts: list[int] = []
    for token in re.split(r"[.\-+_]", clean):
        if token.isdigit():
            parts.append(int(token))
        else:
            break
    return tuple(parts) if parts else (0,)


def is_newer_version(remote_ver: str, current_ver: str = LAUNCHER_VERSION) -> bool:
    rt = _parse_version_tuple(remote_ver)
    ct = _parse_version_tuple(current_ver)
    max_len = max(len(rt), len(ct))
    rt_pad = rt + (0,) * (max_len - len(rt))
    ct_pad = ct + (0,) * (max_len - len(ct))
    return rt_pad > ct_pad


def _pick_update_asset(assets: list[dict[str, Any]]) -> tuple[dict[str, Any] | None, str]:
    os_key = detect_mojang_os()
    if os_key == "windows":
        preferred = ("windows.zip", "all-source.zip")
    elif os_key == "osx":
        preferred = ("macos.zip", "all-source.zip")
    else:
        preferred = ("linux.tar.gz", "linux.zip", "all-source.zip")
    sha_url = ""
    for a in assets:
        name = str(a.get("name") or "").lower()
        if name == "sha256sums.txt":
            sha_url = str(a.get("browser_download_url") or "")
    for suffix in preferred:
        for a in assets:
            name = str(a.get("name") or "").lower()
            if name.endswith(suffix) and a.get("browser_download_url"):
                return a, sha_url
    return None, sha_url


def check_for_launcher_update(timeout: int = 8) -> dict[str, Any]:
    """Sprawdza najnowsze wydanie ProximV Launchera przez GitHub Releases API."""
    data = http_get_json(GITHUB_RELEASES_API, timeout=timeout, retries=2)
    tag = str(data.get("tag_name") or "").strip()
    latest_ver = tag.lstrip("vV")
    if not latest_ver:
        raise RuntimeError("Nie udało się odczytać numeru wersji z GitHub Releases.")
    assets = data.get("assets") if isinstance(data.get("assets"), list) else []
    chosen, sha_url = _pick_update_asset(assets)
    return {
        "available": is_newer_version(latest_ver, LAUNCHER_VERSION),
        "current_version": LAUNCHER_VERSION,
        "latest_version": latest_ver,
        "tag_name": tag or f"v{latest_ver}",
        "release_url": str(data.get("html_url") or GITHUB_RELEASES_URL),
        "notes": str(data.get("body") or "").strip(),
        "published_at": str(data.get("published_at") or "")[:10],
        "asset_name": str((chosen or {}).get("name") or ""),
        "asset_url": str((chosen or {}).get("browser_download_url") or ""),
        "asset_size": int((chosen or {}).get("size") or 0),
        "sha256_url": sha_url,
    }


def _parse_sha256sums(text: str, filename: str) -> str:
    target = filename.strip().lower()
    for line in text.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2:
            digest, fname = parts[0].strip().lower(), parts[1].strip().lstrip("*").lower()
            if fname == target and re.fullmatch(r"[0-9a-f]{64}", digest):
                return digest
    return ""


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def download_and_apply_update(
    update_info: dict[str, Any],
    target_dir: Path,
    progress_cb: Callable[[str, int, int], None] | None = None,
    run_installer: bool = True,
) -> dict[str, Any]:
    """Pobiera archiwum aktualizacji, weryfikuje SHA-256 i bezpiecznie podmienia pliki aplikacji."""
    import tarfile
    import tempfile

    asset_url = str(update_info.get("asset_url") or "").strip()
    asset_name = Path(str(update_info.get("asset_name") or "")).name
    sha_url = str(update_info.get("sha256_url") or "").strip()
    if not asset_url or not asset_name:
        raise RuntimeError("To wydanie nie zawiera paczki dla Twojego systemu.")

    if progress_cb:
        progress_cb("Pobieram aktualizację...", 10, 100)

    with tempfile.TemporaryDirectory(prefix="proximv-upd-") as td:
        tmp = Path(td)
        archive_path = tmp / asset_name
        download_file(asset_url, archive_path, timeout=45, retries=3)

        if progress_cb:
            progress_cb("Weryfikuję sumę SHA-256...", 45, 100)

        if sha_url:
            sums_bytes = http_get_bytes(sha_url, timeout=15, retries=2)
            expected_sha = _parse_sha256sums(sums_bytes.decode("utf-8", errors="replace"), asset_name)
            if expected_sha:
                actual_sha = _file_sha256(archive_path)
                if actual_sha != expected_sha:
                    raise RuntimeError(
                        f"Błąd integralności pliku (SHA-256 niezgodne)!\n"
                        f"Oczekiwano: {expected_sha[:16]}...\nOtrzymano: {actual_sha[:16]}..."
                    )

        if progress_cb:
            progress_cb("Rozpakowuję pliki...", 65, 100)

        stage_dir = tmp / "stage"
        stage_dir.mkdir(parents=True, exist_ok=True)
        stage_root = stage_dir.resolve()

        if asset_name.lower().endswith(".tar.gz") or asset_name.lower().endswith(".tgz"):
            with tarfile.open(archive_path, "r:gz") as tf:
                for member in tf.getmembers():
                    if member.issym() or member.islnk():
                        continue
                    dest = (stage_dir / member.name).resolve()
                    if not dest.is_relative_to(stage_root):
                        raise RuntimeError("Wykryto niebezpieczną ścieżkę w archiwum aktualizacji.")
                    if member.isdir():
                        dest.mkdir(parents=True, exist_ok=True)
                    elif member.isfile():
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        src_f = tf.extractfile(member)
                        if src_f is not None:
                            with src_f, dest.open("wb") as dst_f:
                                shutil.copyfileobj(src_f, dst_f)
        elif asset_name.lower().endswith(".zip"):
            with zipfile.ZipFile(archive_path, "r") as zf:
                for info_z in zf.infolist():
                    if info_z.is_dir():
                        continue
                    dest = (stage_dir / info_z.filename).resolve()
                    if not dest.is_relative_to(stage_root):
                        raise RuntimeError("Wykryto niebezpieczną ścieżkę w archiwum aktualizacji.")
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info_z) as src_f, dest.open("wb") as dst_f:
                        shutil.copyfileobj(src_f, dst_f)
        else:
            raise RuntimeError(f"Nieobsługiwany format paczki: {asset_name}")

        # Jeśli archiwum ma pojedynczy katalog główny (np. ProximV-Launcher/), wejdź do środka
        entries = list(stage_dir.iterdir())
        payload_root = entries[0] if len(entries) == 1 and entries[0].is_dir() else stage_dir

        if not (payload_root / "mc_launcher.py").is_file() or not (payload_root / "mc_gui.py").is_file():
            raise RuntimeError("Paczka aktualizacji jest niekompletna (brak mc_launcher.py lub mc_gui.py).")

        if progress_cb:
            progress_cb("Instaluję nową wersję...", 85, 100)

        target_dir.mkdir(parents=True, exist_ok=True)
        updated_files: list[str] = []
        for src in payload_root.rglob("*"):
            if not src.is_file():
                continue
            rel = src.relative_to(payload_root)
            if rel.name.startswith(".DS_Store") or "__pycache__" in rel.parts:
                continue
            dst = target_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            if dst.suffix in (".sh", ".command", ".py"):
                try:
                    dst.chmod(dst.stat().st_mode | 0o111)
                except OSError:
                    pass
            updated_files.append(rel.as_posix())

    if run_installer and detect_mojang_os() == "linux":
        inst_sh = target_dir / "install-app.sh"
        if inst_sh.is_file():
            try:
                subprocess.run(["bash", str(inst_sh)], cwd=str(target_dir), timeout=20, check=False, capture_output=True)
            except Exception:
                pass

    if progress_cb:
        progress_cb("Aktualizacja zakończona!", 100, 100)

    return {
        "ok": True,
        "version": str(update_info.get("latest_version") or ""),
        "updated_files": updated_files,
    }


FPS_BOOST_MODS_CATALOG: list[dict[str, Any]] = [
    # --- Core & Render (12) ---
    {"slug": "fabric-api", "name": "Fabric API", "cat": "Core & Render", "tier": 1, "desc": "Wymagana baza dla większości modów Fabric."},
    {"slug": "sodium", "name": "Sodium", "cat": "Core & Render", "tier": 1, "desc": "Nowy silnik renderowania — największy skok FPS."},
    {"slug": "lithium", "name": "Lithium", "cat": "Core & Render", "tier": 1, "desc": "Optymalizacja fizyki, AI mobów i logiki gry."},
    {"slug": "ferrite-core", "name": "FerriteCore", "cat": "Core & Render", "tier": 1, "desc": "Drastycznie zmniejsza zużycie pamięci RAM."},
    {"slug": "immediatelyfast", "name": "ImmediatelyFast", "cat": "Core & Render", "tier": 1, "desc": "Przyspiesza HUD, tekst, cząsteczki i entity."},
    {"slug": "entityculling", "name": "Entity Culling", "cat": "Core & Render", "tier": 1, "desc": "Nie renderuje mobów i skrzyń ukrytych za ścianami."},
    {"slug": "modernfix", "name": "ModernFix", "cat": "Core & Render", "tier": 1, "desc": "Szybszy start gry i niższe zużycie pamięci."},
    {"slug": "enhanced-block-entities", "name": "Enhanced Block Entities", "cat": "Core & Render", "tier": 1, "desc": "Przyspiesza renderowanie skrzyń, łóżek i tabliczek."},
    {"slug": "indium", "name": "Indium", "cat": "Core & Render", "tier": 1, "desc": "Warstwa zgodności dla resourcepacków z Sodium."},
    {"slug": "sodium-extra", "name": "Sodium Extra", "cat": "Core & Render", "tier": 1, "desc": "Dodatkowe ustawienia graficzne i wyłączniki efektów."},
    {"slug": "reeses-sodium-options", "name": "Reese's Sodium Options", "cat": "Core & Render", "tier": 1, "desc": "Czytelne menu ustawień wideo dla Sodium."},
    {"slug": "moreculling", "name": "MoreCulling", "cat": "Core & Render", "tier": 1, "desc": "Wyłącza niewidoczne ścianki bloków, liści i ramek."},
    # --- Chunki, Świat & Sieć (10) ---
    {"slug": "dynamic-fps", "name": "Dynamic FPS", "cat": "Chunki & Sieć", "tier": 2, "desc": "Ogranicza CPU/GPU gdy okno gry jest w tle."},
    {"slug": "c2me-fabric", "name": "C2ME", "cat": "Chunki & Sieć", "tier": 3, "desc": "Wielowątkowe ładowanie chunków (nowe wydania wymagają Java 22+)."},
    {"slug": "noisium", "name": "Noisium", "cat": "Chunki & Sieć", "tier": 2, "desc": "Szybsza generacja terenu bez zmiany wyglądu świata."},
    {"slug": "scalablelux", "name": "ScalableLux", "cat": "Chunki & Sieć", "tier": 2, "desc": "Błyskawiczny wielowątkowy silnik oświetlenia."},
    {"slug": "alternate-current", "name": "Alternate Current", "cat": "Chunki & Sieć", "tier": 2, "desc": "Kilka razy szybszy silnik redstone (brak lagów)."},
    {"slug": "krypton", "name": "Krypton", "cat": "Chunki & Sieć", "tier": 2, "desc": "Optymalizuje stos sieciowy Minecrafta (TCP/Netty)."},
    {"slug": "servercore", "name": "ServerCore", "cat": "Chunki & Sieć", "tier": 2, "desc": "Mniejsze lagi i stabilny TPS w singleplayer i LAN."},
    {"slug": "vmp-fabric", "name": "Very Many Players", "cat": "Chunki & Sieć", "tier": 2, "desc": "Szybsze przetwarzanie wielu graczy i mobów naraz."},
    {"slug": "chunky", "name": "Chunky", "cat": "Chunki & Sieć", "tier": 3, "desc": "Pozwala pre-generować świat, eliminując zacięcia."},
    {"slug": "ksyxis", "name": "Ksyxis", "cat": "Chunki & Sieć", "tier": 2, "desc": "Przyspiesza wejście do świata (bez zbędnego spawnu)."},
    # --- Pamięć, UI & Ładowanie (10) ---
    {"slug": "badoptimizations", "name": "BadOptimizations", "cat": "Pamięć & UI", "tier": 2, "desc": "Zestaw mikro-optymalizacji światła, mgły i nieba."},
    {"slug": "memoryleakfix", "name": "Memory Leak Fix", "cat": "Pamięć & UI", "tier": 2, "desc": "Naprawia znane wycieki pamięci RAM w grze."},
    {"slug": "cull-leaves", "name": "Cull Leaves", "cat": "Pamięć & UI", "tier": 2, "desc": "Wyłącza niewidoczne wnętrza drzew (boost w lasach)."},
    {"slug": "exordium", "name": "Exordium", "cat": "Pamięć & UI", "tier": 3, "desc": "Renderuje HUD/ekwipunek z niższym FPS, odciążając GPU."},
    {"slug": "fastquit", "name": "FastQuit", "cat": "Pamięć & UI", "tier": 2, "desc": "Natychmiastowy powrót do menu (zapis w tle)."},
    {"slug": "fastload", "name": "FastLoad", "cat": "Pamięć & UI", "tier": 3, "desc": "Szybsze ładowanie i zapisywanie światów."},
    {"slug": "lazydfu", "name": "LazyDFU", "cat": "Pamięć & UI", "tier": 3, "desc": "Opóźnia ładowanie DataFixerUpper (starsze wersje)."},
    {"slug": "threadtweak", "name": "ThreadTweak", "cat": "Pamięć & UI", "tier": 3, "desc": "Lepsze priorytety wątków CPU dla płynniejszej gry."},
    {"slug": "rrls", "name": "Remove Reloading Screen", "cat": "Pamięć & UI", "tier": 3, "desc": "Ładowanie paczek zasobów w tle (auto-pobiera Forge Config API Port)."},
    {"slug": "language-reload", "name": "Language Reload", "cat": "Pamięć & UI", "tier": 3, "desc": "Błyskawiczna zmiana języka w ustawieniach."},
    # --- Stabilność & Narzędzia (8) ---
    {"slug": "debugify", "name": "Debugify", "cat": "Stabilność & Narzędzia", "tier": 2, "desc": "Naprawia dziesiątki bugów Mojang wpływających na FPS."},
    {"slug": "packet-fixer", "name": "Packet Fixer", "cat": "Stabilność & Narzędzia", "tier": 3, "desc": "Eliminuje błędy i przycinki dużych pakietów sieciowych."},
    {"slug": "clumps", "name": "Clumps", "cat": "Stabilność & Narzędzia", "tier": 3, "desc": "Łączy kule XP — ratuje FPS przy farmach mobów."},
    {"slug": "get-it-together-drops", "name": "Get It Together, Drops!", "cat": "Stabilność & Narzędzia", "tier": 3, "desc": "Grupuje leżące itemy na ziemi (mniej obiektów)."},
    {"slug": "modmenu", "name": "Mod Menu", "cat": "Stabilność & Narzędzia", "tier": 3, "desc": "Menu listy i konfiguracji wszystkich modów."},
    {"slug": "cloth-config", "name": "Cloth Config", "cat": "Stabilność & Narzędzia", "tier": 3, "desc": "Biblioteka interfejsu konfiguracji dla modów."},
    {"slug": "yacl", "name": "YetAnotherConfigLib", "cat": "Stabilność & Narzędzia", "tier": 3, "desc": "Nowoczesna biblioteka ustawień wymagana przez mody."},
    {"slug": "spark", "name": "spark", "cat": "Stabilność & Narzędzia", "tier": 3, "desc": "Profiler pokazujący co dokładnie obniża FPS/TPS."},
]

FPS_BOOST_MODS: list[tuple[str, str]] = [(m["slug"], m["name"]) for m in FPS_BOOST_MODS_CATALOG]


def clear_old_logs(game_dir: Path) -> int:
    logs_dir = game_dir / "logs"
    if not logs_dir.exists():
        return 0
    removed = 0
    for p in logs_dir.iterdir():
        if p.is_file() and (p.name.endswith(".log.gz") or p.name.endswith(".log")):
            try:
                p.unlink()
                removed += 1
            except OSError:
                pass
    return removed


def export_profile_json(profile: dict[str, Any], dest: Path) -> Path:
    export_data = {
        "proximv_profile_format": 1,
        "name": profile.get("name", "Profil"),
        "mc_version": profile.get("mc_version", ""),
        "loader": profile.get("loader", "vanilla"),
        "loader_version": profile.get("loader_version", ""),
        "ram": profile.get("ram", "4G"),
        "server": profile.get("server", ""),
        "accent": profile.get("accent", "#8b5cf6"),
        "isolated": bool(profile.get("isolated", True)),
        "extra_jvm_args": profile.get("extra_jvm_args", ""),
        "width": int(profile.get("width", 0) or 0),
        "height": int(profile.get("height", 0) or 0),
    }
    dest.write_text(json.dumps(export_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return dest


def import_profile_json(src: Path, existing_ids: set[str]) -> dict[str, Any]:
    raw = json.loads(src.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not raw.get("name"):
        raise ValueError("Nieprawidłowy plik profilu JSON.")
    name = str(raw["name"]).strip()
    base = slugify(name)
    pid, n = base, 2
    while pid in existing_ids:
        pid = f"{base}-{n}"
        n += 1
    return make_profile(
        profile_id=pid,
        name=name,
        mc_version=str(raw.get("mc_version", "")),
        loader="fabric" if raw.get("loader") == "fabric" else "vanilla",
        loader_version=str(raw.get("loader_version", "")),
        ram=str(raw.get("ram", "4G")),
        server=str(raw.get("server", "")),
        accent=str(raw.get("accent", "#8b5cf6")),
        isolated=bool(raw.get("isolated", True)),
        extra_jvm_args=str(raw.get("extra_jvm_args", "")),
        width=int(raw.get("width", 0) or 0),
        height=int(raw.get("height", 0) or 0),
    )


# ---------------------------------------------------------------------------
# Wykrywanie Javy
# ---------------------------------------------------------------------------

def probe_java_major(java_bin: str) -> int | None:
    try:
        res = subprocess.run(
            [java_bin, "-version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        out = (res.stderr or "") + "\n" + (res.stdout or "")
        m = re.search(r'version\s+"(\d+)(?:\.(\d+))?', out)
        if not m:
            return None
        major = int(m.group(1))
        if major == 1 and m.group(2):
            return int(m.group(2))
        return major
    except (OSError, subprocess.SubprocessError):
        return None


def find_java_installations() -> list[tuple[int, str]]:
    candidates: list[Path] = []
    seen: set[Path] = set()
    os_key = detect_mojang_os()
    exe_name = "java.exe" if os_key == "windows" else "java"

    def add_candidate(p: Path) -> None:
        try:
            real = p.resolve()
        except OSError:
            real = p
        if p.is_file() and (os_key == "windows" or os.access(p, os.X_OK)) and real not in seen:
            seen.add(real)
            candidates.append(p)

    env_home = os.environ.get("JAVA_HOME")
    if env_home:
        add_candidate(Path(env_home) / "bin" / exe_name)

    which_java = shutil.which("java")
    if which_java:
        add_candidate(Path(which_java))

    if os_key == "windows":
        roots = [
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Java",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Eclipse Adoptium",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Microsoft",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Zulu",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "BellSoft",
            Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Java",
        ]
        for base in roots:
            if base.is_dir():
                for child in base.iterdir():
                    add_candidate(child / "bin" / exe_name)
    elif os_key == "osx":
        jvm_root = Path("/Library/Java/JavaVirtualMachines")
        if jvm_root.is_dir():
            for child in jvm_root.iterdir():
                add_candidate(child / "Contents" / "Home" / "bin" / "java")
        for brew_root in (Path("/opt/homebrew/opt"), Path("/usr/local/opt")):
            if brew_root.is_dir():
                for child in brew_root.iterdir():
                    if "openjdk" in child.name.lower() or "java" in child.name.lower():
                        add_candidate(child / "bin" / "java")
        sdk_root = Path.home() / ".sdkman/candidates/java"
        if sdk_root.is_dir():
            for child in sdk_root.iterdir():
                add_candidate(child / "bin" / "java")
    else:
        for base in (Path("/usr/lib/jvm"), Path.home() / ".local/share/jvm", Path.home() / ".sdkman/candidates/java"):
            if base.is_dir():
                for child in base.iterdir():
                    add_candidate(child / "bin" / "java")

    found: list[tuple[int, str]] = []
    for cand in candidates:
        ver = probe_java_major(str(cand))
        if ver is not None:
            found.append((ver, str(cand)))
    found.sort(key=lambda x: x[0], reverse=True)
    return found


def default_java_browse_dir() -> str:
    os_key = detect_mojang_os()
    if os_key == "windows":
        return os.environ.get("ProgramFiles", r"C:\Program Files")
    if os_key == "osx":
        return "/Library/Java/JavaVirtualMachines"
    return "/usr/lib/jvm"


def java_install_hint(required_major: int) -> str:
    os_key = detect_mojang_os()
    maj = 8 if required_major <= 8 else (17 if required_major <= 17 else 21)
    if os_key == "windows":
        return f"winget install EclipseAdoptium.Temurin.{maj}.JRE"
    if os_key == "osx":
        return f"brew install --cask temurin@{maj}"
    if maj <= 8:
        return "sudo pacman -S jre8-openjdk"
    if maj <= 17:
        return "sudo pacman -S jre17-openjdk"
    return "sudo pacman -S jre21-openjdk"


def arch_java_package_hint(required_major: int) -> str:
    return java_install_hint(required_major)


def select_java(required_major: int, explicit_java: str = "") -> str:
    if explicit_java:
        p = Path(explicit_java).expanduser()
        if not (p.is_file() and os.access(p, os.X_OK)):
            raise RuntimeError(f"Podana ścieżka do Javy nie istnieje lub nie jest wykonywalna: {explicit_java}")
        detected = probe_java_major(str(p))
        if detected is not None and detected < required_major:
            warn(f"Wybrana Java {detected} jest starsza niż wymagana Java {required_major}.")
        return str(p)

    installs = find_java_installations()
    if not installs:
        raise RuntimeError(
            "Nie znaleziono zainstalowanej Javy.\n"
            f"  Dla tej wersji Minecrafta wymagana jest Java {required_major}+.\n"
            f"  Na Arch/CachyOS zainstaluj poleceniem:\n    {arch_java_package_hint(required_major)}"
        )

    exact = [path for ver, path in installs if ver == required_major]
    if exact:
        return exact[0]

    newer = sorted([(ver, path) for ver, path in installs if ver > required_major], key=lambda x: x[0])
    if newer:
        chosen_ver, chosen_path = newer[0]
        if required_major <= 16 and chosen_ver >= 17:
            warn(
                f"Ta wersja Minecrafta zaleca Javę {required_major}, a wybrano nowszą Javę {chosen_ver}. "
                f"W razie błędów uruchom: {arch_java_package_hint(required_major)}"
            )
        return chosen_path

    found_str = ", ".join(f"{v} ({p})" for v, p in installs)
    raise RuntimeError(
        f"Wymagana jest Java {required_major}+, znaleziono tylko: {found_str}\n"
        f"  Na Arch/CachyOS zainstaluj poleceniem:\n    {arch_java_package_hint(required_major)}"
    )


# ---------------------------------------------------------------------------
# Budowanie polecenia uruchomienia
# ---------------------------------------------------------------------------

def substitute_vars(value: str, mapping: dict[str, str]) -> str:
    for key, val in mapping.items():
        value = value.replace("${" + key + "}", val)
    return value


def expand_arg_list(
    raw_args: list[Any],
    mapping: dict[str, str],
    enabled_features: set[str],
) -> list[str]:
    result: list[str] = []
    for item in raw_args:
        if isinstance(item, str):
            result.append(substitute_vars(item, mapping))
        elif isinstance(item, dict):
            if not rules_allow(item.get("rules"), enabled_features):
                continue
            val = item.get("value", [])
            if isinstance(val, str):
                result.append(substitute_vars(val, mapping))
            elif isinstance(val, list):
                result.extend(substitute_vars(str(v), mapping) for v in val)
    return result


def build_launch_command(
    vjson: dict[str, Any],
    game_dir: Path,
    username: str,
    ram_mb: int,
    java_bin: str,
    assets_root_dir: Path | None = None,
    extra_jvm_args: list[str] | None = None,
    width: int = 0,
    height: int = 0,
    server: str = "",
    fullscreen: bool = False,
    wrapper_prefix: list[str] | None = None,
) -> list[str]:
    shared_dir = assets_root_dir or game_dir
    version_id = vjson["id"]
    base_version_id = vjson.get("inheritsFrom", version_id)
    natives_dir = shared_dir / "versions" / version_id / "natives"
    client_jar = shared_dir / "versions" / base_version_id / f"{base_version_id}.jar"
    assets_dir = shared_dir / "assets"
    asset_index_id = vjson["assetIndex"]["id"]

    cp_sep = os.pathsep
    artifacts, _ = resolve_libraries(vjson, shared_dir)
    cp_entries = [str(dest) for _, dest, _ in artifacts if dest.exists()]
    cp_entries.append(str(client_jar))
    classpath = cp_sep.join(cp_entries)

    uid = offline_uuid(username)
    mapping = {
        "auth_player_name": username,
        "version_name": version_id,
        "game_directory": str(game_dir),
        "assets_root": str(assets_dir),
        "game_assets": str(assets_dir / "virtual" / "legacy"),
        "assets_index_name": asset_index_id,
        "auth_uuid": uid,
        "auth_access_token": "0",
        "auth_session": "0",
        "clientid": "0",
        "auth_xuid": "0",
        "user_type": "legacy",
        "version_type": vjson.get("type", "release"),
        "user_properties": "{}",
        "natives_directory": str(natives_dir),
        "launcher_name": LAUNCHER_NAME,
        "launcher_version": LAUNCHER_VERSION,
        "classpath": classpath,
        "classpath_separator": cp_sep,
        "library_directory": str(shared_dir / "libraries"),
        "resolution_width": str(width),
        "resolution_height": str(height),
    }

    enabled_features: set[str] = set()
    if width > 0 and height > 0:
        enabled_features.add("has_custom_resolution")

    cmd: list[str] = [
        java_bin,
        f"-Xmx{ram_mb}M",
        f"-Xms{min(ram_mb, 1024)}M",
    ]
    if detect_mojang_os() == "osx" and "-XstartOnFirstThread" not in (extra_jvm_args or []):
        if "-XstartOnFirstThread" not in json.dumps(vjson.get("arguments", {})):
            cmd.append("-XstartOnFirstThread")
    if extra_jvm_args:
        cmd.extend(extra_jvm_args)

    logging_cfg = vjson.get("logging", {}).get("client", {})
    log_file_info = logging_cfg.get("file", {})
    log_arg = logging_cfg.get("argument")
    if log_file_info.get("id") and log_arg:
        log_path = assets_dir / "log_configs" / log_file_info["id"]
        if log_path.exists():
            cmd.append(log_arg.replace("${path}", str(log_path)))

    arguments = vjson.get("arguments")
    if isinstance(arguments, dict):
        jvm_args = expand_arg_list(arguments.get("jvm", []), mapping, enabled_features)
        game_args = expand_arg_list(arguments.get("game", []), mapping, enabled_features)
    else:
        jvm_args = [f"-Djava.library.path={natives_dir}", "-cp", classpath]
        legacy_raw = vjson.get("minecraftArguments", "").split()
        game_args = [substitute_vars(a, mapping) for a in legacy_raw]
        if width > 0 and height > 0:
            game_args.extend(["--width", str(width), "--height", str(height)])

    cmd.extend(jvm_args)
    cmd.append(vjson["mainClass"])
    cmd.extend(game_args)

    if fullscreen:
        cmd.append("--fullscreen")

    if server:
        if ":" in server:
            host, port = server.rsplit(":", 1)
        else:
            host, port = server, "25565"
        java_major = int(vjson.get("javaVersion", {}).get("majorVersion", 8))
        if java_major >= 17 and isinstance(arguments, dict) and "--quickPlayMultiplayer" in json.dumps(arguments.get("game", [])):
            cmd.extend(["--quickPlayMultiplayer", f"{host}:{port}"])
        else:
            cmd.extend(["--server", host, "--port", port])

    if wrapper_prefix:
        cmd = list(wrapper_prefix) + cmd

    return cmd


# ---------------------------------------------------------------------------
# Narzędzia dodatkowe: ping serwera, światy, backup ZIP, screenshoty
# ---------------------------------------------------------------------------

def _encode_varint(val: int) -> bytes:
    out = bytearray()
    while True:
        byte = val & 0x7F
        val >>= 7
        if val:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            break
    return bytes(out)


def _read_varint(sock: socket.socket) -> int:
    num = 0
    for i in range(5):
        raw = sock.recv(1)
        if not raw:
            raise ConnectionError("Zamknięte połączenie")
        b = raw[0]
        num |= (b & 0x7F) << (7 * i)
        if not (b & 0x80):
            return num
    raise ValueError("Nieprawidłowy VarInt")


def _extract_motd(desc: Any) -> str:
    if isinstance(desc, str):
        text = desc
    elif isinstance(desc, dict):
        parts = [str(desc.get("text", ""))]
        for extra in desc.get("extra", []):
            parts.append(_extract_motd(extra))
        text = "".join(parts)
    else:
        text = str(desc)
    return re.sub(r"§[0-9a-fk-or]", "", text).replace("\n", " ").strip()


def ping_minecraft_server(server_addr: str, timeout: float = 3.0) -> dict[str, Any]:
    """Sprawdza status serwera Minecraft protokołem Server List Ping (SLP)."""
    addr = server_addr.strip()
    if not addr:
        return {"online": False, "error": "Brak adresu serwera"}
    if ":" in addr:
        host, port_s = addr.rsplit(":", 1)
        try:
            port = int(port_s)
        except ValueError:
            return {"online": False, "error": f"Nieprawidłowy port: {port_s}"}
    else:
        host, port = addr, 25565

    t0 = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            host_b = host.encode("utf-8")
            handshake = (
                _encode_varint(0x00)
                + _encode_varint(765)
                + _encode_varint(len(host_b))
                + host_b
                + struct.pack(">H", port)
                + _encode_varint(1)
            )
            sock.sendall(_encode_varint(len(handshake)) + handshake)
            sock.sendall(_encode_varint(1) + _encode_varint(0x00))

            _read_varint(sock)  # długość pakietu
            pid = _read_varint(sock)
            if pid != 0x00:
                return {"online": False, "error": "Nieoczekiwana odpowiedź serwera"}
            json_len = _read_varint(sock)
            buf = bytearray()
            while len(buf) < json_len:
                chunk = sock.recv(min(4096, json_len - len(buf)))
                if not chunk:
                    break
                buf.extend(chunk)
            latency_ms = int((time.monotonic() - t0) * 1000)
            data = json.loads(buf.decode("utf-8", errors="replace"))
            players = data.get("players", {})
            version = data.get("version", {})
            return {
                "online": True,
                "host": host,
                "port": port,
                "players_online": int(players.get("online", 0)),
                "players_max": int(players.get("max", 0)),
                "version": str(version.get("name", "?")),
                "motd": _extract_motd(data.get("description", "")),
                "latency_ms": latency_ms,
            }
    except Exception as e:
        return {"online": False, "error": str(e)}


def _dir_size_bytes(path: Path) -> int:
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += (Path(root) / f).stat().st_size
            except OSError:
                pass
    return total


def list_worlds(game_dir: Path) -> list[dict[str, Any]]:
    saves_dir = game_dir / "saves"
    if not saves_dir.exists():
        return []
    worlds: list[dict[str, Any]] = []
    for entry in sorted(saves_dir.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
        if entry.is_dir() and (entry / "level.dat").exists():
            size_mb = _dir_size_bytes(entry) / (1024 * 1024)
            mtime = datetime.fromtimestamp(entry.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
            worlds.append({
                "name": entry.name,
                "path": entry,
                "size_mb": round(size_mb, 1),
                "modified": mtime,
            })
    return worlds


def backup_world(world_path: Path, backups_dir: Path) -> Path:
    backups_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = slugify(world_path.name)
    zip_base = backups_dir / f"{safe_name}_{stamp}"
    archive = shutil.make_archive(str(zip_base), "zip", root_dir=str(world_path.parent), base_dir=world_path.name)
    return Path(archive)


def list_screenshots(game_dir: Path) -> list[Path]:
    sdir = game_dir / "screenshots"
    if not sdir.exists():
        return []
    return sorted(
        [p for p in sdir.iterdir() if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg")],
        key=lambda x: x.stat().st_mtime,
        reverse=True,
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def launch_game(
    version_id: str,
    username: str,
    ram_str: str,
    game_dir: Path,
    java_path: str = "",
    extra_jvm_args: str = "",
    width: int = 0,
    height: int = 0,
    server: str = "",
    fabric_loader: str = "",
    skip_download: bool = False,
    dry_run: bool = False,
) -> int:
    if not validate_username(username):
        warn(f"Nick '{username}' nie spełnia standardu Minecrafta (3–16 znaków: A-Z, a-z, 0-9, _).")

    ram_mb = parse_ram_to_mb(ram_str)
    game_dir.mkdir(parents=True, exist_ok=True)

    if skip_download:
        vjson = get_version_json(version_id, game_dir)
        client_jar = game_dir / "versions" / version_id / f"{version_id}.jar"
        if not client_jar.exists():
            raise RuntimeError(f"Brak pliku {client_jar}. Uruchom najpierw bez --no-download.")
    else:
        vjson = install_version(version_id, game_dir, fabric_loader=fabric_loader)

    required_java = int(vjson.get("javaVersion", {}).get("majorVersion", 8))
    if dry_run:
        try:
            java_bin = select_java(required_java, java_path)
        except RuntimeError as e:
            warn(f"Tryb dry-run: {e}")
            java_bin = java_path or "java"
    else:
        java_bin = select_java(required_java, java_path)

    extra_list = extra_jvm_args.split() if extra_jvm_args.strip() else []
    cmd = build_launch_command(
        vjson=vjson,
        game_dir=game_dir,
        username=username,
        ram_mb=ram_mb,
        java_bin=java_bin,
        extra_jvm_args=extra_list,
        width=width,
        height=height,
        server=server,
    )

    info(f"Wersja:   {_c(vjson['id'], '1')}")
    info(f"Nick:     {_c(username, '1')} (offline UUID: {offline_uuid_dashed(username)})")
    info(f"RAM:      {ram_mb} MB")
    info(f"Java:     {java_bin} (wymagana: {required_java}+)")
    info(f"Katalog:  {game_dir}")

    if dry_run:
        print("\n" + _c("Polecenie uruchomienia (--dry-run):", "1"))
        print(" ".join(cmd))
        return 0

    info("Uruchamiam Minecrafta... (Ctrl+C aby zakończyć)")
    proc = subprocess.Popen(cmd, cwd=str(game_dir))
    try:
        return proc.wait()
    except KeyboardInterrupt:
        warn("Otrzymano Ctrl+C, zamykam grę...")
        proc.send_signal(signal.SIGTERM)
        try:
            return proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            return proc.wait()


def cmd_versions(args: argparse.Namespace) -> int:
    game_dir = Path(args.game_dir).expanduser()
    if args.installed:
        installed = list_installed_versions(game_dir)
        if not installed:
            info(f"Brak zainstalowanych wersji w {game_dir}")
            return 0
        print(_c("Zainstalowane wersje:", "1"))
        for v in installed:
            print(f"  - {v}")
        return 0

    manifest = fetch_manifest(use_cache=not args.refresh)
    latest = manifest.get("latest", {})
    print(f"Najnowszy release:  {_c(latest.get('release', '?'), '32')}")
    print(f"Najnowszy snapshot: {_c(latest.get('snapshot', '?'), '33')}\n")

    versions = manifest.get("versions", [])
    if args.type == "release":
        versions = [v for v in versions if v.get("type") == "release"]
    elif args.type == "snapshot":
        versions = [v for v in versions if v.get("type") == "snapshot"]
    elif args.type == "old":
        versions = [v for v in versions if v.get("type") in ("old_beta", "old_alpha")]

    installed_set = set(list_installed_versions(game_dir))
    limit = args.limit
    for v in versions[:limit]:
        mark = _c(" [zainstalowana]", "32") if v["id"] in installed_set else ""
        date = v.get("releaseTime", "")[:10]
        print(f"  {v['id']:<26} {v['type']:<10} {date}{mark}")
    if len(versions) > limit:
        print(f"\n  ... i jeszcze {len(versions) - limit} wersji (użyj --limit aby zobaczyć więcej).")
    return 0


def cmd_java(_args: argparse.Namespace) -> int:
    installs = find_java_installations()
    if not installs:
        warn("Nie znaleziono żadnej instalacji Javy!")
        print(f"Zainstaluj na {platform_display_name()}:")
        print(f"  {java_install_hint(21)}   # dla MC 1.20.5+")
        print(f"  {java_install_hint(17)}   # dla MC 1.18 - 1.20.4")
        print(f"  {java_install_hint(8)}    # dla MC 1.16.5 i starszych")
        return 1
    print(_c("Wykryte instalacje Javy:", "1"))
    for ver, path in installs:
        print(f"  Java {ver:<3} -> {path}")
    return 0


def interactive_menu(cfg: dict[str, Any]) -> int:
    while True:
        game_dir = Path(cfg["game_dir"]).expanduser()
        installed = list_installed_versions(game_dir)
        current_ver = cfg.get("version") or (installed[0] if installed else "brak")
        print("\n" + _c("=== ProximV Launcher v2.0 (non-premium / offline) ===", "1;32"))
        print(f"  Nick:     {_c(cfg['username'], '1')}")
        print(f"  Wersja:   {_c(current_ver, '1')}")
        print(f"  RAM:      {_c(cfg['ram'], '1')}")
        print(f"  Katalog:  {game_dir}")
        print(f"  Java:     {cfg.get('java_path') or 'auto'}")
        print("-" * 52)
        print("  1) Uruchom grę")
        print("  2) Wybierz / zainstaluj wersję")
        print("  3) Zmień nick")
        print("  4) Zmień ilość RAM")
        print("  5) Sprawdź zainstalowaną Javę")
        print("  0) Wyjdź")
        try:
            choice = input("\nWybór [1]: ").strip() or "1"
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if choice == "0":
            return 0
        elif choice == "1":
            ver = cfg.get("version")
            if not ver:
                try:
                    ver = fetch_manifest()["latest"]["release"]
                    cfg["version"] = ver
                    save_config(cfg)
                    info(f"Wybrano najnowszy release: {ver}")
                except Exception as e:
                    err(str(e))
                    continue
            try:
                return launch_game(
                    version_id=ver,
                    username=cfg["username"],
                    ram_str=cfg["ram"],
                    game_dir=game_dir,
                    java_path=cfg.get("java_path", ""),
                    extra_jvm_args=cfg.get("extra_jvm_args", ""),
                    width=int(cfg.get("width", 0) or 0),
                    height=int(cfg.get("height", 0) or 0),
                )
            except Exception as e:
                err(str(e))
        elif choice == "2":
            try:
                manifest = fetch_manifest()
                releases = [v["id"] for v in manifest.get("versions", []) if v.get("type") == "release"][:15]
                print("\nNajnowsze wydania (release):")
                for i, vid in enumerate(releases, 1):
                    mark = _c(" [zainstalowana]", "32") if vid in installed else ""
                    print(f"  {i:>2}) {vid}{mark}")
                raw = input("\nNumer z listy lub dokładna nazwa wersji (Enter = anuluj): ").strip()
                if not raw:
                    continue
                chosen = releases[int(raw) - 1] if raw.isdigit() and 1 <= int(raw) <= len(releases) else raw
                cfg["version"] = chosen
                save_config(cfg)
                ok(f"Ustawiono wersję: {chosen}")
            except Exception as e:
                err(str(e))
        elif choice == "3":
            raw = input(f"Nowy nick [{cfg['username']}]: ").strip()
            if raw:
                if not validate_username(raw):
                    warn("Nick powinien mieć 3–16 znaków (A-Z, a-z, 0-9, _).")
                add_saved_account(cfg, raw)
                save_config(cfg)
                ok(f"Ustawiono nick: {raw} (UUID: {offline_uuid_dashed(raw)})")
        elif choice == "4":
            raw = input(f"Ilość RAM [{cfg['ram']}] (np. 2G, 4G, 6G): ").strip()
            if raw:
                try:
                    mb = parse_ram_to_mb(raw)
                    cfg["ram"] = raw.upper()
                    save_config(cfg)
                    ok(f"Ustawiono RAM: {cfg['ram']} ({mb} MB)")
                except ValueError as e:
                    err(str(e))
        elif choice == "5":
            cmd_java(argparse.Namespace())
        else:
            warn("Nieznana opcja.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="proximv",
        description="ProximV Launcher v2.0 — launcher do Minecrafta (tryb offline / non-premium, Vanilla + Fabric) dla Linuksa.",
    )
    sub = parser.add_subparsers(dest="command")

    p_play = sub.add_parser("play", help="Pobierz (jeśli brak) i uruchom Minecrafta.")
    p_play.add_argument("-v", "--version", help="Wersja MC, np. 1.21.4 lub 'latest'.")
    p_play.add_argument("--fabric", nargs="?", const="latest", default="", help="Uruchom z Fabric Loader (opcjonalnie podaj wersję).")
    p_play.add_argument("-u", "--username", help="Nick gracza (tryb offline).")
    p_play.add_argument("-r", "--ram", help="Ilość RAM dla JVM, np. 2G, 4G, 4096M.")
    p_play.add_argument("-d", "--game-dir", help=f"Katalog gry (domyślnie: {DEFAULT_GAME_DIR}).")
    p_play.add_argument("--java", help="Ścieżka do pliku wykonywalnego java.")
    p_play.add_argument("--jvm-args", help="Dodatkowe flagi JVM w cudzysłowie.")
    p_play.add_argument("--width", type=int, default=0, help="Szerokość okna gry.")
    p_play.add_argument("--height", type=int, default=0, help="Wysokość okna gry.")
    p_play.add_argument("--server", default="", help="Połącz od razu z serwerem (host lub host:port).")
    p_play.add_argument("--no-download", action="store_true", help="Nie sprawdzaj ani nie pobieraj plików.")
    p_play.add_argument("--dry-run", action="store_true", help="Wypisz polecenie java zamiast uruchamiać grę.")
    p_play.add_argument("--save", action="store_true", help="Zapisz podane opcje jako domyślne.")

    p_inst = sub.add_parser("install", help="Pobierz i zainstaluj wersję bez uruchamiania.")
    p_inst.add_argument("version", help="Wersja MC, np. 1.21.4 lub 'latest'.")
    p_inst.add_argument("--fabric", nargs="?", const="latest", default="", help="Zainstaluj też Fabric Loader.")
    p_inst.add_argument("-d", "--game-dir", help=f"Katalog gry (domyślnie: {DEFAULT_GAME_DIR}).")
    p_inst.add_argument("--force-assets", action="store_true", help="Wymuś ponowne pobranie indeksu zasobów.")

    p_ver = sub.add_parser("versions", help="Lista dostępnych lub zainstalowanych wersji.")
    p_ver.add_argument("--type", choices=["release", "snapshot", "old", "all"], default="release")
    p_ver.add_argument("--limit", type=int, default=25, help="Maksymalna liczba pozycji.")
    p_ver.add_argument("--installed", action="store_true", help="Pokaż tylko zainstalowane wersje.")
    p_ver.add_argument("--refresh", action="store_true", help="Odśwież manifest z serwerów Mojang.")
    p_ver.add_argument("-d", "--game-dir", default=str(DEFAULT_GAME_DIR))

    sub.add_parser("java", help="Sprawdź wykryte instalacje Javy w systemie.")

    p_cfg = sub.add_parser("config", help="Pokaż lub ustaw domyślną konfigurację.")
    p_cfg.add_argument("--username")
    p_cfg.add_argument("--version")
    p_cfg.add_argument("--ram")
    p_cfg.add_argument("--game-dir")
    p_cfg.add_argument("--java")
    p_cfg.add_argument("--jvm-args")

    return parser


def resolve_version_alias(version_id: str) -> str:
    if version_id.lower() in ("latest", "latest-release"):
        return fetch_manifest()["latest"]["release"]
    if version_id.lower() == "latest-snapshot":
        return fetch_manifest()["latest"]["snapshot"]
    return version_id


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config()

    if args.command is None:
        return interactive_menu(cfg)

    try:
        if args.command == "versions":
            return cmd_versions(args)

        if args.command == "java":
            return cmd_java(args)

        if args.command == "config":
            changed = False
            if args.username is not None:
                add_saved_account(cfg, args.username)
                changed = True
            if args.version is not None:
                cfg["version"] = args.version
                changed = True
            if args.ram is not None:
                parse_ram_to_mb(args.ram)
                cfg["ram"] = args.ram.upper()
                changed = True
            if args.game_dir is not None:
                cfg["game_dir"] = str(Path(args.game_dir).expanduser())
                changed = True
            if args.java is not None:
                cfg["java_path"] = args.java
                changed = True
            if args.jvm_args is not None:
                cfg["extra_jvm_args"] = args.jvm_args
                changed = True
            if changed:
                save_config(cfg)
                ok(f"Zapisano konfigurację w {CONFIG_FILE}")
            print(json.dumps(cfg, indent=2, ensure_ascii=False))
            return 0

        if args.command == "install":
            ver = resolve_version_alias(args.version)
            game_dir = Path(args.game_dir or cfg["game_dir"]).expanduser()
            install_version(ver, game_dir, force_assets=args.force_assets, fabric_loader=args.fabric)
            return 0

        if args.command == "play":
            ver = resolve_version_alias(args.version or cfg.get("version") or "latest")
            username = args.username or cfg["username"]
            ram = args.ram or cfg["ram"]
            game_dir = Path(args.game_dir or cfg["game_dir"]).expanduser()
            java_path = args.java if args.java is not None else cfg.get("java_path", "")
            extra_jvm = args.jvm_args if args.jvm_args is not None else cfg.get("extra_jvm_args", "")
            width = args.width or int(cfg.get("width", 0) or 0)
            height = args.height or int(cfg.get("height", 0) or 0)

            if args.save:
                add_saved_account(cfg, username)
                cfg.update({
                    "version": ver,
                    "ram": ram.upper(),
                    "game_dir": str(game_dir),
                    "java_path": java_path,
                    "extra_jvm_args": extra_jvm,
                    "width": width,
                    "height": height,
                })
                save_config(cfg)
                ok(f"Zapisano ustawienia w {CONFIG_FILE}")

            return launch_game(
                version_id=ver,
                username=username,
                ram_str=ram,
                game_dir=game_dir,
                java_path=java_path,
                extra_jvm_args=extra_jvm,
                width=width,
                height=height,
                server=args.server,
                fabric_loader=args.fabric,
                skip_download=args.no_download,
                dry_run=args.dry_run,
            )

    except KeyboardInterrupt:
        print()
        warn("Przerwano przez użytkownika.")
        return 130
    except Exception as e:
        err(str(e))
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
