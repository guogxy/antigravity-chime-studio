---
name: chime-studio
description: >-
  Manage, preview, replace, and customize Antigravity notification sounds for
  question prompts, task completions, errors, shell commands, and session starts
  across 9 languages (zh, en, fr, it, es, de, ru, ja, ko). Use when the user asks
  to change notification chimes, preview popular built-in sounds, switch sound
  themes, adjust volume, mute/unmute alerts, change UI language, or import custom
  audio files (.mp3/.wav/.m4a/.aiff).
---

# Chime Studio — Notification Sound Manager

Chime Studio gives Antigravity reliable, customizable notification chimes that play even when you are viewing the active conversation. It ships with 16 royalty-free popular sounds, 6 one-click themes, macOS system sound support, custom local audio import, and 9 UI languages (`zh`, `en`, `fr`, `it`, `es`, `de`, `ru`, `ja`, `ko`).

## Locating the CLI Script

The manager script lives at `../../scripts/chime.py` relative to this skill directory (typically `~/.gemini/config/plugins/chime-studio/scripts/chime.py`). Always respond in the user's language and optionally pass `--lang <code>` to match their locale.

## Common Commands

Assuming `$CHIME` points to `scripts/chime.py`:

```bash
# Check status and current event sound bindings
python3 "$CHIME" status

# List all 16 built-in sounds, custom imported sounds, and macOS system sounds
python3 "$CHIME" list

# Preview a sound (ID, localized name, sys:<name>, custom:<name>, or file path) or an event
python3 "$CHIME" preview crystal-chime
python3 "$CHIME" preview ask_question
python3 "$CHIME" preview-all --category Gaming

# Replace a sound for an event (ask_question, task_complete, task_error, command_run, session_start)
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" set task_complete level-up --test

# Switch one-click theme (apple-clean, retro-arcade, social-hot, cyber-neon, zen-focus, macos-native)
python3 "$CHIME" presets
python3 "$CHIME" preset retro-arcade --test

# Import a custom local audio file (.mp3/.wav/.m4a/.aiff/.flac/.ogg/.caf) and bind it
python3 "$CHIME" import ~/Desktop/my-ding.mp3 --name my-ding --bind ask_question --test

# Adjust global or per-event volume (0-100 or 0.0-1.0), toggle events, mute/unmute, or set language
python3 "$CHIME" volume 60
python3 "$CHIME" volume 40 --event command_run
python3 "$CHIME" enable command_run
python3 "$CHIME" disable task_error
python3 "$CHIME" lang en
python3 "$CHIME" mute
python3 "$CHIME" unmute
```

## Notes

- See `references/sounds-and-presets.md` for the complete sound & preset reference.
- User settings and custom audio files are stored in persistent `$PLUGIN_DATA` (default `~/.gemini/antigravity/plugin_data/chime-studio`), surviving plugin upgrades.
- If the user also has manual notification hooks in `~/.gemini/config/hooks.json`, remind them to remove duplicates so chimes do not play twice.
