#!/usr/bin/env python3
"""Multilingual CLI manager for Chime Studio (zh/en/fr/it/es/de/ru/ja/ko)."""

from __future__ import annotations

import argparse
import copy
import json
import sys
import time
from typing import List, Optional

from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from chime_core import (  # noqa: E402
    DEFAULT_CONFIG,
    EVENT_META,
    PRESETS,
    canonicalize_sound_spec,
    config_path,
    effective_event_volume,
    import_custom_sound,
    list_custom_sounds,
    list_macos_system_sounds,
    load_builtin_manifest,
    load_config,
    play_audio_file,
    remove_custom_sound,
    resolve_data_dir,
    resolve_sound_spec,
    save_config,
)
from i18n import (  # noqa: E402
    LANG_LABELS,
    SUPPORTED_LANGS,
    event_label,
    normalize_lang_code,
    preset_info,
    resolve_lang,
    sound_info,
    tr,
)


def active_lang(args: argparse.Namespace, cfg: dict) -> str:
    return resolve_lang(getattr(args, "lang", None), cfg.get("language"))


def cmd_status(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    if args.json:
        out = {
            "language": lang,
            "dataDir": str(resolve_data_dir()),
            "configPath": str(config_path()),
            "config": cfg,
            "customSoundsCount": len(list_custom_sounds()),
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    state = tr(lang, "state_on") if cfg.get("enabled", True) else tr(lang, "state_muted")
    vol_pct = int(round(float(cfg.get("volume", 0.8)) * 100))
    preset = cfg.get("activePreset") or tr(lang, "custom_preset")
    print(tr(lang, "status_header", state=state))
    print(
        tr(
            lang,
            "status_meta",
            vol=vol_pct,
            cd=cfg.get("cooldownMs", 300),
            preset=preset,
            lang=f"{LANG_LABELS.get(lang, lang)} ({lang})",
        )
    )
    print(tr(lang, "data_dir", path=resolve_data_dir()))
    print(f"\n{tr(lang, 'events_title')}")
    for ev_key in EVENT_META:
        ev = cfg["events"][ev_key]
        flag = "ON " if ev.get("enabled") else "OFF"
        snd = ev.get("sound", "")
        resolved = resolve_sound_spec(snd)
        ok = "✓" if resolved else tr(lang, "missing_file")
        ev_vol = ev.get("volume")
        vol_str = f"{int(round(ev_vol * 100))}%" if ev_vol is not None else f"{vol_pct}%({tr(lang, 'global_tag')})"
        print(f"  [{flag}] {ev_key:14s} ({event_label(ev_key, lang)}) -> {snd:20s} {tr(lang, 'vol_label')}:{vol_str} {ok}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    builtin = load_builtin_manifest()
    custom = list_custom_sounds()
    system = list_macos_system_sounds()

    localized_builtin = []
    for s in builtin:
        name, cat, desc = sound_info(s["id"], lang)
        localized_builtin.append({**s, "localizedName": name, "localizedCategory": cat, "localizedDescription": desc})

    if args.json:
        print(
            json.dumps(
                {"language": lang, "builtin": localized_builtin, "custom": custom, "system": system},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    print(tr(lang, "builtin_title", count=len(localized_builtin)))
    for s in localized_builtin:
        print(
            f"  {s['id']:15s} | {s['localizedName']} | [{s['localizedCategory']}] {s['localizedDescription']} ({s['durationSec']:.2f}s)"
        )

    print(f"\n{tr(lang, 'custom_title', count=len(custom))}")
    if not custom:
        print(tr(lang, "no_custom"))
    else:
        for c in custom:
            print(f"  {c['id']:22s} | {c['file']} ({c['sizeKb']:.1f} KB)")

    if system:
        print(f"\n{tr(lang, 'system_title', count=len(system))}")
        print(f"  {', '.join(s['id'] for s in system)}")
    return 0


def cmd_presets(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    if args.json:
        out = {}
        for pid, p in PRESETS.items():
            pname, pdesc = preset_info(pid, lang)
            out[pid] = {**p, "localizedName": pname, "localizedDescription": pdesc}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    print(tr(lang, "presets_title"))
    for pid, p in PRESETS.items():
        pname, pdesc = preset_info(pid, lang)
        ev = p["events"]
        print(f"  {pid:14s} | {pname} — {pdesc}")
        print(
            "                   "
            + tr(
                lang,
                "preset_line",
                ask=ev["ask_question"],
                done=ev["task_complete"],
                err=ev["task_error"],
                cmd=ev["command_run"],
            )
        )
    return 0


def cmd_preview(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    vol = args.volume if args.volume is not None else float(cfg.get("volume", 0.8))

    if args.target in EVENT_META:
        sound_spec = cfg["events"][args.target]["sound"]
        vol = args.volume if args.volume is not None else effective_event_volume(cfg, args.target)
    else:
        sound_spec = args.target

    audio = resolve_sound_spec(sound_spec)
    if not audio:
        print(tr(lang, "err_not_found", target=sound_spec), file=sys.stderr)
        return 1
    print(tr(lang, "previewing", spec=sound_spec, file=audio.name, vol=int(round(vol * 100))))
    if not play_audio_file(audio, volume=vol, blocking=True):
        print(tr(lang, "err_play_failed"), file=sys.stderr)
        return 1
    return 0


def cmd_preview_all(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    vol = args.volume if args.volume is not None else float(cfg.get("volume", 0.8))
    builtin = load_builtin_manifest()
    category = (args.category or "").strip().lower()
    targets = []
    for s in builtin:
        name, cat, _ = sound_info(s["id"], lang)
        if not category or category in cat.lower() or category in s.get("category", "").lower():
            targets.append((s, name, cat))
    if not targets:
        print(tr(lang, "err_no_cat", cat=args.category), file=sys.stderr)
        return 1
    for idx, (s, name, cat) in enumerate(targets, 1):
        audio = resolve_sound_spec(s["id"])
        print(f"[{idx}/{len(targets)}] {s['id']} ({name} · {cat})")
        if audio:
            play_audio_file(audio, volume=vol, blocking=True)
            time.sleep(0.25)
    return 0


def _resolve_event_targets(raw: str) -> Optional[List[str]]:
    if raw.strip().lower() == "all":
        return list(EVENT_META.keys())
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    if not parts or any(p not in EVENT_META for p in parts):
        return None
    return parts


def cmd_set(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    targets = _resolve_event_targets(args.event)
    if not targets:
        print(tr(lang, "err_unknown_event", event=args.event, choices="all, " + ", ".join(EVENT_META.keys())), file=sys.stderr)
        return 1
    canonical = canonicalize_sound_spec(args.sound)
    if not canonical:
        print(tr(lang, "err_unresolved", sound=args.sound), file=sys.stderr)
        return 1
    for ev in targets:
        cfg["events"][ev]["sound"] = canonical
        if args.enable:
            cfg["events"][ev]["enabled"] = True
    cfg["activePreset"] = None
    save_config(cfg)
    for ev in targets:
        print(tr(lang, "set_done", event_name=event_label(ev, lang), event=ev, sound=canonical))
    if args.test:
        audio = resolve_sound_spec(canonical)
        if audio:
            play_audio_file(audio, volume=effective_event_volume(cfg, targets[0]), blocking=True)
    return 0


def cmd_toggle_event(args: argparse.Namespace, enabled: bool) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    if args.event not in EVENT_META:
        print(tr(lang, "err_unknown_event", event=args.event, choices=", ".join(EVENT_META.keys())), file=sys.stderr)
        return 1
    cfg["events"][args.event]["enabled"] = enabled
    save_config(cfg)
    key = "toggle_on" if enabled else "toggle_off"
    print(tr(lang, key, event_name=event_label(args.event, lang), event=args.event))
    return 0


def cmd_volume(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    val = float(args.level)
    if val > 1.0:
        val = val / 100.0
    val = max(0.0, min(1.0, val))
    if args.event:
        if args.event not in EVENT_META:
            print(tr(lang, "err_unknown_event", event=args.event, choices=", ".join(EVENT_META.keys())), file=sys.stderr)
            return 1
        cfg["events"][args.event]["volume"] = round(val, 2)
        save_config(cfg)
        print(tr(lang, "vol_event_done", event_name=event_label(args.event, lang), vol=int(round(val * 100))))
    else:
        cfg["volume"] = round(val, 2)
        save_config(cfg)
        print(tr(lang, "vol_global_done", vol=int(round(val * 100))))
    return 0


def cmd_apply_preset(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    pid = args.preset.strip()
    if pid not in PRESETS:
        print(tr(lang, "err_unknown_preset", preset=pid, choices=", ".join(PRESETS.keys())), file=sys.stderr)
        return 1
    preset = PRESETS[pid]
    for ev_key, snd in preset["events"].items():
        if ev_key in cfg["events"]:
            cfg["events"][ev_key]["sound"] = snd
    cfg["activePreset"] = pid
    save_config(cfg)
    pname, _ = preset_info(pid, lang)
    print(tr(lang, "preset_done", preset_name=pname, preset=pid))
    if args.test:
        for ev_key in ("ask_question", "task_complete"):
            audio = resolve_sound_spec(cfg["events"][ev_key]["sound"])
            if audio:
                print(tr(lang, "preset_preview", event_name=event_label(ev_key, lang), sound=cfg["events"][ev_key]["sound"]))
                play_audio_file(audio, volume=effective_event_volume(cfg, ev_key), blocking=True)
                time.sleep(0.25)
    return 0


def cmd_import(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    try:
        sound_id, dest = import_custom_sound(args.file, name=args.name)
    except Exception as exc:
        print(f"[Error] {exc}", file=sys.stderr)
        return 1
    print(tr(lang, "import_done", sound_id=sound_id, dest=dest))
    if args.bind:
        targets = _resolve_event_targets(args.bind)
        if not targets:
            print(tr(lang, "err_unknown_event", event=args.bind, choices="all, " + ", ".join(EVENT_META.keys())), file=sys.stderr)
            return 1
        for ev in targets:
            cfg["events"][ev]["sound"] = sound_id
            if args.bind.strip().lower() != "all" or ev in ("ask_question", "task_complete", "task_error"):
                cfg["events"][ev]["enabled"] = True
        cfg["activePreset"] = None
        save_config(cfg)
        for ev in targets:
            print(tr(lang, "import_bound", event_name=event_label(ev, lang), event=ev))
    if args.test:
        play_audio_file(dest, volume=float(load_config().get("volume", 0.8)), blocking=True)
    return 0


def cmd_remove_custom(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    try:
        removed = remove_custom_sound(args.name)
    except Exception as exc:
        print(f"[Error] {exc}", file=sys.stderr)
        return 1
    print(tr(lang, "remove_done", file=removed.name))
    return 0


def cmd_mute(args: argparse.Namespace, enabled: bool) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    cfg["enabled"] = enabled
    save_config(cfg)
    print(tr(lang, "unmuted" if enabled else "muted"))
    return 0


def cmd_lang(args: argparse.Namespace) -> int:
    cfg = load_config()
    choice = args.code.strip().lower()
    if choice == "auto":
        cfg["language"] = "auto"
        save_config(cfg)
        effective = resolve_lang(None, "auto")
        print(tr(effective, "lang_auto_done", label=LANG_LABELS[effective], code=effective))
        return 0
    norm = normalize_lang_code(choice)
    if not norm:
        print(f"[Error] Unsupported language '{args.code}'. Supported: auto, {', '.join(SUPPORTED_LANGS)}", file=sys.stderr)
        return 1
    cfg["language"] = norm
    save_config(cfg)
    print(tr(norm, "lang_done", label=LANG_LABELS[norm], code=norm))
    return 0


def cmd_reset(args: argparse.Namespace) -> int:
    cfg = load_config()
    lang = active_lang(args, cfg)
    save_config(copy.deepcopy(DEFAULT_CONFIG))
    print(tr(lang, "reset_done"))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="chime.py",
        description="Chime Studio — Multilingual notification sound manager for Antigravity (zh/en/fr/it/es/de/ru/ja/ko)",
    )
    p.add_argument(
        "--lang",
        default=None,
        choices=list(SUPPORTED_LANGS),
        help="Override CLI display language (zh, en, fr, it, es, de, ru, ja, ko)",
    )
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("status", help="Show current sound configuration and status")
    sp.add_argument("--json", action="store_true", help="Output JSON")
    sp.set_defaults(func=cmd_status)

    sp = sub.add_parser("list", help="List built-in popular sounds, custom sounds, and system sounds")
    sp.add_argument("--json", action="store_true", help="Output JSON")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("presets", help="List one-click sound themes")
    sp.add_argument("--json", action="store_true", help="Output JSON")
    sp.set_defaults(func=cmd_presets)

    sp = sub.add_parser("preview", help="Preview a sound or an event's currently assigned sound")
    sp.add_argument("target", help="Sound ID, localized name, file path, or event name")
    sp.add_argument("--volume", type=float, default=None, help="Temporary preview volume (0.0-1.0)")
    sp.set_defaults(func=cmd_preview)

    sp = sub.add_parser("preview-all", help="Preview all built-in popular sounds sequentially")
    sp.add_argument("--category", default="", help="Filter by category")
    sp.add_argument("--volume", type=float, default=None, help="Preview volume (0.0-1.0)")
    sp.set_defaults(func=cmd_preview_all)

    sp = sub.add_parser("set", help="Replace the sound for an event (or 'all' / comma-separated list)")
    sp.add_argument("event", help="Event name, comma-separated events, or 'all'")
    sp.add_argument("sound", help="Sound ID, localized name, sys:<name>, custom:<name>, or local path")
    sp.add_argument("--enable", action="store_true", help="Also enable the event")
    sp.add_argument("--test", action="store_true", help="Play immediately after saving")
    sp.set_defaults(func=cmd_set)

    sp = sub.add_parser("enable", help="Enable sound for an event")
    sp.add_argument("event", choices=list(EVENT_META.keys()))
    sp.set_defaults(func=lambda a: cmd_toggle_event(a, True))

    sp = sub.add_parser("disable", help="Disable sound for an event")
    sp.add_argument("event", choices=list(EVENT_META.keys()))
    sp.set_defaults(func=lambda a: cmd_toggle_event(a, False))

    sp = sub.add_parser("volume", help="Set global or per-event volume (0-1 or 0-100)")
    sp.add_argument("level", type=float)
    sp.add_argument("--event", default=None, choices=list(EVENT_META.keys()))
    sp.set_defaults(func=cmd_volume)

    sp = sub.add_parser("preset", help="Apply a one-click sound theme")
    sp.add_argument("preset", choices=list(PRESETS.keys()))
    sp.add_argument("--test", action="store_true")
    sp.set_defaults(func=cmd_apply_preset)

    sp = sub.add_parser("import", help="Import a local custom audio file (.mp3/.wav/.m4a/.aiff, etc.)")
    sp.add_argument("file", help="Path to local audio file")
    sp.add_argument("--name", default=None, help="Custom sound name")
    sp.add_argument("--bind", default=None, help="Bind to an event, comma-separated events, or 'all'")
    sp.add_argument("--test", action="store_true", help="Preview after import")
    sp.set_defaults(func=cmd_import)

    sp = sub.add_parser("remove-custom", help="Delete an imported custom sound")
    sp.add_argument("name")
    sp.set_defaults(func=cmd_remove_custom)

    sp = sub.add_parser("lang", help="Set persistent UI language (zh, en, fr, it, es, de, ru, ja, ko, auto)")
    sp.add_argument("code", choices=["auto", *SUPPORTED_LANGS])
    sp.set_defaults(func=cmd_lang)

    sp = sub.add_parser("mute", help="Mute all Chime Studio notifications")
    sp.set_defaults(func=lambda a: cmd_mute(a, False))

    sp = sub.add_parser("unmute", help="Unmute Chime Studio notifications")
    sp.set_defaults(func=lambda a: cmd_mute(a, True))

    sp = sub.add_parser("reset", help="Reset configuration to defaults")
    sp.set_defaults(func=cmd_reset)

    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
