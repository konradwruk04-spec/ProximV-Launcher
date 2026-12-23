# ProximV Launcher v7.5.0 (Linux / Windows / macOS)

Wieloplatformowy launcher Minecrafta (tryb **offline / non-premium**) stworzony przez **Panixyu**.

- **Twórca:** Panixyu
- **Discord twórców:** https://discord.gg/ybRFgZDyQ
- **Obsługiwane systemy:** **Linux**, **Windows**, **macOS**

## Nowości w v7.5.0
- **Automatyczne aktualizacje z GitHub Releases** — launcher sam sprawdza nowe wersje w tle przy starcie (`auto_check_updates`), pokazuje przycisk **`↑ vX.Y.Z`** w górnym pasku i pozwala zaktualizować się **1 kliknięciem** z weryfikacją **SHA-256** oraz bezpiecznym rozpakowaniem (nie rusza Twoich kont, profili, modów ani światów!).
- Opcja **`Automatycznie pobieraj i instaluj aktualizacje w tle`** w zakładce **`Ustawienia`**.

## Nowości w v7.4.0
- **Kinowa animacja startowa (Intro)** przy odpalaniu launchera (3 style: **`Zorza + Logo`**, **`Portal Warp`**, **`Minimalistyczne`**) z kliknięciem/Esc do pominięcia oraz przyciskiem **`Odtwórz intro`** w **`Motywy`** i **`Ctrl+K`**.
- **Ulepszony wygląd v7.4:** podwójna orbitalna aureola ProximV za skinem 3D, unoszące się iskry diamentowe, oddychająca zorza w całym oknie, szklana oprawa logo w panelu bocznym i wyraźniejsze karty motywów.
- **2 nowe motywy (razem 12!):** **`Tokyo Night`** i **`Synthwave Dusk`**.

## Nowości w v7.3.0
- **Glass Studio UI** — szklane karty (`Glassmorphism`), wielowarstwowa zorza polarna w tle i `HeroBanner`, prawdziwa siatka perspektywy, holograficzny podest pod skinem 3D, gradientowy pasek RAM oraz wyraźne strzałki w polach wyboru.
- **2 nowe motywy (razem 10!)**: **`Midnight Glass`** i **`Obsidian Ember`**, plus przełącznik **`Szklane karty`** i suwak **`Poświata`** (`40%–150%`).
- **Paleta poleceń `Ctrl+K`** — błyskawiczne wyszukiwanie i uruchamianie akcji, zakładek, profili, kont i motywów.
- **Automatyczny analizator crashów** (`Ostatni crash` + auto-analiza po błędzie gry) — wykrywa błędy Mixin, brakujące zależności, złą wersję Javy, OOM i OpenGL.
- **Więcej narzędzi**: siatka **Szybkich akcji 2×3**, filtry logów w **Konsoli** (`Wszystkie`, `Błędy`, `Ostrzeżenia`, `OK`), **Auto-backup najnowszego świata przed startem (ZIP)** oraz **`Diagnostyka`** systemu jednym kliknięciem.

## Nowości w v7.2.1
- **Automatyczne zależności modów z Modrinth** (np. `Forge Config API Port` dla `Remove Reloading Screen`).
- **Ochrona przed crashem Javy przed startem gry** — skanuje mody Fabric (także zagnieżdżone w `META-INF/jars`) i oferuje auto-wyłączenie niezgodnych (np. `C2ME` wymagający Java 22+ na Java 21).

## Nowości w v7.2
- **Płynne animacje przejść** między wszystkimi zakładkami i podzakładkami (4 style do wyboru w **`Motywy`**: `Slajd + Fade`, `Winda (pionowy)`, `Zoom + Fade`, `Przenikanie (Fade)`).
- **Świetlisty wskaźnik** płynnie przesuwający się za aktywną opcją w panelu bocznym oraz animowana zmiana tytułu w górnym pasku.

## Nowości w v7.1
- **Mega Zestaw FPS (40 modów)** w zakładce **`Mody`**: interaktywne okno wyboru 40 modów optymalizacyjnych z Modrinth (Fabric), z presetami **`Core (12)`**, **`Polecane (26)`**, **`Wszystkie (40)`**, wyszukiwarką, filtrem kategorii (`Core & Render`, `Chunki & Sieć`, `Pamięć & UI`, `Stabilność & Narzędzia`), opisami po polsku i wykrywaniem już zainstalowanych modów.

## Nowości w v7.0
- Nowa zakładka **`Wersje`** z 3 podzakładkami:
  - **Wszystkie wersje MC** (Release / Snapshot / Old Beta / Old Alpha / Zainstalowane) z wyszukiwarką, opisami aktualizacji, przyciskami **`Użyj`**, **`Pobierz`**, **`Wiki`** i **`Usuń`**
  - **Historia Minecrafta** (oś czasu od **Alpha 1.0.4** i **Beta 1.7.3** aż po **1.21.4 The Garden Awakens**)
  - **Historia Launchera (v1–v7)** — pełny dziennik zmian ProximV Launchera
- **Eksport listy modów (`.txt`)** w zakładce **`Mody`**
- Skróty klawiszowe zaktualizowane pod 9 zakładek (`Ctrl+1..9`, `Ctrl+Return`, `Ctrl+T`)

## Szybka instalacja

### Linux (Arch / CachyOS / inne)
```bash
sudo pacman -S jre21-openjdk
bash install-app.sh
proximv-launcher
```
*(Tryb terminalowy: `proximv`)*

### Windows 10 / 11
1. Zainstaluj Pythona 3.12 (`winget install Python.Python.3.12`) i Javę 21 (`winget install EclipseAdoptium.Temurin.21.JRE`).
2. Uruchom dwuklikiem **`install-windows.bat`** — zainstaluje `PySide6` i utworzy skrót **`ProximV Launcher`** z ikoną na pulpicie.

### macOS (Intel i Apple Silicon M1–M4)
1. Zainstaluj Javę 21: `brew install --cask temurin@21`.
2. Uruchom **`install-macos.command`** (`bash install-macos.command`) — zainstaluje `PySide6` i utworzy **`~/Applications/ProximV Launcher.app`** z ikoną.

## Budowanie samodzielnych plików (`.exe` / `.app` / Linux binary)
```bash
pip install -r requirements.txt pyinstaller
python3 build-release.py
```
Do repozytorium dodałem też gotowy workflow GitHub Actions w `.github/workflows/build.yml`, który buduje paczki dla **Linux**, **Windows** i **macOS** automatycznie.

## Główne funkcje
- **Nowoczesne GUI (PySide6 / Qt6)** + **8 motywów** + animowany baner ze **skinem 3D** na izometrycznym podeście (wgrywanie własnych skinów `.png`)
- **Konta offline** (wiele nicków, etykiety, awatary 8×8, UUID)
- **Profile Vanilla & Fabric** (izolowane katalogi, eksport/import `.json`)
- **Mody i dodatki:** karty z ikonami z `.jar` / **Modrinth**, **Zestaw FPS (1-klik)**, **Resourcepacki** i **Shadery**
- **Światy & screenshoty** z backupem `.zip`, **Ping serwera (SLP)** + ulubione serwery (`★`)
- **Edytor `options.txt`**, presety flag JVM, zmienne środowiskowe, hooki przed/po grze, GameMode/MangoHud (Linux), użycie dysku i skróty klawiszowe (`Ctrl+1..8`, `Ctrl+Return`, `Ctrl+T`)
