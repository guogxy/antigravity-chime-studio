---
name: chime-studio
description: >-
  Manage, preview, replace, and customize Antigravity notification sounds for
  question prompts, task completions, errors, shell commands, and session starts.
  Use when the user asks to change notification chimes, preview popular built-in
  sounds, switch sound themes, adjust chime volume, mute/unmute alerts, or
  import their own custom audio files (.mp3/.wav/.m4a/.aiff).
---

# Chime Studio — 提示音与自定义音效管理

Chime Studio 为 Antigravity 提供跨会话的自定义提示音（即使当前停留在对话页也能响铃），内置 16 款热门无版权音效、6 套一键主题包、macOS 原生系统音效支持，以及任意本地音频文件导入能力。

## 定位管理脚本

脚本位于当前 Skill 目录的相对路径 `../../scripts/chime.py`（即插件根目录的 `scripts/chime.py`）。运行前先定位其绝对路径（通常为 `~/.gemini/config/plugins/chime-studio/scripts/chime.py` 或当前插件目录下的 `scripts/chime.py`）。

## 常用操作命令

假设 `$CHIME` 指向 `scripts/chime.py`：

1. **查看当前状态与事件配置**：
   ```bash
   python3 "$CHIME" status
   ```
2. **列出全部内置热门音效、已导入自定义音效及系统音效**：
   ```bash
   python3 "$CHIME" list
   ```
3. **试听单个音效或某事件当前音效**（支持英文 ID、中文名、事件名、`sys:名称`、`custom:名称` 或本地路径）：
   ```bash
   python3 "$CHIME" preview crystal-chime
   python3 "$CHIME" preview 复古金币
   python3 "$CHIME" preview ask_question
   ```
4. **按分类试听热门音效**：
   ```bash
   python3 "$CHIME" preview-all --category 热门游戏
   ```
5. **替换指定事件的提示音**（可选 `--enable` 同时启用，`--test` 立即试听）：
   - 可用事件：`ask_question`（弹出提问选项）、`task_complete`（任务完成）、`task_error`（任务报错）、`command_run`（终端命令前提示）、`session_start`（新对话开始）
   ```bash
   python3 "$CHIME" set ask_question discord-ping --enable --test
   python3 "$CHIME" set task_complete level-up --test
   python3 "$CHIME" set command_run radar-ping --enable --test
   ```
6. **一键切换热门音效主题包**：
   - 可选主题：`apple-clean`、`retro-arcade`、`social-hot`、`cyber-neon`、`zen-focus`、`macos-native`
   ```bash
   python3 "$CHIME" presets
   python3 "$CHIME" preset retro-arcade --test
   ```
7. **导入用户自己的本地音频文件并绑定**（支持 `.wav` / `.mp3` / `.m4a` / `.aiff` / `.aac` / `.flac` / `.ogg` / `.caf`）：
   ```bash
   python3 "$CHIME" import ~/Desktop/my-ding.mp3 --name my-ding --bind ask_question --test
   ```
8. **调整音量 / 开关单个事件 / 全局静音**：
   ```bash
   python3 "$CHIME" volume 60
   python3 "$CHIME" volume 40 --event command_run
   python3 "$CHIME" enable command_run
   python3 "$CHIME" disable task_error
   python3 "$CHIME" mute
   python3 "$CHIME" unmute
   ```

## 使用建议

- 完整音效表与主题详情可按需查阅 `references/sounds-and-presets.md`。
- 所有用户配置与导入的自定义音频保存在持久化数据目录（`$PLUGIN_DATA` 或 `~/.gemini/antigravity/plugin_data/chime-studio`），插件更新不会丢失。
- 如果用户同时在 `~/.gemini/config/hooks.json` 中手动配置了旧的提示音 Hook，提醒用户移除重复的旧 Hook 以免响两声。
