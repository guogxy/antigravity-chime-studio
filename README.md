# Chime Studio — Antigravity 自定义提示音插件

<p align="center">
  <img src="assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

**Chime Studio** 是一款零依赖的 [Google Antigravity](https://antigravity.google) 插件（支持 Antigravity App、CLI 与 IDE）。它为 Agent 的**弹出提问选项、任务完成、报错中断、终端命令执行前、新会话开始**等节点提供可自由替换与自定义的提示音——**即使你正停留在当前对话页面、或未开启系统通知弹窗，也能精准响铃**。

---

## 核心特性

- **开箱即用的 16 款热门音效**：全部 44.1 kHz 立体声无版权原创合成 WAV（总计仅 1.8 MB），涵盖果味风铃、经典三全音、泡泡波普、开黑叮咚、清脆水滴、复古金币、RPG 升级、秘宝发现、赛博脉冲、Lo-Fi 电钢、禅意颂钵、机械轴轻响、声呐雷达等。
- **6 套一键主题包**：`apple-clean`（果味极简）、`retro-arcade`（复古游戏机）、`social-hot`（热门社交风）、`cyber-neon`（赛博科技感）、`zen-focus`（禅意专注）、`macos-native`（macOS 系统原声）。
- **完全自定义音频**：支持导入任意本地 `.mp3` / `.wav` / `.m4a` / `.aiff` / `.aac` / `.flac` / `.ogg` / `.caf` 文件，也支持直接调用全部 macOS 系统音效（`sys:Glass`、`sys:Ping` 等）。
- **对话直接管理（内置 `/chime-studio` Skill）**：无需手改 JSON，在 Antigravity 里直接说“把完成音换成复古金币”“试听热门游戏音效”“导入桌面的 ding.mp3 替换提问提示音”即可完成设置。
- **零依赖 & 零阻塞**：仅依赖 Python 3 标准库；Hook 采用非阻塞后台播放 + 防抖冷却（默认 300ms），不拖慢 Agent 执行，手动取消任务时自动保持静默；所有个人配置与自定义音频持久化存放在 `$PLUGIN_DATA`，升级插件不会丢失。

---

## 快速安装

### 方式一：一键脚本安装（推荐，适用于 Antigravity App / IDE / CLI）

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### 方式二：使用 Antigravity CLI（`agy`）

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### 方式三：手动克隆到本地插件目录

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> 安装后 Antigravity 会自动发现并加载插件（可在侧边栏 **Customizations → Plugins** 中随时开关）。如果此前在 `~/.gemini/config/hooks.json` 里手动配置过提示音 Hook，建议删除旧配置以避免响两声。

---

## 支持的提醒事件

| 事件名 (`event`) | 中文说明 | 触发 Hook | 默认状态 | 默认音效 |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | 弹出提问选项 | `PreToolUse (ask_question)` | **开启** | `bubble-pop`（泡泡波普） |
| `task_complete` | 本轮任务正常完成 | `Stop`（自动忽略手动取消） | **开启** | `crystal-chime`（水晶风铃） |
| `task_error` | 任务报错 / 达到上限中断 | `Stop`（错误或上限终止） | **开启** | `soft-alert`（柔和警示） |
| `command_run` | 执行终端命令前 | `PreToolUse (run_command)` | 关闭 | `radar-ping`（声呐雷达） |
| `session_start` | 新对话开始 | `SessionStart` | 关闭 | `marimba-ding`（木琴叮当） |

> 提示：若你的权限策略设为每次执行命令都审批，可以开启 `command_run` 作为命令审批前提醒音。

---

## 16 款内置热门音效

| 音效 ID | 中文名 | 分类 | 简介 |
| :--- | :--- | :--- | :--- |
| `crystal-chime` | 水晶风铃 | 极简果味 | 清透晶莹的现代风铃双和弦，适合任务完成 |
| `tri-tone` | 经典三全音 | 热门经典 | 致敬经典手机三全音的明亮三连跃升 |
| `bubble-pop` | 泡泡波普 | 热门社交 | 清脆灵动的气泡弹跳声，适合弹出提问选项 |
| `slack-knock` | 轻快敲击 | 办公效率 | 温暖木质三连轻敲，柔和不打扰 |
| `discord-ping` | 开黑叮咚 | 热门社交 | 清爽饱满的双音跃升提示，辨识度极高 |
| `wechat-drop` | 清脆水滴 | 热门社交 | 清亮通透的水滴落音与微弱余韵 |
| `coin-collect` | 复古金币 | 热门游戏 | 经典 8-bit 像素游戏吃金币双音 |
| `level-up` | 任务升级 | 热门游戏 | RPG 升级胜利短琶音，交付成就感拉满 |
| `zelda-chime` | 秘宝发现 | 热门游戏 | 奇幻钟琴四音上行短调，充满探索惊喜感 |
| `cyber-pulse` | 赛博脉冲 | 科技未来 | FM 合成器未来感科技确认双脉冲 |
| `lofi-chord` | Lo-Fi 电钢 | 氛围专注 | 温暖松弛的电钢琴 Maj7 分解和弦 |
| `zen-bowl` | 禅意颂钵 | 氛围专注 | 空灵治愈的颂钵泛音，久听不刺耳 |
| `marimba-ding` | 木琴叮当 | 办公效率 | 温和圆润的红木马林巴双音 |
| `mech-click` | 机械轴轻响 | 极客手感 | 清脆利落的 Hi-Fi 机械轴双段确认音 |
| `radar-ping` | 声呐雷达 | 审批警示 | 干净醒目的声呐探测波，适合命令/等待确认 |
| `soft-alert` | 柔和警示 | 错误提醒 | 低沉温和的双降音，用于错误与中断提醒 |

*(在 macOS 上还自动支持全部系统音效：`sys:Glass`、`sys:Ping`、`sys:Hero`、`sys:Pop`、`sys:Submarine`、`sys:Tink` 等。)*

---

## 使用方式

### 1. 在 Antigravity 对话中直接说（调用 `/chime-studio`）

- “查看当前 Chime Studio 提示音配置”
- “试听一下热门游戏分类的所有音效”
- “一键切换到复古游戏机主题并试听”
- “把弹出提问选项的提示音换成 `discord-ping`”
- “导入 `~/Desktop/my-alert.mp3` 作为任务完成提示音”
- “把提示音音量调到 60%，并开启终端命令前提醒”

### 2. 命令行管理（`scripts/chime.py`）

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

# 查看状态与当前配置
python3 "$CHIME" status

# 列出全部内置热门音效、自定义音效和系统音效
python3 "$CHIME" list

# 试听单个音效（支持 ID 或中文名）或按分类连续试听
python3 "$CHIME" preview level-up
python3 "$CHIME" preview 复古金币
python3 "$CHIME" preview-all --category 热门游戏

# 替换指定事件提示音（--test 立即试听）
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" set task_complete level-up --test

# 一键切换热门主题包
python3 "$CHIME" presets
python3 "$CHIME" preset retro-arcade --test

# 导入自定义音频并绑定到指定事件
python3 "$CHIME" import ~/Music/ding.mp3 --name my-ding --bind task_complete --test

# 调整全局音量或单事件音量（0-100 或 0.0-1.0）
python3 "$CHIME" volume 70
python3 "$CHIME" volume 45 --event command_run

# 开启 / 关闭事件，或全局静音 / 恢复
python3 "$CHIME" enable command_run
python3 "$CHIME" disable task_error
python3 "$CHIME" mute
python3 "$CHIME" unmute
```

---

## 跨平台播放支持

- **macOS**：原生 `afplay`（支持音量控制与全部常见音频格式）
- **Linux**：自动检测 `paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`
- **Windows**：自动调用 PowerShell `MediaPlayer` / `SoundPlayer`

---

## 卸载

```bash
# 仅卸载插件（保留自定义音效和个人配置）
bash uninstall.sh

# 彻底卸载并清除自定义音效与配置
bash uninstall.sh --purge
```

## License

[MIT](LICENSE)
