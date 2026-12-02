<p align="center">
  <img src="../assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Sons de notification populaires et personnalisables pour Google Antigravity</strong>
</p>

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <strong>Français</strong> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=fr"><strong>🌐 Site interactif en 9 langues &amp; table d’écoute en direct →</strong></a>
</p>

---

## Pourquoi Chime Studio ?

Vous laissez votre agent IA tourner dans Antigravity, vous changez d'onglet — ou gardez même la fenêtre ouverte — et vous réalisez 5 minutes plus tard qu'il attend votre réponse ou qu'il a terminé **sans émettre le moindre son** ? Et impossible de changer la sonnerie par défaut.

**Chime Studio** résout ce problème avec un plugin Antigravity sans aucune dépendance externe (compatible **Antigravity App**, **CLI** et **IDE**) :

- **Toujours audible au bon moment** : déclenché par les hooks du cycle de vie dès qu'une question s'affiche, qu'une tâche se termine ou qu'une erreur survient — même si la conversation est déjà au premier plan.
- **16 effets sonores populaires intégrés** : WAV stéréo 44,1 kHz libres de droits (1,8 Mo au total) — Carillon Cristal, Tri-Ton, Bulle Pop, Ping Chat, Goutte d'Eau, Toc Boisé, Pièce Rétro 8-bit, Niveau Supérieur RPG, Découverte Secrète, Impulsion Cyber, Rhodes Lo-Fi, Bol Zen, Marimba, Clic Mécanique, Ping Radar et Alerte Douce.
- **6 thèmes sonores en un clic** : `apple-clean`, `retro-arcade`, `social-hot`, `cyber-neon`, `zen-focus`, `macos-native`.
- **100 % personnalisable** : importez vos propres fichiers `.mp3`, `.wav`, `.m4a`, `.aiff`, `.aac`, `.flac`, `.ogg` ou `.caf`, ou utilisez les sons système macOS (`sys:Glass`, `sys:Ping`, etc.).
- **9 langues incluses** : documentation et CLI disponibles en français, anglais, chinois, italien, espagnol, allemand, russe, japonais et coréen.
- **Zéro dépendance & zéro latence** : Python 3 standard uniquement, lecture asynchrone en arrière-plan, délai anti-répétition de 300 ms, silence lors d'une annulation manuelle (`USER_CANCELED`), et stockage persistant dans `$PLUGIN_DATA`.

---

## Installation rapide et téléchargement

### Option 1 : Installation en une ligne (recommandé — macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### Option 2 : Via Antigravity CLI (`agy`)

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### Option 3 : Clonage manuel dans le dossier des plugins

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> Antigravity détecte automatiquement le plugin (**Customizations → Plugins**). Si vous aviez déjà ajouté des hooks sonores dans `~/.gemini/config/hooks.json`, supprimez-les pour éviter les doubles sonneries.

---

## Événements pris en charge

| Événement (`event`) | Déclencheur | Hook | Par défaut | Son par défaut |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | Question interactive / choix affiché | `PreToolUse (ask_question)` | **Activé** | `bubble-pop` |
| `task_complete` | Tâche terminée normalement | `Stop` (ignore `USER_CANCELED`) | **Activé** | `crystal-chime` |
| `task_error` | Arrêt sur erreur ou limite atteinte | `Stop` (erreur / limite) | **Activé** | `soft-alert` |
| `command_run` | Avant une commande terminal | `PreToolUse (run_command)` | Désactivé | `radar-ping` |
| `session_start` | Démarrage d'une nouvelle session | `SessionStart` | Désactivé | `marimba-ding` |

---

## 16 sons populaires intégrés

`crystal-chime` (Carillon Cristal) · `tri-tone` (Tri-Ton) · `bubble-pop` (Bulle Pop) · `slack-knock` (Toc Boisé) · `discord-ping` (Ping Chat) · `wechat-drop` (Goutte d'Eau) · `coin-collect` (Pièce Rétro) · `level-up` (Niveau Supérieur) · `zelda-chime` (Découverte Secrète) · `cyber-pulse` (Impulsion Cyber) · `lofi-chord` (Rhodes Lo-Fi) · `zen-bowl` (Bol Zen) · `marimba-ding` (Marimba) · `mech-click` (Clic Mécanique) · `radar-ping` (Ping Radar) · `soft-alert` (Alerte Douce).

---

## Utilisation

### Dans le chat Antigravity (`/chime-studio`)

Demandez simplement : *« Passe au thème retro-arcade et fais un aperçu »*, *« Remplace le son des questions par discord-ping »* ou *« Importe ~/Desktop/alerte.mp3 pour la fin de tâche »*.

### En ligne de commande (`scripts/chime.py`)

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" --lang fr status
python3 "$CHIME" --lang fr list
python3 "$CHIME" preview level-up
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" preset retro-arcade --test
python3 "$CHIME" import ~/Music/son.mp3 --name mon-son --bind task_complete --test
python3 "$CHIME" volume 70
python3 "$CHIME" lang fr
```

## Compatibilité & désinstallation

- **macOS** (`afplay`), **Linux** (`paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`), **Windows** (PowerShell `MediaPlayer`).
- Désinstaller : `bash uninstall.sh` (ou `bash uninstall.sh --purge` pour effacer aussi vos fichiers audio importés).

## Licence

[MIT](../LICENSE)
