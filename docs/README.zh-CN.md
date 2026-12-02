<p align="center">
  <img src="../assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Google Antigravity 热门提示音与自定义音效插件</strong>
</p>

<p align="center">
  <a href="../README.md">English</a> ·
  <strong>简体中文</strong> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=zh"><strong>🌐 交互式 9 语种官网 &amp; 在线音效试听板（一键无刷新切换语言）→</strong></a>
</p>

---

## 为什么做 Chime Studio？

平时用 Antigravity 跑任务时，切走看一眼别的东西、甚至人就在当前对话页盯着，结果 Agent 早就弹出提问选项卡住等你选、或者任务早跑完了，**却一声不响**——而且自带提示音还没法换自己喜欢的音效。

**Chime Studio** 是一款零依赖的 Antigravity 插件（同时支持 **Antigravity App**、**CLI** 与 **IDE**），彻底解决这个痛点：

- **真正靠谱的即时响铃**：通过生命周期 Hook 触发，**即使你正停留在当前对话页面、或未开启系统通知弹窗**，弹出提问选项、任务完成、报错中断时都会第一时间响铃。
- **内置 16 款热门音效**：全部 44.1 kHz 立体声无版权原创合成 WAV（仅 1.8 MB）——水晶风铃、经典三全音、泡泡波普、轻快敲击、开黑叮咚、清脆水滴、复古金币、RPG 任务升级、秘宝发现、赛博脉冲、Lo-Fi 电钢、禅意颂钵、木琴叮当、机械轴轻响、声呐雷达、柔和警示。
- **6 套一键主题包**：`apple-clean`（果味极简）、`retro-arcade`（复古游戏机）、`social-hot`（热门社交风）、`cyber-neon`（赛博科技感）、`zen-focus`（禅意专注）、`macos-native`（macOS 系统原声）。
- **完全自定义音效**：支持导入任意本地 `.mp3` / `.wav` / `.m4a` / `.aiff` / `.aac` / `.flac` / `.ogg` / `.caf` 音频，也支持调用全部 macOS 系统自带音效（`sys:Glass`、`sys:Ping` 等）。
- **内置 9 国语言**：文档与命令行工具原生支持中、英、法、意、西、德、俄、日、韩 9 种语言。
- **零依赖 & 零阻塞**：仅依赖 Python 3 标准库，后台异步播放、300ms 防抖冷却、手动取消任务自动静默，个人配置与自定义音频持久化存放在 `$PLUGIN_DATA`，插件升级不丢失。

---

## 快速下载与安装

### 方式一：一键脚本安装（推荐，macOS / Linux）

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### 方式二：通过 Antigravity CLI（`agy`）安装

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### 方式三：手动克隆到本地插件目录

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> 安装后 Antigravity 会自动发现并加载插件（可在 **Customizations → Plugins** 随时开关）。若之前在 `~/.gemini/config/hooks.json` 手动配过提示音 Hook，请移除旧项避免响两声。

---

## 支持的提醒事件

| 事件名 (`event`) | 说明 | 触发 Hook | 默认状态 | 默认音效 |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | 弹出提问选项 | `PreToolUse (ask_question)` | **开启** | `bubble-pop`（泡泡波普） |
| `task_complete` | 本轮任务正常完成 | `Stop`（自动忽略手动取消） | **开启** | `crystal-chime`（水晶风铃） |
| `task_error` | 任务报错 / 达上限中断 | `Stop`（错误或上限终止） | **开启** | `soft-alert`（柔和警示） |
| `command_run` | 执行终端命令前 | `PreToolUse (run_command)` | 关闭 | `radar-ping`（声呐雷达） |
| `session_start` | 新对话开始 | `SessionStart` | 关闭 | `marimba-ding`（木琴叮当） |

> 提示：若你的权限策略设为每次运行终端命令都需审批，可开启 `command_run` 作为命令审批前提醒音。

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
| `level-up` | 任务升级 | 热门游戏 | RPG 升级胜利短琶音，任务交付成就感拉满 |
| `zelda-chime` | 秘宝发现 | 热门游戏 | 奇幻钟琴四音上行短调，充满探索惊喜感 |
| `cyber-pulse` | 赛博脉冲 | 科技未来 | FM 合成器未来感科技确认双脉冲 |
| `lofi-chord` | Lo-Fi 电钢 | 氛围专注 | 温暖松弛的电钢琴 Maj7 分解和弦 |
| `zen-bowl` | 禅意颂钵 | 氛围专注 | 空灵治愈的颂钵泛音，久听不刺耳 |
| `marimba-ding` | 木琴叮当 | 办公效率 | 温和圆润的红木马林巴双音 |
| `mech-click` | 机械轴轻响 | 极客手感 | 清脆利落的 Hi-Fi 机械轴双段确认音 |
| `radar-ping` | 声呐雷达 | 审批警示 | 干净醒目的声呐探测波，适合命令/等待确认 |
| `soft-alert` | 柔和警示 | 错误提醒 | 低沉温和的双降音，用于错误与中断提醒 |

---

## 使用方式

### 1. 在 Antigravity 对话中直接说（`/chime-studio`）

- “查看当前 Chime Studio 提示音配置并试听热门游戏音效”
- “一键切换到复古游戏机主题并试听”
- “把弹出提问选项的提示音换成 `discord-ping`”
- “导入 `~/Desktop/my-alert.mp3` 作为任务完成提示音”
- “把音量调到 60%，并开启终端命令前提醒”

### 2. 命令行管理（`scripts/chime.py`）

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" status                                          # 查看状态与配置
python3 "$CHIME" list                                            # 列出全部内置/自定义/系统音效
python3 "$CHIME" preview 复古金币                                 # 试听音效（支持各语言名称或 ID）
python3 "$CHIME" preview-all --category 热门游戏                  # 按分类连续试听
python3 "$CHIME" set ask_question discord-ping --enable --test   # 替换指定事件提示音
python3 "$CHIME" set all crystal-chime --test                    # 一键替换全部事件通知音
python3 "$CHIME" preset retro-arcade --test                      # 一键切换主题包
python3 "$CHIME" import ~/Music/ding.mp3 --name ding --bind all --test  # 导入自定义音频并替换全部通知音
python3 "$CHIME" volume 70                                       # 全局音量 (0-100 或 0.0-1.0)
python3 "$CHIME" volume 45 --event command_run                   # 单事件独立音量
python3 "$CHIME" lang zh                                         # 切换语言 (zh/en/fr/it/es/de/ru/ja/ko/auto)
python3 "$CHIME" mute / unmute                                   # 全局静音 / 恢复
```

---

## 跨平台播放支持

- **macOS**：原生 `afplay`
- **Linux**：自动检测 `paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`
- **Windows**：PowerShell `MediaPlayer` / `SoundPlayer`

## 卸载

```bash
bash uninstall.sh          # 保留自定义音效与个人配置
bash uninstall.sh --purge  # 彻底清除全部插件及数据
```

## 开源协议

[MIT](../LICENSE)
