<p align="center">
  <img src="../assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Google Antigravity 向けの人気通知音＆カスタム効果音プラグイン</strong>
</p>

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <strong>日本語</strong> ·
  <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=ja"><strong>🌐 9言語ワンクリック切替公式サイト＆オンライン試聴ボード →</strong></a>
</p>

---

## なぜ Chime Studio なのか？

Antigravity でエージェントに作業を任せて別タブを見ていたり、会話画面を開いたまま少し目を離したりしている間に、質問カードで入力待ちになっていたりタスクが終わっていたりするのに**無音で気づかない**——しかも標準の通知音は好きな音に変えられない。

**Chime Studio** はその悩みを解決する、外部依存ゼロの Antigravity プラグインです（**Antigravity App** / **CLI** / **IDE** すべて対応）：

- **今の会話を開いていても確実に鳴る**：ライフサイクル Hook で動作するため、質問プロンプト表示・タスク完了・エラー停止の瞬間に確実に通知音が鳴ります。
- **16 種類の人気効果音を内蔵**：ロイヤリティフリーの 44.1kHz ステレオ WAV（合計 1.8 MB）——クリスタルチャイム、トライトーン、バブルポップ、チャットピング、ウォータードロップ、ワークスペースノック、8bit レトロコイン、RPG レベルアップ、シークレット発見、サイバーパルス、Lo-Fi エレピ、禅ボウル、マリンバ、メカニカルクリック、レーダーピング、ソフトアラート。
- **6 つのワンクリックテーマ**：`apple-clean`、`retro-arcade`、`social-hot`、`cyber-neon`、`zen-focus`、`macos-native`。
- **自由なカスタム音声インポート**：手元の `.mp3` / `.wav` / `.m4a` / `.aiff` / `.aac` / `.flac` / `.ogg` / `.caf` を自由に登録可能。macOS 標準システムサウンド（`sys:Glass`、`sys:Ping` など）もそのまま使えます。
- **9 言語ネイティブ対応**：ドキュメントも CLI も日本語・英語・中国語・フランス語・イタリア語・スペイン語・ドイツ語・ロシア語・韓国語に対応。
- **依存ゼロ＆遅延ゼロ**：Python 3 標準ライブラリのみ、非同期バックグラウンド再生、300ms クールダウン制御、手動キャンセル（`USER_CANCELED`）時は無音、設定とカスタム音声は `$PLUGIN_DATA` に永続保存。

---

## インストールとダウンロード

### 方法 1：ワンライナー導入（おすすめ・macOS / Linux）

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### 方法 2：Antigravity CLI（`agy`）から導入

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### 方法 3：プラグインフォルダへ直接クローン

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> インストール後、Antigravity が自動でプラグインを認識します（**Customizations → Plugins** でいつでもオン/オフ可能）。以前 `~/.gemini/config/hooks.json` に手動で通知音 Hook を入れていた場合は、二重再生を防ぐため削除してください。

---

## 対応イベント

| イベント (`event`) | トリガー | Hook | 初期設定 | デフォルト音 |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | 質問・選択肢カード表示時 | `PreToolUse (ask_question)` | **オン** | `bubble-pop` |
| `task_complete` | タスク正常完了時 | `Stop`（手動中断は除外） | **オン** | `crystal-chime` |
| `task_error` | エラー・上限到達時 | `Stop`（エラー / 上限） | **オン** | `soft-alert` |
| `command_run` | シェルコマンド実行前 | `PreToolUse (run_command)` | オフ | `radar-ping` |
| `session_start` | 新規セッション開始時 | `SessionStart` | オフ | `marimba-ding` |

---

## 内蔵 16 種類の人気サウンド

`crystal-chime` · `tri-tone` · `bubble-pop` · `slack-knock` · `discord-ping` · `wechat-drop` · `coin-collect` · `level-up` · `zelda-chime` · `cyber-pulse` · `lofi-chord` · `zen-bowl` · `marimba-ding` · `mech-click` · `radar-ping` · `soft-alert`

---

## 使い方

### Antigravity チャットからそのまま操作（`/chime-studio`）

エージェントに普通に話しかけるだけです：
- 「`retro-arcade` テーマに切り替えて試聴して」
- 「質問プロンプトの音を `discord-ping` に変えて」
- 「`~/Desktop/ding.mp3` をインポートして完了音に設定して」

### コマンドライン操作（`scripts/chime.py`）

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" --lang ja status
python3 "$CHIME" --lang ja list
python3 "$CHIME" preview level-up
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" preset retro-arcade --test
python3 "$CHIME" import ~/Music/chime.mp3 --name my-chime --bind task_complete --test
python3 "$CHIME" volume 70
python3 "$CHIME" lang ja
```

## 対応 OS とアンインストール

- **macOS**（`afplay`）、**Linux**（`paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`）、**Windows**（PowerShell `MediaPlayer`）。
- アンインストール：`bash uninstall.sh`（カスタム音声も削除する場合は `bash uninstall.sh --purge`）。

## ライセンス

[MIT](../LICENSE)
