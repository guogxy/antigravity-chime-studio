<p align="center">
  <img src="../assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Beliebte &amp; anpassbare Benachrichtigungstöne für Google Antigravity</strong>
</p>

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.es.md">Español</a> ·
  <strong>Deutsch</strong> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=de"><strong>🌐 Interaktive 9-Sprachen-Website &amp; Live-Soundboard →</strong></a>
</p>

---

## Warum Chime Studio?

Kennst du das? Dein KI-Agent läuft in Antigravity, du schaust kurz woanders hin — oder hast den Chat sogar offen — und merkst erst Minuten später, dass eine Rückfrage auf dich wartet oder die Aufgabe längst fertig ist, **ganz ohne Ton**? Und den integrierten Klang kann man nicht einmal ändern.

**Chime Studio** löst genau das als Plugin ohne externe Abhängigkeiten (für **Antigravity App**, **CLI** und **IDE**):

- **Immer zuverlässig hörbar**: Über Lifecycle-Hooks ertönt sofort ein Signal bei Rückfragen, abgeschlossenen Aufgaben oder Fehlern — selbst wenn das Gesprächsfenster bereits im Vordergrund liegt.
- **16 beliebte integrierte Klänge**: Lizenzfreie 44,1-kHz-Stereo-WAV-Sounds (insgesamt nur 1,8 MB) — Kristall-Klang, Klassischer Dreiklang, Blasen-Pop, Chat-Ping, Wassertropfen, Büro-Klopfen, 8-Bit-Retro-Münze, RPG-Level-Up, Geheimnis-Klang, Cyber-Puls, Lo-Fi Rhodes, Zen-Klangschale, Marimba, Mechanischer Klick, Radar-Ping und Sanfte Warnung.
- **6 Klang-Themen per Klick**: `apple-clean`, `retro-arcade`, `social-hot`, `cyber-neon`, `zen-focus` und `macos-native`.
- **100 % eigene Audiodateien**: Importiere beliebige lokale `.mp3`, `.wav`, `.m4a`, `.aiff`, `.aac`, `.flac`, `.ogg` oder `.caf`-Dateien oder nutze native macOS-Systemklänge (`sys:Glass`, `sys:Ping` usw.).
- **9 Sprachen integriert**: Dokumentation und CLI auf Deutsch, Englisch, Chinesisch, Französisch, Italienisch, Spanisch, Russisch, Japanisch und Koreanisch.
- **Null Abhängigkeiten & null Verzögerung**: Nur Python-3-Standardbibliothek, nicht-blockierende Wiedergabe im Hintergrund, 300-ms-Cooldown, stumm bei manuellem Abbruch (`USER_CANCELED`) und dauerhafte Speicherung in `$PLUGIN_DATA`.

---

## Schnellinstallation & Download

### Option 1: Einzeiler-Installation (empfohlen — macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### Option 2: Über die Antigravity CLI (`agy`)

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### Option 3: Manuell in den Plugin-Ordner klonen

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> Antigravity erkennt das Plugin automatisch (**Customizations → Plugins**). Falls du zuvor manuelle Ton-Hooks in `~/.gemini/config/hooks.json` eingetragen hast, entferne diese, damit nichts doppelt klingelt.

---

## Unterstützte Ereignisse

| Ereignis (`event`) | Auslöser | Hook | Standard | Standardklang |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | Rückfrage-Auswahl im Chat | `PreToolUse (ask_question)` | **Aktiv** | `bubble-pop` |
| `task_complete` | Aufgabe regulär abgeschlossen | `Stop` (ignoriert `USER_CANCELED`) | **Aktiv** | `crystal-chime` |
| `task_error` | Abbruch wegen Fehler / Limit | `Stop` (Fehler / Limit) | **Aktiv** | `soft-alert` |
| `command_run` | Vor einem Shell-Befehl | `PreToolUse (run_command)` | Aus | `radar-ping` |
| `session_start` | Start einer neuen Sitzung | `SessionStart` | Aus | `marimba-ding` |

---

## 16 beliebte integrierte Klänge

`crystal-chime` · `tri-tone` · `bubble-pop` · `slack-knock` · `discord-ping` · `wechat-drop` · `coin-collect` · `level-up` · `zelda-chime` · `cyber-pulse` · `lofi-chord` · `zen-bowl` · `marimba-ding` · `mech-click` · `radar-ping` · `soft-alert`.

---

## Verwendung

### Direkt im Antigravity-Chat (`/chime-studio`)

Sag dem Agent einfach: *„Wechsle zum Thema retro-arcade und spiele eine Vorschau ab“*, *„Setze discord-ping für Rückfragen“* oder *„Importiere ~/Desktop/ding.mp3 für abgeschlossene Aufgaben“*.

### Über die Kommandozeile (`scripts/chime.py`)

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" --lang de status
python3 "$CHIME" --lang de list
python3 "$CHIME" preview level-up
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" preset retro-arcade --test
python3 "$CHIME" import ~/Music/ton.mp3 --name mein-ton --bind task_complete --test
python3 "$CHIME" volume 70
python3 "$CHIME" lang de
```

## Kompatibilität & Deinstallation

- **macOS** (`afplay`), **Linux** (`paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`), **Windows** (PowerShell `MediaPlayer`).
- Deinstallieren: `bash uninstall.sh` (oder `bash uninstall.sh --purge`, um auch eigene Audiodateien zu löschen).

## Lizenz

[MIT](../LICENSE)
