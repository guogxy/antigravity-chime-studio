<p align="center">
  <img src="../assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Suoni di notifica popolari e personalizzabili per Google Antigravity</strong>
</p>

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.fr.md">Français</a> ·
  <strong>Italiano</strong> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=it"><strong>🌐 Sito interattivo in 9 lingue e soundboard dal vivo →</strong></a>
</p>

---

## Perché Chime Studio?

Ti è mai capitato di lasciare l'agente AI al lavoro su Antigravity, distogliere lo sguardo un attimo — o perfino restare sulla chat — e accorgerti dopo minuti che si è fermato per farti una domanda o ha finito **senza alcun suono**? E senza poter personalizzare la suoneria?

**Chime Studio** risolve il problema con un plugin Antigravity senza dipendenze esterne (funziona su **Antigravity App**, **CLI** e **IDE**):

- **Sempre udibile quando serve**: attivato tramite hook di ciclo di vita quando appare una domanda interattiva, un'attività termina o si verifica un errore — anche se la chat è già aperta davanti a te.
- **16 effetti sonori popolari inclusi**: file WAV stereo 44,1 kHz royalty-free (1,8 MB totali) — Campanello Cristallo, Tri-Tono, Bolla Pop, Ping Chat, Goccia d'Acqua, Tocco Legnoso, Moneta Retrò 8-bit, Level Up RPG, Scoperta Segreta, Impulso Cyber, Rhodes Lo-Fi, Campana Zen, Marimba, Clic Meccanico, Ping Radar e Avviso Morbido.
- **6 temi sonori rapidi**: `apple-clean`, `retro-arcade`, `social-hot`, `cyber-neon`, `zen-focus`, `macos-native`.
- **Audio personalizzato al 100%**: importa qualsiasi file locale `.mp3`, `.wav`, `.m4a`, `.aiff`, `.aac`, `.flac`, `.ogg` o `.caf`, oppure usa i suoni di sistema macOS (`sys:Glass`, `sys:Ping`, ecc.).
- **9 lingue integrate**: documentazione e CLI in italiano, inglese, cinese, francese, spagnolo, tedesco, russo, giapponese e coreano.
- **Zero dipendenze e zero ritardi**: solo Python 3 standard, riproduzione asincrona in background, cooldown di 300 ms, silenzioso se annulli manualmente (`USER_CANCELED`) e configurazione persistente in `$PLUGIN_DATA`.

---

## Installazione rapida e download

### Opzione 1: Installazione in un solo comando (consigliata — macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### Opzione 2: Tramite Antigravity CLI (`agy`)

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### Opzione 3: Clone manuale nella cartella plugin

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> Antigravity rileva automaticamente il plugin (**Customizations → Plugins**). Se hai già configurato hook audio manuali in `~/.gemini/config/hooks.json`, rimuovili per evitare doppi suoni.

---

## Eventi supportati

| Evento (`event`) | Quando suona | Hook | Predefinito | Suono predefinito |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | Domanda con opzioni nella chat | `PreToolUse (ask_question)` | **Attivo** | `bubble-pop` |
| `task_complete` | Attività completata con successo | `Stop` (ignora `USER_CANCELED`) | **Attivo** | `crystal-chime` |
| `task_error` | Interruzione per errore o limite | `Stop` (errore / limite) | **Attivo** | `soft-alert` |
| `command_run` | Prima di eseguire un comando shell | `PreToolUse (run_command)` | Spento | `radar-ping` |
| `session_start` | Avvio nuova conversazione | `SessionStart` | Spento | `marimba-ding` |

---

## 16 suoni popolari integrati

`crystal-chime` · `tri-tone` · `bubble-pop` · `slack-knock` · `discord-ping` · `wechat-drop` · `coin-collect` · `level-up` · `zelda-chime` · `cyber-pulse` · `lofi-chord` · `zen-bowl` · `marimba-ding` · `mech-click` · `radar-ping` · `soft-alert`.

---

## Come si usa

### Nella chat di Antigravity (`/chime-studio`)

Chiedi direttamente: *"Attiva il tema retro-arcade e fammelo ascoltare"*, *"Cambia il suono delle domande in discord-ping"* oppure *"Importa ~/Desktop/ding.mp3 per il completamento delle attività"*.

### Da terminale (`scripts/chime.py`)

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" --lang it status
python3 "$CHIME" --lang it list
python3 "$CHIME" preview level-up
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" preset retro-arcade --test
python3 "$CHIME" import ~/Music/suono.mp3 --name mio-suono --bind task_complete --test
python3 "$CHIME" volume 70
python3 "$CHIME" lang it
```

## Compatibilità e disinstallazione

- **macOS** (`afplay`), **Linux** (`paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`), **Windows** (PowerShell `MediaPlayer`).
- Disinstallazione: `bash uninstall.sh` (aggiungi `--purge` per eliminare anche i tuoi file audio personalizzati).

## Licenza

[MIT](../LICENSE)
