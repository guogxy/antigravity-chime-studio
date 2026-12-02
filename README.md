<p align="center">
  <img src="assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Customizable notification chimes &amp; popular sound effects for Google Antigravity</strong>
</p>

<p align="center">
  <strong>English</strong> ·
  <a href="docs/README.zh-CN.md">简体中文</a> ·
  <a href="docs/README.fr.md">Français</a> ·
  <a href="docs/README.it.md">Italiano</a> ·
  <a href="docs/README.es.md">Español</a> ·
  <a href="docs/README.de.md">Deutsch</a> ·
  <a href="docs/README.ru.md">Русский</a> ·
  <a href="docs/README.ja.md">日本語</a> ·
  <a href="docs/README.ko.md">한국어</a>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=en"><strong>🌐 Interactive 9-Language Website &amp; Live Soundboard →</strong></a>
</p>

---

## Why Chime Studio?

Ever leave your AI agent running in Antigravity, glance away for a minute—or even keep the chat open—and realize it has been sitting there waiting for you to pick an option or finished 5 minutes ago with **zero sound**? And even when native alerts play, you can't swap the chime.

**Chime Studio** fixes that with a zero-dependency Antigravity plugin (works on **Antigravity App**, **CLI**, and **IDE**):

- **Always audible when you want it**: Plays via lifecycle hooks whenever a question prompt pops up, a task finishes, or an error hits—even if the conversation window is already in front of you.
- **16 built-in popular sound effects**: Studio-clean, royalty-free 44.1 kHz stereo WAV chimes (1.8 MB total)—Apple-style crystal chime, classic tri-tone, bubble pop, chat ping, water drop, workspace knock, 8-bit coin, RPG level-up, secret discovery chime, cyber pulse, Lo-Fi Rhodes, Zen singing bowl, marimba, mechanical key click, sonar radar, and soft alert.
- **6 one-click sound themes**: `apple-clean`, `retro-arcade`, `social-hot`, `cyber-neon`, `zen-focus`, and `macos-native`.
- **100% custom audio support**: Import any local `.mp3`, `.wav`, `.m4a`, `.aiff`, `.aac`, `.flac`, `.ogg`, or `.caf` file, or pick any native macOS system sound (`sys:Glass`, `sys:Ping`, etc.).
- **9 languages built in**: Both documentation and CLI support English, 简体中文, Français, Italiano, Español, Deutsch, Русский, 日本語, and 한국어.
- **Zero dependencies & zero lag**: Pure Python 3 standard library, non-blocking background playback, 300ms cooldown debounce, silent on manual cancel (`USER_CANCELED`), and persistent settings stored safely in `$PLUGIN_DATA`.

---

## Quick Install & Download

### Option 1: One-Line Install (Recommended — macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### Option 2: Install via Antigravity CLI (`agy`)

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### Option 3: Manual Clone into Antigravity Plugins Folder

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> Antigravity discovers the plugin automatically (manage it anytime in **Customizations → Plugins**). If you previously added manual sound hooks in `~/.gemini/config/hooks.json`, remove them to avoid double chimes.

---

## Supported Events

| Event (`event`) | Trigger | Lifecycle Hook | Default | Default Chime |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | Interactive question options appear | `PreToolUse (ask_question)` | **ON** | `bubble-pop` |
| `task_complete` | Agent finishes a turn normally | `Stop` (skips `USER_CANCELED`) | **ON** | `crystal-chime` |
| `task_error` | Turn stops due to error / limit | `Stop` (error / budget limit) | **ON** | `soft-alert` |
| `command_run` | Before a terminal command runs | `PreToolUse (run_command)` | OFF | `radar-ping` |
| `session_start` | New conversation initialized | `SessionStart` | OFF | `marimba-ding` |

> Tip: If your permission policy prompts before shell commands, enable `command_run` (`enable command_run`) for an instant chime right before commands wait on you.

---

## 16 Built-in Popular Sounds

| Sound ID | Name | Category | Description |
| :--- | :--- | :--- | :--- |
| `crystal-chime` | Crystal Chime | Minimal | Luminous two-step glass chime for task completion |
| `tri-tone` | Classic Tri-Tone | Classic | Bright three-note ascending notification chime |
| `bubble-pop` | Bubble Pop | Social | Crisp playful upward bubble pop for question prompts |
| `slack-knock` | Workspace Knock | Office | Warm woody triple tap, gentle and clear |
| `discord-ping` | Chat Ping | Social | Punchy two-tone upward ping with high clarity |
| `wechat-drop` | Water Drop | Social | Clean upward water droplet with subtle shimmer |
| `coin-collect` | Retro Coin | Gaming | Classic 8-bit pixel arcade coin pickup (B5→E6) |
| `level-up` | Level Up | Gaming | Uplifting RPG victory arpeggio for finished tasks |
| `zelda-chime` | Secret Chime | Gaming | Magical fantasy harp-celesta discovery motif |
| `cyber-pulse` | Cyber Pulse | Sci-Fi | Futuristic FM synth dual confirmation pulse |
| `lofi-chord` | Lo-Fi Rhodes | Focus | Warm rolled electric piano Maj7 chord |
| `zen-bowl` | Zen Bowl | Focus | Airy Tibetan singing bowl overtones for deep focus |
| `marimba-ding` | Marimba Ding | Office | Smooth, rounded rosewood marimba duet |
| `mech-click` | Mech Click | Tactile | Crisp thocky mechanical key switch confirmation |
| `radar-ping` | Radar Ping | Alert | Clean sonar ping with subtle echo for approvals |
| `soft-alert` | Soft Alert | Error | Gentle descending minor third for errors |

*(macOS users also get automatic access to all native system chimes: `sys:Glass`, `sys:Ping`, `sys:Hero`, `sys:Pop`, `sys:Submarine`, `sys:Tink`, etc.)*

---

## How to Use

### 1. Manage Directly in Antigravity Chat (`/chime-studio`)

Just ask your agent in any language:
- *"Show my Chime Studio status and preview all gaming chimes"*
- *"Switch to the retro-arcade theme and test it"*
- *"Replace the question prompt chime with discord-ping"*
- *"Import ~/Desktop/ding.mp3 and bind it to task completion"*
- *"Set volume to 60% and enable sound before terminal commands"*

### 2. Command Line (`scripts/chime.py`)

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" status                                          # View current config
python3 "$CHIME" list                                            # List all built-in, custom & system sounds
python3 "$CHIME" preview level-up                                # Preview a sound
python3 "$CHIME" preview-all --category Gaming                   # Preview a whole category
python3 "$CHIME" set ask_question discord-ping --enable --test   # Replace a sound
python3 "$CHIME" set all crystal-chime --test                    # Replace all notification sounds at once
python3 "$CHIME" preset retro-arcade --test                      # Apply a 1-click theme
python3 "$CHIME" import ~/Music/ding.mp3 --name ding --bind all --test  # Import custom audio & replace all alerts
python3 "$CHIME" volume 70                                       # Global volume (0-100 or 0.0-1.0)
python3 "$CHIME" volume 45 --event command_run                   # Per-event volume
python3 "$CHIME" enable command_run                              # Enable an event
python3 "$CHIME" disable task_error                              # Disable an event
python3 "$CHIME" lang en                                         # Switch CLI language (zh/en/fr/it/es/de/ru/ja/ko/auto)
python3 "$CHIME" mute / unmute                                   # Global mute toggle
```

---

## Cross-Platform Playback

- **macOS**: Native `afplay` (supports volume and all standard audio formats)
- **Linux**: Auto-detects `paplay`, `pw-play`, `ffplay`, `mpv`, or `aplay`
- **Windows**: PowerShell `MediaPlayer` / `SoundPlayer`

## Uninstall

```bash
# Remove plugin only (keeps your custom audio files & settings)
bash uninstall.sh

# Remove plugin and purge custom audio & settings
bash uninstall.sh --purge
```

## License

[MIT](LICENSE)
