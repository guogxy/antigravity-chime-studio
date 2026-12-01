#!/usr/bin/env python3
"""Antigravity lifecycle hook entrypoint for Chime Studio.

Reads hook JSON payload from stdin, triggers non-blocking sound playback when
applicable, and always returns valid Antigravity hook JSON on stdout with exit 0.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from chime_core import (  # noqa: E402
    check_and_update_cooldown,
    effective_event_volume,
    load_config,
    play_audio_file,
    resolve_sound_spec,
)

ERROR_STOP_REASONS = {
    "ERROR",
    "MAX_INVOCATIONS",
    "MAX_FORCED_INVOCATIONS",
    "MAX_TOKEN_BUDGET_EXCEEDED",
}


def read_stdin_payload() -> Dict[str, Any]:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return {}
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def resolve_event_key(mode: str, payload: Dict[str, Any], cfg: Dict[str, Any]) -> Optional[str]:
    if mode == "stop":
        reason = str(payload.get("terminationReason", "")).upper()
        if reason == "USER_CANCELED" and cfg.get("ignoreUserCanceled", True):
            return None
        if reason in ERROR_STOP_REASONS or payload.get("error"):
            return "task_error"
        return "task_complete"
    if mode in ("ask_question", "command_run", "session_start"):
        return mode
    return None


def hook_response(mode: str) -> Dict[str, Any]:
    if mode == "stop":
        return {"decision": "stop"}
    if mode in ("ask_question", "command_run"):
        # "allow" delegates to Antigravity's default permission policy without bypassing approval.
        return {"decision": "allow"}
    return {}


def main() -> int:
    mode = sys.argv[1].strip() if len(sys.argv) > 1 else "stop"
    payload = read_stdin_payload()

    try:
        cfg = load_config()
        if cfg.get("enabled", True):
            event_key = resolve_event_key(mode, payload, cfg)
            if event_key:
                ev_cfg = cfg.get("events", {}).get(event_key, {})
                if ev_cfg.get("enabled", False):
                    sound_spec = ev_cfg.get("sound", "")
                    audio_path = resolve_sound_spec(sound_spec)
                    if audio_path and check_and_update_cooldown(int(cfg.get("cooldownMs", 300))):
                        vol = effective_event_volume(cfg, event_key)
                        play_audio_file(audio_path, volume=vol, blocking=False)
    except Exception:
        # Fail open: never block Antigravity's agent loop due to sound errors.
        pass

    sys.stdout.write(json.dumps(hook_response(mode)))
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
