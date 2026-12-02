<p align="center">
  <img src="../assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Популярные и настраиваемые звуки уведомлений для Google Antigravity</strong>
</p>

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <strong>Русский</strong> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=ru"><strong>🌐 Интерактивный сайт на 9 языках и прослушивание звуков →</strong></a>
</p>

---

## Зачем нужен Chime Studio?

Бывало, что вы запускаете ИИ-агента в Antigravity, отвлекаетесь на другую вкладку — или даже оставляете чат открытым — а через 5 минут замечаете, что он давно ждёт ваш выбор в вопросе или уже закончил задачу **в полной тишине**? При этом встроенный звук даже нельзя поменять.

**Chime Studio** решает эту проблему как плагин без внешних зависимостей (работает в **Antigravity App**, **CLI** и **IDE**):

- **Звук срабатывает всегда, когда нужно**: хуки жизненного цикла мгновенно подают сигнал при появлении вопроса, завершении задачи или ошибке — даже если окно чата открыто прямо перед вами.
- **16 популярных встроенных эффектов**: стерео WAV 44,1 кГц без лицензионных ограничений (всего 1,8 МБ) — Хрустальный звон, Классический тритон, Пузырёк Поп, Чат-пинг, Капля воды, Рабочий стук, 8-битная монетка, RPG Level-Up, Находка секрета, Кибер-импульс, Lo-Fi Родес, Дзен-чаша, Маримба, Механический клик, Радарный пинг и Мягкая тревога.
- **6 готовых звуковых тем в один клик**: `apple-clean`, `retro-arcade`, `social-hot`, `cyber-neon`, `zen-focus` и `macos-native`.
- **100% свои аудиофайлы**: импортируйте любые локальные `.mp3`, `.wav`, `.m4a`, `.aiff`, `.aac`, `.flac`, `.ogg`, `.caf` или используйте системные звуки macOS (`sys:Glass`, `sys:Ping` и др.).
- **9 языков интерфейса и документации**: русский, английский, китайский, французский, итальянский, испанский, немецкий, японский и корейский.
- **Без зависимостей и задержек**: только стандартная библиотека Python 3, асинхронное воспроизведение в фоне, защита от повторов (300 мс), тишина при ручной отмене (`USER_CANCELED`) и хранение настроек в `$PLUGIN_DATA`.

---

## Быстрая установка и скачивание

### Вариант 1: Установка одной командой (рекомендуется — macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### Вариант 2: Через Antigravity CLI (`agy`)

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### Вариант 3: Клонирование в папку плагинов вручную

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> Antigravity подхватит плагин автоматически (**Customizations → Plugins**). Если раньше вы добавляли ручные звуковые хуки в `~/.gemini/config/hooks.json`, удалите их, чтобы избежать двойного сигнала.

---

## Поддерживаемые события

| Событие (`event`) | Когда срабатывает | Хук | По умолчанию | Звук по умолчанию |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | Появилась карточка вопроса | `PreToolUse (ask_question)` | **Вкл** | `bubble-pop` |
| `task_complete` | Задача успешно завершена | `Stop` (без `USER_CANCELED`) | **Вкл** | `crystal-chime` |
| `task_error` | Остановка из-за ошибки / лимита | `Stop` (ошибка / лимит) | **Вкл** | `soft-alert` |
| `command_run` | Перед запуском команды shell | `PreToolUse (run_command)` | Выкл | `radar-ping` |
| `session_start` | Начало нового диалога | `SessionStart` | Выкл | `marimba-ding` |

---

## 16 встроенных популярных звуков

`crystal-chime` · `tri-tone` · `bubble-pop` · `slack-knock` · `discord-ping` · `wechat-drop` · `coin-collect` · `level-up` · `zelda-chime` · `cyber-pulse` · `lofi-chord` · `zen-bowl` · `marimba-ding` · `mech-click` · `radar-ping` · `soft-alert`.

---

## Как пользоваться

### Прямо в чате Antigravity (`/chime-studio`)

Просто напишите агенту: *«Включи тему retro-arcade и дай послушать»*, *«Поставь discord-ping на вопросы»* или *«Импортируй ~/Desktop/ding.mp3 на завершение задачи»*.

### Через терминал (`scripts/chime.py`)

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" --lang ru status
python3 "$CHIME" --lang ru list
python3 "$CHIME" preview level-up
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" preset retro-arcade --test
python3 "$CHIME" import ~/Music/sound.mp3 --name my-sound --bind task_complete --test
python3 "$CHIME" volume 70
python3 "$CHIME" lang ru
```

## Совместимость и удаление

- **macOS** (`afplay`), **Linux** (`paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`), **Windows** (PowerShell `MediaPlayer`).
- Удаление: `bash uninstall.sh` (или `bash uninstall.sh --purge`, чтобы удалить и импортированные файлы).

## Лицензия

[MIT](../LICENSE)
