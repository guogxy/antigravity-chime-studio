<p align="center">
  <img src="../assets/logo.svg" alt="Chime Studio Logo" width="96" height="96" />
</p>

<h1 align="center">Chime Studio</h1>

<p align="center">
  <strong>Google Antigravity를 위한 인기 알림음 &amp; 커스텀 효과음 플러그인</strong>
</p>

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.ja.md">日本語</a> ·
  <strong>한국어</strong>
</p>

<p align="center">
  <a href="https://guogxy.github.io/antigravity-chime-studio/?lang=ko"><strong>🌐 9개 언어 즉시 전환 공식 웹사이트 &amp; 실시간 사운드보드 →</strong></a>
</p>

---

## 왜 Chime Studio인가요?

Antigravity에서 AI 에이전트를 돌려두고 잠깐 다른 탭을 보거나, 심지어 대화창을 띄워둔 상태에서도 질문 선택지가 떠서 기다리고 있거나 작업이 끝났는데 **소리가 전혀 나지 않아** 놓친 적 있으신가요? 게다가 기본 알림음은 원하는 소리로 바꿀 수도 없습니다.

**Chime Studio**는 외부 의존성 제로로 이 불편을 해결하는 Antigravity 플러그인입니다(**Antigravity App**, **CLI**, **IDE** 모두 지원):

- **대화창을 보고 있어도 확실하게 울림**: 라이프사이클 Hook으로 동작해 질문 프롬프트, 작업 완료, 오류 발생 시 놓치지 않고 바로 소리가 납니다.
- **인기 효과음 16종 기본 내장**: 저작권 걱정 없는 44.1kHz 스테레오 WAV(총 1.8MB) — 크리스탈 차임, 클래식 트라이톤, 버블 팝, 채팅 핑, 물방울 소리, 워크스페이스 노크, 8비트 레트로 코인, RPG 레벨 업, 비밀 발견, 사이버 펄스, Lo-Fi 로즈, 젠 싱잉볼, 마림바, 기계식 클릭, 레이더 핑, 소프트 알림.
- **원클릭 사운드 테마 6종**: `apple-clean`, `retro-arcade`, `social-hot`, `cyber-neon`, `zen-focus`, `macos-native`.
- **100% 사용자 지정 오디오**: 로컬 `.mp3`, `.wav`, `.m4a`, `.aiff`, `.aac`, `.flac`, `.ogg`, `.caf` 파일을 자유롭게 가져오거나 macOS 기본 시스템 사운드(`sys:Glass`, `sys:Ping` 등)를 바로 연결할 수 있습니다.
- **9개 언어 기본 지원**: 문서와 CLI 모두 한국어, 영어, 중국어, 프랑스어, 이탈리아어, 스페인어, 독일어, 러시아어, 일본어를 지원합니다.
- **의존성 제로 & 지연 제로**: Python 3 표준 라이브러리만 사용, 비동기 백그라운드 재생, 300ms 중복 방지 쿨다운, 수동 취소(`USER_CANCELED`) 시 무음 처리, 설정과 커스텀 오디오는 `$PLUGIN_DATA`에 안전하게 유지됩니다.

---

## 빠른 설치 및 다운로드

### 방법 1: 원라인 스크립트 설치 (추천 — macOS / Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/guogxy/antigravity-chime-studio/main/install.sh | bash
```

### 방법 2: Antigravity CLI (`agy`)로 설치

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git
agy plugin install ./antigravity-chime-studio
```

### 방법 3: 플러그인 폴더에 직접 클론

```bash
git clone https://github.com/guogxy/antigravity-chime-studio.git ~/.gemini/config/plugins/chime-studio
```

> 설치 후 Antigravity가 플러그인을 자동 인식합니다(**Customizations → Plugins**에서 언제든 켜고 끌 수 있습니다). 기존에 `~/.gemini/config/hooks.json`에 수동 알림음 Hook을 넣어두셨다면 중복 재생을 막기 위해 삭제해 주세요.

---

## 지원 이벤트

| 이벤트 (`event`) | 발생 시점 | Hook | 기본값 | 기본 효과음 |
| :--- | :--- | :--- | :---: | :--- |
| `ask_question` | 대화 중 질문 선택지 표시 | `PreToolUse (ask_question)` | **켜짐** | `bubble-pop` |
| `task_complete` | 작업 정상 완료 | `Stop` (`USER_CANCELED` 제외) | **켜짐** | `crystal-chime` |
| `task_error` | 오류 / 한도 도달로 중단 | `Stop` (오류 / 한도) | **켜짐** | `soft-alert` |
| `command_run` | 터미널 명령 실행 직전 | `PreToolUse (run_command)` | 꺼짐 | `radar-ping` |
| `session_start` | 새 세션 시작 | `SessionStart` | 꺼짐 | `marimba-ding` |

---

## 내장 인기 효과음 16종

`crystal-chime` · `tri-tone` · `bubble-pop` · `slack-knock` · `discord-ping` · `wechat-drop` · `coin-collect` · `level-up` · `zelda-chime` · `cyber-pulse` · `lofi-chord` · `zen-bowl` · `marimba-ding` · `mech-click` · `radar-ping` · `soft-alert`

---

## 사용 방법

### Antigravity 채팅에서 바로 설정 (`/chime-studio`)

에이전트에게 편하게 말하면 됩니다:
- *"retro-arcade 테마로 바꾸고 미리듣기 해줘"*
- *"질문 알림음을 discord-ping으로 바꿔줘"*
- *"~/Desktop/ding.mp3 가져와서 작업 완료 알림음으로 설정해줘"*

### 커맨드라인 (`scripts/chime.py`)

```bash
CHIME=~/.gemini/config/plugins/chime-studio/scripts/chime.py

python3 "$CHIME" --lang ko status
python3 "$CHIME" --lang ko list
python3 "$CHIME" preview level-up
python3 "$CHIME" set ask_question discord-ping --enable --test
python3 "$CHIME" preset retro-arcade --test
python3 "$CHIME" import ~/Music/sound.mp3 --name my-sound --bind task_complete --test
python3 "$CHIME" volume 70
python3 "$CHIME" lang ko
```

## 크로스 플랫폼 및 제거

- **macOS** (`afplay`), **Linux** (`paplay` / `pw-play` / `ffplay` / `mpv` / `aplay`), **Windows** (PowerShell `MediaPlayer`).
- 제거: `bash uninstall.sh` (사용자 지정 오디오까지 삭제하려면 `bash uninstall.sh --purge`).

## 라이선스

[MIT](../LICENSE)
