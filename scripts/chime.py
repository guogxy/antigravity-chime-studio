#!/usr/bin/env python3
"""CLI manager for Chime Studio — preview, replace, customize, and toggle notification sounds."""

from __future__ import annotations

import argparse
import copy
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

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


def cmd_status(args: argparse.Namespace) -> int:
    cfg = load_config()
    if args.json:
        out = {
            "dataDir": str(resolve_data_dir()),
            "configPath": str(config_path()),
            "config": cfg,
            "customSoundsCount": len(list_custom_sounds()),
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    state = "开启 (ON)" if cfg.get("enabled", True) else "已静音 (MUTED)"
    vol_pct = int(round(float(cfg.get("volume", 0.8)) * 100))
    print(f"Chime Studio 状态: {state}")
    print(f"全局音量: {vol_pct}% | 防抖冷却: {cfg.get('cooldownMs', 300)}ms | 主题: {cfg.get('activePreset') or '自定义'}")
    print(f"数据目录: {resolve_data_dir()}")
    print("\n事件音效配置:")
    for ev_key, meta in EVENT_META.items():
        ev = cfg["events"][ev_key]
        flag = "ON " if ev.get("enabled") else "OFF"
        snd = ev.get("sound", "")
        resolved = resolve_sound_spec(snd)
        ok = "✓" if resolved else "✗(文件缺失)"
        ev_vol = ev.get("volume")
        vol_str = f"{int(round(ev_vol * 100))}%" if ev_vol is not None else f"{vol_pct}%(全局)"
        print(f"  [{flag}] {ev_key:14s} ({meta['nameZh']:7s}) -> {snd:20s} 音量:{vol_str:10s} {ok}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    builtin = load_builtin_manifest()
    custom = list_custom_sounds()
    system = list_macos_system_sounds()

    if args.json:
        print(json.dumps({"builtin": builtin, "custom": custom, "system": system}, ensure_ascii=False, indent=2))
        return 0

    print(f"=== 内置热门音效 ({len(builtin)} 款) ===")
    for s in builtin:
        print(f"  {s['id']:15s} | {s['nameZh']:6s} | [{s['category']}] {s['description']} ({s['durationSec']:.2f}s)")

    print(f"\n=== 用户自定义音效 ({len(custom)} 款) ===")
    if not custom:
        print("  (暂无，使用 `chime.py import <音频文件路径> --name <名称>` 导入)")
    else:
        for c in custom:
            print(f"  {c['id']:22s} | {c['file']} ({c['sizeKb']:.1f} KB)")

    if system:
        print(f"\n=== macOS 系统自带音效 ({len(system)} 款) ===")
        names = ", ".join(s["id"] for s in system)
        print(f"  {names}")
    return 0


def cmd_presets(args: argparse.Namespace) -> int:
    if args.json:
        print(json.dumps(PRESETS, ensure_ascii=False, indent=2))
        return 0
    print("=== 一键音效主题包 ===")
    for pid, p in PRESETS.items():
        ev = p["events"]
        print(f"  {pid:14s} | {p['nameZh']} — {p['description']}")
        print(f"                   提问={ev['ask_question']}, 完成={ev['task_complete']}, 报错={ev['task_error']}, 命令={ev['command_run']}")
    return 0


def cmd_preview(args: argparse.Namespace) -> int:
    cfg = load_config()
    vol = args.volume if args.volume is not None else float(cfg.get("volume", 0.8))

    if args.target in EVENT_META:
        sound_spec = cfg["events"][args.target]["sound"]
        vol = args.volume if args.volume is not None else effective_event_volume(cfg, args.target)
    else:
        sound_spec = args.target

    audio = resolve_sound_spec(sound_spec)
    if not audio:
        print(f"[错误] 找不到音效: {sound_spec}", file=sys.stderr)
        return 1
    print(f"正在试听: {sound_spec} ({audio.name}) | 音量 {int(round(vol * 100))}%")
    ok = play_audio_file(audio, volume=vol, blocking=True)
    if not ok:
        print("[错误] 播放失败，请检查系统音频播放器是否可用。", file=sys.stderr)
        return 1
    return 0


def cmd_preview_all(args: argparse.Namespace) -> int:
    cfg = load_config()
    vol = args.volume if args.volume is not None else float(cfg.get("volume", 0.8))
    builtin = load_builtin_manifest()
    category = (args.category or "").strip()
    targets = [s for s in builtin if not category or category in s["category"]]
    if not targets:
        print(f"[错误] 未找到分类包含 '{category}' 的音效。", file=sys.stderr)
        return 1
    for idx, s in enumerate(targets, 1):
        audio = resolve_sound_spec(s["id"])
        print(f"[{idx}/{len(targets)}] {s['id']} ({s['nameZh']} · {s['category']})")
        if audio:
            play_audio_file(audio, volume=vol, blocking=True)
            time.sleep(0.25)
    return 0


def cmd_set(args: argparse.Namespace) -> int:
    if args.event not in EVENT_META:
        print(f"[错误] 未知事件 '{args.event}'，可选: {', '.join(EVENT_META.keys())}", file=sys.stderr)
        return 1
    canonical = canonicalize_sound_spec(args.sound)
    if not canonical:
        print(f"[错误] 无法解析音效 '{args.sound}'，请先运行 `list` 查看可用音效或 `import` 导入音频。", file=sys.stderr)
        return 1
    cfg = load_config()
    cfg["events"][args.event]["sound"] = canonical
    if args.enable:
        cfg["events"][args.event]["enabled"] = True
    cfg["activePreset"] = None
    save_config(cfg)
    print(f"已将 [{EVENT_META[args.event]['nameZh']}] ({args.event}) 的提示音替换为: {canonical}")
    if args.test:
        audio = resolve_sound_spec(canonical)
        if audio:
            play_audio_file(audio, volume=effective_event_volume(cfg, args.event), blocking=True)
    return 0


def cmd_toggle_event(args: argparse.Namespace, enabled: bool) -> int:
    if args.event not in EVENT_META:
        print(f"[错误] 未知事件 '{args.event}'，可选: {', '.join(EVENT_META.keys())}", file=sys.stderr)
        return 1
    cfg = load_config()
    cfg["events"][args.event]["enabled"] = enabled
    save_config(cfg)
    action = "开启" if enabled else "关闭"
    print(f"已{action} [{EVENT_META[args.event]['nameZh']}] ({args.event}) 提示音")
    return 0


def cmd_volume(args: argparse.Namespace) -> int:
    val = float(args.level)
    if val > 1.0:
        val = val / 100.0
    val = max(0.0, min(1.0, val))
    cfg = load_config()
    if args.event:
        if args.event not in EVENT_META:
            print(f"[错误] 未知事件 '{args.event}'", file=sys.stderr)
            return 1
        cfg["events"][args.event]["volume"] = round(val, 2)
        save_config(cfg)
        print(f"已将 [{EVENT_META[args.event]['nameZh']}] 独立音量设为 {int(round(val * 100))}%")
    else:
        cfg["volume"] = round(val, 2)
        save_config(cfg)
        print(f"已将全局音量设为 {int(round(val * 100))}%")
    return 0


def cmd_apply_preset(args: argparse.Namespace) -> int:
    pid = args.preset.strip()
    if pid not in PRESETS:
        print(f"[错误] 未知主题 '{pid}'，可选: {', '.join(PRESETS.keys())}", file=sys.stderr)
        return 1
    preset = PRESETS[pid]
    cfg = load_config()
    for ev_key, snd in preset["events"].items():
        if ev_key in cfg["events"]:
            cfg["events"][ev_key]["sound"] = snd
    cfg["activePreset"] = pid
    save_config(cfg)
    print(f"已切换至音效主题 [{preset['nameZh']}] ({pid})")
    if args.test:
        for ev_key in ("ask_question", "task_complete"):
            audio = resolve_sound_spec(cfg["events"][ev_key]["sound"])
            if audio:
                print(f"  试听 {EVENT_META[ev_key]['nameZh']} -> {cfg['events'][ev_key]['sound']}")
                play_audio_file(audio, volume=effective_event_volume(cfg, ev_key), blocking=True)
                time.sleep(0.25)
    return 0


def cmd_import(args: argparse.Namespace) -> int:
    try:
        sound_id, dest = import_custom_sound(args.file, name=args.name)
    except Exception as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1
    print(f"已导入自定义音效: {sound_id} -> {dest}")
    if args.bind:
        if args.bind not in EVENT_META:
            print(f"[警告] 未知事件 '{args.bind}'，仅完成导入未绑定。", file=sys.stderr)
            return 1
        cfg = load_config()
        cfg["events"][args.bind]["sound"] = sound_id
        cfg["events"][args.bind]["enabled"] = True
        cfg["activePreset"] = None
        save_config(cfg)
        print(f"并已绑定到 [{EVENT_META[args.bind]['nameZh']}] ({args.bind})")
    if args.test:
        play_audio_file(dest, volume=float(load_config().get("volume", 0.8)), blocking=True)
    return 0


def cmd_remove_custom(args: argparse.Namespace) -> int:
    try:
        removed = remove_custom_sound(args.name)
    except Exception as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1
    print(f"已删除自定义音效: {removed.name}")
    return 0


def cmd_mute(enabled: bool) -> int:
    cfg = load_config()
    cfg["enabled"] = enabled
    save_config(cfg)
    print("已恢复提示音播报" if enabled else "已全局静音 Chime Studio")
    return 0


def cmd_reset(_args: argparse.Namespace) -> int:
    save_config(copy.deepcopy(DEFAULT_CONFIG))
    print("已重置 Chime Studio 配置为默认值（保留已导入的自定义音频文件）")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="chime.py",
        description="Chime Studio — Antigravity 热门提示音与自定义音效管理工具",
    )
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("status", help="查看当前事件音效与全局配置")
    sp.add_argument("--json", action="store_true", help="输出 JSON 格式")
    sp.set_defaults(func=cmd_status)

    sp = sub.add_parser("list", help="列出全部内置热门音效、自定义音效和系统音效")
    sp.add_argument("--json", action="store_true", help="输出 JSON 格式")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("presets", help="查看一键音效主题包")
    sp.add_argument("--json", action="store_true", help="输出 JSON 格式")
    sp.set_defaults(func=cmd_presets)

    sp = sub.add_parser("preview", help="试听指定音效或指定事件当前绑定的音效")
    sp.add_argument("target", help="音效 ID/中文名/路径，或事件名 (如 ask_question)")
    sp.add_argument("--volume", type=float, default=None, help="临时试听音量 (0.0-1.0)")
    sp.set_defaults(func=cmd_preview)

    sp = sub.add_parser("preview-all", help="依次试听内置热门音效")
    sp.add_argument("--category", default="", help="按分类筛选，例如: 热门游戏 / 热门社交 / 氛围专注")
    sp.add_argument("--volume", type=float, default=None, help="试听音量 (0.0-1.0)")
    sp.set_defaults(func=cmd_preview_all)

    sp = sub.add_parser("set", help="替换某个事件的提示音")
    sp.add_argument("event", choices=list(EVENT_META.keys()), help="事件名")
    sp.add_argument("sound", help="音效 ID、中文名、sys:<名称>、custom:<名称> 或本地音频路径")
    sp.add_argument("--enable", action="store_true", help="同时开启该事件")
    sp.add_argument("--test", action="store_true", help="设置后立即试听")
    sp.set_defaults(func=cmd_set)

    sp = sub.add_parser("enable", help="开启指定事件的提示音")
    sp.add_argument("event", choices=list(EVENT_META.keys()))
    sp.set_defaults(func=lambda a: cmd_toggle_event(a, True))

    sp = sub.add_parser("disable", help="关闭指定事件的提示音")
    sp.add_argument("event", choices=list(EVENT_META.keys()))
    sp.set_defaults(func=lambda a: cmd_toggle_event(a, False))

    sp = sub.add_parser("volume", help="设置全局音量或单事件音量 (支持 0-1 或 0-100)")
    sp.add_argument("level", type=float, help="音量值，例如 0.7 或 70")
    sp.add_argument("--event", default=None, choices=list(EVENT_META.keys()), help="仅调整单个事件音量")
    sp.set_defaults(func=cmd_volume)

    sp = sub.add_parser("preset", help="一键应用热门音效主题包")
    sp.add_argument("preset", choices=list(PRESETS.keys()), help="主题名称")
    sp.add_argument("--test", action="store_true", help="切换后试听提问音和完成音")
    sp.set_defaults(func=cmd_apply_preset)

    sp = sub.add_parser("import", help="导入本地自定义音频文件 (.mp3/.wav/.m4a/.aiff 等)")
    sp.add_argument("file", help="本地音频文件路径")
    sp.add_argument("--name", default=None, help="自定义音效名称（默认取文件名）")
    sp.add_argument("--bind", default=None, choices=list(EVENT_META.keys()), help="导入后直接绑定到指定事件并开启")
    sp.add_argument("--test", action="store_true", help="导入后立即试听")
    sp.set_defaults(func=cmd_import)

    sp = sub.add_parser("remove-custom", help="删除已导入的自定义音效")
    sp.add_argument("name", help="自定义音效名称或 custom:<名称>")
    sp.set_defaults(func=cmd_remove_custom)

    sp = sub.add_parser("mute", help="全局静音")
    sp.set_defaults(func=lambda _a: cmd_mute(False))

    sp = sub.add_parser("unmute", help="取消全局静音")
    sp.set_defaults(func=lambda _a: cmd_mute(True))

    sp = sub.add_parser("reset", help="重置为默认配置")
    sp.set_defaults(func=cmd_reset)

    return p


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
