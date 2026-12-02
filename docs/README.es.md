<p align="center">
  <img src="../assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Sonidos de notificación populares y personalizables para Google Antigravity</strong>
</p>

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.it.md">Italiano</a> ·
  <strong>Español</strong> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=es"><strong>🌐 Sitio interactivo en 9 idiomas y panel de sonidos en vivo →</strong></a>
</p>

---

## ¿Por qué Chime Studio?

¿Alguna vez dejaste a tu agente IA trabajando en Antigravity, cambiaste de pestaña —o incluso dejaste el chat abierto— y minutos después te diste cuenta de que estaba esperando una respuesta o ya había terminado **sin emitir ningún sonido**? Y ni siquiera puedes cambiar el tono integrado.

**Chime Studio** soluciona esto con un plugin sin dependencias externas para **Antigravity App**, **CLI** e **IDE**:

- **Siempre suena cuando importa**: se activa mediante hooks de ciclo de vida al aparecer preguntas interactivas, finalizar tareas o producirse errores —incluso si estás viendo esa conversación.
- **16 efectos populares integrados**: WAV estéreo de 44,1 kHz libres de derechos (1,8 MB en total) — Campana de Cristal, Tri-Tono, Burbuja Pop, Ping de Chat, Gota de Agua, Toque de Oficina, Moneda Retro 8-bit, Subir de Nivel RPG, Hallazgo Secreto, Pulso Cyber, Rhodes Lo-Fi, Cuenco Zen, Marimba, Clic Mecánico, Ping de Radar y Alerta Suave.
- **6 temas de sonido en un clic**: `apple-clean`, `retro-arcade`, `social-hot`, `cyber-neon`, `zen-focus` y `macos-native`.
- **Audio 100 % personalizable**: importa cualquier archivo local `.mp3`, `.wav`, `.m4a`, `.aiff`, `.aac`, `.flac`, `.ogg` o `.caf`, o usa sonidos nativos de macOS (`sys:Glass`, `sys:Ping`, etc.).
- **9 idiomas integrados**: documentación y CLI en español, inglés, chino, francés, italiano, alemán, ruso, japonés y coreano.
- **Cero dependencias y cero bloqueos**: solo biblioteca estándar de Python 3, reproducción en segundo plano, enfriamiento de 300 ms, silencio al cancelar manualmente (`USER_CANCELED`) y datos persistentes en `$PLUGIN_DATA`.

---

## Descarga e instalación rápida

### Opción 1: Instalación en una sola línea (recomendado — macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### Opción 2: Con Antigravity CLI (`agy`)

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### Opción 3: Clonación manual en la carpeta de plugins

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> Antigravity detecta el plugin automáticamente (**Customizations → Plugins**). Si tenías hooks de sonido manuales en `~/.gemini/config/hooks.json`, elimínalos para evitar sonidos duplicados.

---

## Eventos compatibles

| Evento (`event`) | Cuándo suena | Hook | Por defecto | Sonido inicial |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | Opciones de pregunta en el chat | `PreToolUse (ask_question)` | **Activo** | `bubble-pop` |
| `task_complete` | Tarea completada normalmente | `Stop` (omite `USER_CANCELED`) | **Activo** | `crystal-chime` |
| `task_error` | Detención por error o límite | `Stop` (error / límite) | **Activo** | `soft-alert` |
| `command_run` | Antes de ejecutar un comando shell | `PreToolUse (run_command)` | Inactivo | `radar-ping` |
| `session_start` | Inicio de nueva conversación | `SessionStart` | Inactivo | `marimba-ding` |

---

## 16 sonidos populares incluidos

`crystal-chime` · `tri-tone` · `bubble-pop` · `slack-knock` · `discord-ping` · `wechat-drop` · `coin-collect` · `level-up` · `zelda-chime` · `cyber-pulse` · `lofi-chord` · `zen-bowl` · `marimba-ding` · `mech-click` · `radar-ping` · `soft-alert`.

---

## Cómo usarlo

### Desde el chat de Antigravity (`/chime-studio`)

Pide directamente: *"Cambia al tema retro-arcade y haz una prueba"*, *"Cambia el sonido de preguntas a discord-ping"* o *"Importa ~/Desktop/ding.mp3 para tareas completadas"*.

### Desde la terminal (`scripts/chime.py`)

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" --lang es status
python3 "$CHIME" --lang es list
python3 "$CHIME" preview level-up
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" preset retro-arcade --test
python3 "$CHIME" import ~/Music/tono.mp3 --name mi-tono --bind task_complete --test
python3 "$CHIME" volume 70
python3 "$CHIME" lang es
```

## Compatibilidad y desinstalación

- **macOS** (`afplay`), **Linux** (`paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`), **Windows** (PowerShell `MediaPlayer`).
- Desinstalar: `bash uninstall.sh` (o `bash uninstall.sh --purge` para borrar también tus archivos de audio importados).

## Licencia

[MIT](../LICENSE)
