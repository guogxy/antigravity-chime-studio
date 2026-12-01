#!/usr/bin/env python3
"""Core sound catalog, persistent config, presets, 9-language i18n, and playback engine."""

from __future__ import annotations

import copy
import json
import os
import platform
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from i18n import (
    SUPPORTED_LANGS,
    all_sound_aliases,
    event_label,
    normalize_lang_code,
    preset_info,
    resolve_lang,
    sound_info,
)

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SOUNDS_DIR = PLUGIN_ROOT / "assets" / "sounds"
MANIFEST_PATH = SOUNDS_DIR / "manifest.json"

SUPPORTED_AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".aiff", ".aif", ".aac", ".flac", ".ogg", ".caf"}

EVENT_META: Dict[str, Dict[str, str]] = {
    "ask_question": {
        "nameZh": "弹出提问选项",
        "nameEn": "Question Prompt",
        "hook": "PreToolUse (ask_question)",
        "description": "Agent 弹出选择题或向你请求确认选项时播放",
    },
    "task_complete": {
        "nameZh": "任务完成",
        "nameEn": "Task Complete",
        "hook": "Stop (normal)",
        "description": "Agent 本轮任务正常结束时播放",
    },
    "task_error": {
        "nameZh": "任务异常中断",
        "nameEn": "Task Error",
        "hook": "Stop (error/limit)",
        "description": "Agent 因报错、额度或步数上限终止时播放",
    },
    "command_run": {
        "nameZh": "终端命令前提示",
        "nameEn": "Before Shell Command",
        "hook": "PreToolUse (run_command)",
        "description": "准备执行终端命令前播放（适合审批模式当作审批提醒，默认关闭）",
    },
    "session_start": {
        "nameZh": "新对话开始",
        "nameEn": "Session Start",
        "hook": "SessionStart",
        "description": "新会话初始化时播放（默认关闭）",
    },
}

PRESETS: Dict[str, Dict[str, Any]] = {
    "apple-clean": {
        "nameZh": "果味极简（默认）",
        "description": "清透干脆的现代桌面风，日常写代码最耐听",
        "events": {
            "ask_question": "bubble-pop",
            "task_complete": "crystal-chime",
            "task_error": "soft-alert",
            "command_run": "radar-ping",
            "session_start": "marimba-ding",
        },
    },
    "retro-arcade": {
        "nameZh": "复古游戏机",
        "description": "8-bit 吃金币 + RPG 升级胜利琶音，完成任务成就感拉满",
        "events": {
            "ask_question": "coin-collect",
            "task_complete": "level-up",
            "task_error": "soft-alert",
            "command_run": "mech-click",
            "session_start": "zelda-chime",
        },
    },
    "social-hot": {
        "nameZh": "热门社交风",
        "description": "融合开黑叮咚、清脆水滴与轻快木琴敲击，辨识度拉满",
        "events": {
            "ask_question": "discord-ping",
            "task_complete": "wechat-drop",
            "task_error": "soft-alert",
            "command_run": "slack-knock",
            "session_start": "bubble-pop",
        },
    },
    "cyber-neon": {
        "nameZh": "赛博科技感",
        "description": "声呐雷达 + FM 赛博脉冲 + 机械轴确认，极客氛围",
        "events": {
            "ask_question": "radar-ping",
            "task_complete": "cyber-pulse",
            "task_error": "soft-alert",
            "command_run": "mech-click",
            "session_start": "tri-tone",
        },
    },
    "zen-focus": {
        "nameZh": "禅意专注",
        "description": "木琴轻敲 + 西藏颂钵 + Lo-Fi 电钢，安静不打扰心流",
        "events": {
            "ask_question": "marimba-ding",
            "task_complete": "zen-bowl",
            "task_error": "soft-alert",
            "command_run": "slack-knock",
            "session_start": "lofi-chord",
        },
    },
    "macos-native": {
        "nameZh": "macOS 系统原声",
        "description": "直接使用 macOS /System/Library/Sounds 原生系统音效",
        "events": {
            "ask_question": "sys:Ping",
            "task_complete": "sys:Glass",
            "task_error": "sys:Basso",
            "command_run": "sys:Tink",
            "session_start": "sys:Hero",
        },
    },
}

DEFAULT_CONFIG: Dict[str, Any] = {
    "version": 1,
    "enabled": True,
    "language": "auto",
    "volume": 0.8,
    "cooldownMs": 300,
    "ignoreUserCanceled": True,
    "activePreset": "apple-clean",
    "events": {
        "ask_question": {"enabled": True, "sound": "bubble-pop", "volume": None},
        "task_complete": {"enabled": True, "sound": "crystal-chime", "volume": None},
        "task_error": {"enabled": True, "sound": "soft-alert", "volume": None},
        "command_run": {"enabled": False, "sound": "radar-ping", "volume": None},
        "session_start": {"enabled": False, "sound": "marimba-ding", "volume": None},
    },
}


def resolve_data_dir() -> Path:
    explicit = os.environ.get("CHIME_STUDIO_DATA_DIR", "").strip()
    if explicit:
        return Path(explicit).expanduser()

    plugin_data = os.environ.get("PLUGIN_DATA", "").strip()
    if plugin_data:
        return Path(plugin_data).expanduser()

    dir_name = PLUGIN_ROOT.name
    if dir_name in ("antigravity-chime-studio", "chime-studio"):
        dir_name = "chime-studio"
    return Path.home() / ".gemini" / "antigravity" / "plugin_data" / dir_name


def get_fallback_data_dirs(primary: Path) -> List[Path]:
    candidates = [
        Path.home() / ".gemini" / "antigravity" / "plugin_data" / "chime-studio",
        Path.home() / ".gemini" / "antigravity" / "plugin_data" / PLUGIN_ROOT.name,
    ]
    out: List[Path] = []
    for c in candidates:
        if c != primary and c not in out:
            out.append(c)
    return out


def config_path(data_dir: Optional[Path] = None) -> Path:
    return (data_dir or resolve_data_dir()) / "config.json"


def custom_sounds_dir(data_dir: Optional[Path] = None) -> Path:
    return (data_dir or resolve_data_dir()) / "custom_sounds"


def _deep_merge_config(raw: Dict[str, Any]) -> Dict[str, Any]:
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    if not isinstance(raw, dict):
        return cfg
    for key in ("enabled", "language", "volume", "cooldownMs", "ignoreUserCanceled", "activePreset"):
        if key in raw:
            cfg[key] = raw[key]
    raw_lang = cfg.get("language")
    if raw_lang != "auto":
        norm = normalize_lang_code(str(raw_lang) if raw_lang else None)
        cfg["language"] = norm if norm else "auto"

    raw_events = raw.get("events")
    if isinstance(raw_events, dict):
        for ev_name, default_ev in cfg["events"].items():
            user_ev = raw_events.get(ev_name)
            if isinstance(user_ev, dict):
                merged = dict(default_ev)
                if "enabled" in user_ev:
                    merged["enabled"] = bool(user_ev["enabled"])
                if "sound" in user_ev and isinstance(user_ev["sound"], str):
                    merged["sound"] = user_ev["sound"]
                if "volume" in user_ev:
                    merged["volume"] = user_ev["volume"]
                cfg["events"][ev_name] = merged
    try:
        cfg["volume"] = max(0.0, min(1.0, float(cfg["volume"])))
    except (TypeError, ValueError):
        cfg["volume"] = 0.8
    try:
        cfg["cooldownMs"] = max(0, int(cfg["cooldownMs"]))
    except (TypeError, ValueError):
        cfg["cooldownMs"] = 300
    return cfg


def load_config(data_dir: Optional[Path] = None) -> Dict[str, Any]:
    primary = data_dir or resolve_data_dir()
    p = config_path(primary)
    if not p.exists():
        for fb in get_fallback_data_dirs(primary):
            fb_p = config_path(fb)
            if fb_p.exists():
                p = fb_p
                break
    if not p.exists():
        return copy.deepcopy(DEFAULT_CONFIG)
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        return _deep_merge_config(raw)
    except Exception:
        return copy.deepcopy(DEFAULT_CONFIG)


def save_config(cfg: Dict[str, Any], data_dir: Optional[Path] = None) -> Path:
    target_dir = data_dir or resolve_data_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    p = config_path(target_dir)
    normalized = _deep_merge_config(cfg)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(normalized, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, p)
    return p


def load_builtin_manifest() -> List[Dict[str, Any]]:
    if not MANIFEST_PATH.exists():
        return []
    try:
        data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        return list(data.get("sounds", []))
    except Exception:
        return []


def list_macos_system_sounds() -> List[Dict[str, Any]]:
    sys_dir = Path("/System/Library/Sounds")
    if not sys_dir.is_dir():
        return []
    items: List[Dict[str, Any]] = []
    for p in sorted(sys_dir.iterdir()):
        if p.is_file() and p.suffix.lower() in SUPPORTED_AUDIO_EXTS:
            items.append(
                {
                    "id": f"sys:{p.stem}",
                    "name": p.stem,
                    "path": str(p),
                    "source": "system",
                }
            )
    return items


def list_custom_sounds(data_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
    primary = data_dir or resolve_data_dir()
    dirs = [custom_sounds_dir(primary)] + [custom_sounds_dir(fb) for fb in get_fallback_data_dirs(primary)]
    seen: set = set()
    items: List[Dict[str, Any]] = []
    for cdir in dirs:
        if not cdir.is_dir():
            continue
        for p in sorted(cdir.iterdir()):
            if p.is_file() and p.suffix.lower() in SUPPORTED_AUDIO_EXTS and p.stem not in seen:
                seen.add(p.stem)
                items.append(
                    {
                        "id": f"custom:{p.stem}",
                        "name": p.stem,
                        "file": p.name,
                        "path": str(p),
                        "sizeKb": round(p.stat().st_size / 1024.0, 1),
                        "source": "custom",
                    }
                )
    return items


def sanitize_sound_slug(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_\-\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af\u0400-\u04ff]+", "-", name.strip()).strip("-")
    if not slug:
        slug = "custom-sound"
    return slug[:64]


def resolve_sound_spec(sound_spec: str, data_dir: Optional[Path] = None) -> Optional[Path]:
    """Resolve a sound ID, any 9-language alias, sys:<name>, custom:<name>, or file path."""
    if not sound_spec or not isinstance(sound_spec, str):
        return None
    spec = sound_spec.strip()
    if not spec:
        return None

    if spec.startswith("custom:"):
        target = spec[len("custom:") :].strip().lower()
        for item in list_custom_sounds(data_dir):
            if item["name"].lower() == target or item["file"].lower() == target:
                p = Path(item["path"])
                if p.is_file():
                    return p
        return None

    if spec.startswith("sys:"):
        target = spec[len("sys:") :].strip().lower()
        for item in list_macos_system_sounds():
            if item["name"].lower() == target:
                p = Path(item["path"])
                if p.is_file():
                    return p
        return None

    if "/" in spec or "\\" in spec or spec.startswith("~"):
        p = Path(spec).expanduser()
        if p.is_file() and p.suffix.lower() in SUPPORTED_AUDIO_EXTS:
            return p
        return None

    lowered = spec.lower()
    for entry in load_builtin_manifest():
        aliases = set(all_sound_aliases(entry["id"]))
        aliases.add(entry.get("nameZh", "").lower())
        aliases.add(entry.get("nameEn", "").lower())
        if lowered in aliases:
            p = SOUNDS_DIR / entry["file"]
            if p.is_file():
                return p

    direct_bundled = SOUNDS_DIR / f"{spec}.wav"
    if direct_bundled.is_file():
        return direct_bundled

    for item in list_custom_sounds(data_dir):
        if item["name"].lower() == lowered:
            return Path(item["path"])
    for item in list_macos_system_sounds():
        if item["name"].lower() == lowered:
            return Path(item["path"])

    return None


def canonicalize_sound_spec(sound_spec: str, data_dir: Optional[Path] = None) -> Optional[str]:
    spec = sound_spec.strip()
    if not spec:
        return None
    if spec.startswith("custom:") or spec.startswith("sys:"):
        return spec if resolve_sound_spec(spec, data_dir) else None
    if "/" in spec or "\\" in spec or spec.startswith("~"):
        p = resolve_sound_spec(spec, data_dir)
        return str(p.resolve()) if p else None

    lowered = spec.lower()
    for entry in load_builtin_manifest():
        aliases = set(all_sound_aliases(entry["id"]))
        aliases.add(entry.get("nameZh", "").lower())
        aliases.add(entry.get("nameEn", "").lower())
        if lowered in aliases:
            return str(entry["id"])
    for item in list_custom_sounds(data_dir):
        if item["name"].lower() == lowered:
            return str(item["id"])
    for item in list_macos_system_sounds():
        if item["name"].lower() == lowered:
            return str(item["id"])
    return None


def import_custom_sound(
    source_path: str,
    name: Optional[str] = None,
    data_dir: Optional[Path] = None,
) -> Tuple[str, Path]:
    src = Path(source_path).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Audio file not found: {src}")
    ext = src.suffix.lower()
    if ext not in SUPPORTED_AUDIO_EXTS:
        supported = ", ".join(sorted(SUPPORTED_AUDIO_EXTS))
        raise ValueError(f"Unsupported audio format '{ext}'. Supported: {supported}")

    slug = sanitize_sound_slug(name or src.stem)
    dest_dir = custom_sounds_dir(data_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    for existing in dest_dir.glob(f"{slug}.*"):
        if existing.is_file():
            existing.unlink()
    dest = dest_dir / f"{slug}{ext}"
    shutil.copy2(src, dest)
    return f"custom:{slug}", dest


def remove_custom_sound(name_or_id: str, data_dir: Optional[Path] = None) -> Path:
    target = name_or_id.strip()
    if target.startswith("custom:"):
        target = target[len("custom:") :]
    cdir = custom_sounds_dir(data_dir)
    if not cdir.is_dir():
        raise FileNotFoundError(f"Custom sound not found: {name_or_id}")
    for p in cdir.iterdir():
        if p.is_file() and (p.stem.lower() == target.lower() or p.name.lower() == target.lower()):
            p.unlink()
            return p
    raise FileNotFoundError(f"Custom sound not found: {name_or_id}")


def check_and_update_cooldown(cooldown_ms: int, data_dir: Optional[Path] = None) -> bool:
    if cooldown_ms <= 0:
        return True
    target_dir = data_dir or resolve_data_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    stamp_file = target_dir / ".last_play.json"
    now_ms = int(time.time() * 1000)
    try:
        if stamp_file.exists():
            prev = json.loads(stamp_file.read_text(encoding="utf-8"))
            if now_ms - int(prev.get("ts", 0)) < cooldown_ms:
                return False
    except Exception:
        pass
    try:
        stamp_file.write_text(json.dumps({"ts": now_ms}), encoding="utf-8")
    except Exception:
        pass
    return True


def build_playback_command(audio_path: Path, volume: float = 0.8) -> Optional[List[str]]:
    vol = max(0.0, min(1.0, float(volume)))
    system = platform.system().lower()
    path_str = str(audio_path)

    if system == "darwin":
        if shutil.which("afplay"):
            return ["afplay", "-v", f"{vol:.2f}", path_str]
    elif system == "linux":
        if shutil.which("paplay"):
            pa_vol = int(round(vol * 65536))
            return ["paplay", f"--volume={pa_vol}", path_str]
        if shutil.which("pw-play"):
            return ["pw-play", f"--volume={vol:.2f}", path_str]
        if shutil.which("ffplay"):
            ff_vol = int(round(vol * 100))
            return ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", "-volume", str(ff_vol), path_str]
        if shutil.which("mpv"):
            mpv_vol = int(round(vol * 100))
            return ["mpv", "--no-video", "--really-quiet", f"--volume={mpv_vol}", path_str]
        if audio_path.suffix.lower() == ".wav" and shutil.which("aplay"):
            return ["aplay", "-q", path_str]
    elif system == "windows":
        if shutil.which("powershell") or shutil.which("pwsh"):
            ps = shutil.which("pwsh") or shutil.which("powershell")
            escaped = path_str.replace("'", "''")
            if audio_path.suffix.lower() == ".wav":
                script = f"(New-Object Media.SoundPlayer '{escaped}').PlaySync()"
            else:
                script = (
                    "Add-Type -AssemblyName presentationCore;"
                    "$p = New-Object System.Windows.Media.MediaPlayer;"
                    f"$p.Open([Uri]'{escaped}');"
                    f"$p.Volume = {vol:.2f};"
                    "$p.Play();"
                    "Start-Sleep -Milliseconds 1500"
                )
            return [ps, "-NoProfile", "-NonInteractive", "-Command", script]
    return None


def play_audio_file(audio_path: Path, volume: float = 0.8, blocking: bool = False) -> bool:
    if not audio_path or not audio_path.is_file():
        return False
    if os.environ.get("CHIME_STUDIO_DRY_RUN") == "1":
        return True

    cmd = build_playback_command(audio_path, volume=volume)
    if not cmd:
        return False
    try:
        if blocking:
            res = subprocess.run(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            return res.returncode == 0
        kwargs: Dict[str, Any] = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
        }
        if platform.system().lower() != "windows":
            kwargs["start_new_session"] = True
        subprocess.Popen(cmd, **kwargs)
        return True
    except Exception:
        return False


def effective_event_volume(cfg: Dict[str, Any], event_name: str) -> float:
    ev = cfg.get("events", {}).get(event_name, {})
    ev_vol = ev.get("volume")
    if ev_vol is not None:
        try:
            return max(0.0, min(1.0, float(ev_vol)))
        except (TypeError, ValueError):
            pass
    return max(0.0, min(1.0, float(cfg.get("volume", 0.8))))


__all__ = [
    "DEFAULT_CONFIG",
    "EVENT_META",
    "MANIFEST_PATH",
    "PLUGIN_ROOT",
    "PRESETS",
    "SOUNDS_DIR",
    "SUPPORTED_AUDIO_EXTS",
    "SUPPORTED_LANGS",
    "build_playback_command",
    "canonicalize_sound_spec",
    "check_and_update_cooldown",
    "config_path",
    "custom_sounds_dir",
    "effective_event_volume",
    "event_label",
    "import_custom_sound",
    "list_custom_sounds",
    "list_macos_system_sounds",
    "load_builtin_manifest",
    "load_config",
    "play_audio_file",
    "preset_info",
    "remove_custom_sound",
    "resolve_data_dir",
    "resolve_lang",
    "resolve_sound_spec",
    "save_config",
    "sound_info",
]
