#!/usr/bin/env python3
"""Generate the curated popular built-in WAV sound pack for Chime Studio.

All sounds are 100% original, royalty-free procedural DSP synthesis using only
the Python standard library (44.1 kHz, 16-bit stereo PCM, loudness-normalized).
"""

from __future__ import annotations

import json
import math
import os
import random
import struct
import wave
from pathlib import Path
from typing import Callable, Dict, List, Tuple

SAMPLE_RATE = 44100
TWO_PI = 2.0 * math.pi


def clamp(v: float, lo: float = -1.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def soft_clip(x: float) -> float:
    return math.tanh(x * 1.15) / math.tanh(1.15)


def env_ad(t: float, attack: float, decay: float) -> float:
    if t < 0.0:
        return 0.0
    if attack > 0.0 and t < attack:
        # Smooth raised-cosine attack to avoid clicks
        return 0.5 * (1.0 - math.cos(math.pi * t / attack))
    return math.exp(-(t - attack) / max(decay, 1e-4))


def env_asr(t: float, attack: float, hold: float, release: float) -> float:
    if t < 0.0:
        return 0.0
    if t < attack:
        return 0.5 * (1.0 - math.cos(math.pi * t / max(attack, 1e-5)))
    if t < attack + hold:
        return 1.0
    rt = t - attack - hold
    if rt >= release:
        return 0.0
    return 0.5 * (1.0 + math.cos(math.pi * rt / max(release, 1e-5)))


def add_stereo_reverb(
    left: List[float],
    right: List[float],
    wet: float = 0.22,
    delays_ms: Tuple[float, ...] = (19.0, 31.0, 47.0, 67.0),
    decay: float = 0.38,
) -> Tuple[List[float], List[float]]:
    """Lightweight stereo multi-tap ambience for natural shimmer."""
    n = len(left)
    out_l = list(left)
    out_r = list(right)
    for idx, d_ms in enumerate(delays_ms):
        d = int(SAMPLE_RATE * d_ms / 1000.0)
        gain = wet * (decay ** idx)
        if d <= 0 or d >= n:
            continue
        # Alternate slightly across stereo field
        gl = gain * (1.05 if idx % 2 == 0 else 0.85)
        gr = gain * (0.85 if idx % 2 == 0 else 1.05)
        for i in range(d, n):
            out_l[i] += right[i - d] * gl
            out_r[i] += left[i - d] * gr
    return out_l, out_r


def normalize_stereo(
    left: List[float],
    right: List[float],
    target_peak: float = 0.72,
    fade_out_ms: float = 15.0,
) -> Tuple[List[float], List[float]]:
    n = len(left)
    fade_n = min(n, int(SAMPLE_RATE * fade_out_ms / 1000.0))
    for i in range(fade_n):
        f = 0.5 * (1.0 + math.cos(math.pi * i / max(fade_n, 1)))
        idx = n - fade_n + i
        left[idx] *= f
        right[idx] *= f

    peak = 1e-9
    for a, b in zip(left, right):
        m = max(abs(a), abs(b))
        if m > peak:
            peak = m
    scale = target_peak / peak
    out_l = [soft_clip(x * scale) for x in left]
    out_r = [soft_clip(x * scale) for x in right]
    return out_l, out_r


def write_stereo_wav(path: Path, left: List[float], right: List[float]) -> float:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = len(left)
    frames = bytearray(n * 4)
    for i in range(n):
        li = int(clamp(left[i]) * 32767.0)
        ri = int(clamp(right[i]) * 32767.0)
        struct.pack_into("<hh", frames, i * 4, li, ri)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(bytes(frames))
    return round(n / SAMPLE_RATE, 3)


def make_buffers(duration: float) -> Tuple[List[float], List[float]]:
    n = int(SAMPLE_RATE * duration)
    return [0.0] * n, [0.0] * n


def mix_bell_note(
    left: List[float],
    right: List[float],
    start: float,
    freq: float,
    amp: float,
    decay: float,
    partials: List[Tuple[float, float, float]],
    pan: float = 0.0,
    attack: float = 0.004,
) -> None:
    """Mix a harmonic bell/chime note into stereo buffers.
    partials: list of (freq_ratio, rel_amp, decay_scale)
    pan: -1.0 (left) to +1.0 (right)
    """
    n = len(left)
    i0 = int(start * SAMPLE_RATE)
    gl = amp * math.sqrt(0.5 * (1.0 - pan))
    gr = amp * math.sqrt(0.5 * (1.0 + pan))
    max_len = int((decay * 6.5 + attack) * SAMPLE_RATE)
    i1 = min(n, i0 + max_len)
    for i in range(i0, i1):
        t = (i - i0) / SAMPLE_RATE
        s = 0.0
        for ratio, ramp, dscale in partials:
            e = env_ad(t, attack, decay * dscale)
            if e > 1e-5:
                s += ramp * e * math.sin(TWO_PI * (freq * ratio) * t)
        left[i] += s * gl
        right[i] += s * gr


# ---------- 16 Popular Sound Generators ----------

def gen_crystal_chime() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.85)
    partials = [(1.0, 1.0, 1.0), (2.0, 0.35, 0.65), (3.0, 0.14, 0.42), (4.02, 0.06, 0.25)]
    # Crisp luminous major-9th two-step sparkle (C6 -> G6 + E6 shimmer)
    mix_bell_note(l, r, 0.00, 1046.50, 0.72, 0.22, partials, pan=-0.18)
    mix_bell_note(l, r, 0.09, 1318.51, 0.65, 0.26, partials, pan=0.12)
    mix_bell_note(l, r, 0.14, 1567.98, 0.85, 0.32, partials, pan=0.22)
    l, r = add_stereo_reverb(l, r, wet=0.26)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_tri_tone() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.72)
    # Iconic bright three-note ascending chime
    partials = [(1.0, 1.0, 1.0), (2.0, 0.30, 0.55), (2.99, 0.12, 0.30)]
    notes = [(0.00, 880.0, -0.15, 0.12), (0.11, 1174.66, 0.0, 0.12), (0.22, 1567.98, 0.15, 0.22)]
    for st, fq, pn, dc in notes:
        mix_bell_note(l, r, st, fq, 0.85, dc, partials, pan=pn, attack=0.003)
    l, r = add_stereo_reverb(l, r, wet=0.18)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_bubble_pop() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.36)
    n = len(l)
    # Clean upward pitch-swept bubble pop + tiny harmonic secondary pop
    phase1 = 0.0
    phase2 = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        # Primary bubble (0.0 -> 0.14s)
        s1 = 0.0
        if t < 0.16:
            f1 = 360.0 * (2.65 ** min(t / 0.075, 1.35))
            phase1 += TWO_PI * f1 / SAMPLE_RATE
            e1 = env_ad(t, 0.003, 0.032)
            s1 = e1 * (math.sin(phase1) + 0.18 * math.sin(2.0 * phase1))
        # Subtle sparkle pop (0.085s -> 0.28s)
        s2 = 0.0
        t2 = t - 0.085
        if 0.0 <= t2 < 0.22:
            f2 = 620.0 * (2.05 ** min(t2 / 0.065, 1.2))
            phase2 += TWO_PI * f2 / SAMPLE_RATE
            e2 = env_ad(t2, 0.003, 0.038)
            s2 = 0.72 * e2 * math.sin(phase2)
        l[i] = s1 * 0.95 + s2 * 0.82
        r[i] = s1 * 0.82 + s2 * 0.95
    l, r = add_stereo_reverb(l, r, wet=0.14)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_slack_knock() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.55)
    # Warm woody marimba/knock double-tap (friendly workspace notification)
    wood_partials = [(1.0, 1.0, 1.0), (2.76, 0.28, 0.35), (4.0, 0.14, 0.22)]
    mix_bell_note(l, r, 0.00, 523.25, 0.85, 0.085, wood_partials, pan=-0.16, attack=0.002)
    mix_bell_note(l, r, 0.105, 659.25, 0.90, 0.095, wood_partials, pan=0.04, attack=0.002)
    mix_bell_note(l, r, 0.21, 783.99, 0.95, 0.15, wood_partials, pan=0.18, attack=0.002)
    l, r = add_stereo_reverb(l, r, wet=0.16)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_discord_ping() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.48)
    # Crisp, friendly two-tone rounded square/sine hybrid (B5 -> E6)
    partials = [(1.0, 1.0, 1.0), (2.0, 0.24, 0.50), (3.0, 0.10, 0.28)]
    mix_bell_note(l, r, 0.00, 987.77, 0.80, 0.075, partials, pan=-0.12, attack=0.003)
    mix_bell_note(l, r, 0.085, 1318.51, 0.95, 0.17, partials, pan=0.14, attack=0.003)
    l, r = add_stereo_reverb(l, r, wet=0.15)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_wechat_drop() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.42)
    n = len(l)
    # Crisp water droplet upward sweep + crystalline overtone ping
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 780.0 + 1150.0 * (1.0 - math.exp(-t / 0.028))
        phase += TWO_PI * f / SAMPLE_RATE
        e = env_ad(t, 0.002, 0.068)
        s = e * (math.sin(phase) + 0.12 * math.sin(2.0 * phase))
        l[i] = s * 0.92
        r[i] = s * 0.96
    mix_bell_note(l, r, 0.03, 1975.53, 0.28, 0.12, [(1.0, 1.0, 1.0)], pan=0.15, attack=0.004)
    l, r = add_stereo_reverb(l, r, wet=0.20)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_coin_collect() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.52)
    n = len(l)
    # Classic retro arcade coin chime (B5 -> E6) with warm band-limited pulse
    def pulse_wave(freq: float, t: float) -> float:
        # 4 odd harmonics for clean chiptune bite without harsh aliasing
        return (
            math.sin(TWO_PI * freq * t)
            + 0.33 * math.sin(TWO_PI * 3.0 * freq * t)
            + 0.16 * math.sin(TWO_PI * 5.0 * freq * t)
            + 0.07 * math.sin(TWO_PI * 7.0 * freq * t)
        )

    for i in range(n):
        t = i / SAMPLE_RATE
        s = 0.0
        if t < 0.082:
            e = env_asr(t, 0.002, 0.068, 0.012)
            s += e * pulse_wave(987.77, t) * 0.72
        t2 = t - 0.078
        if t2 >= 0.0:
            e2 = env_ad(t2, 0.002, 0.16)
            s += e2 * pulse_wave(1318.51, t2) * 0.85
        l[i] = s * 0.96
        r[i] = s * 0.92
    l, r = add_stereo_reverb(l, r, wet=0.12)
    return normalize_stereo(l, r, target_peak=0.68)


def gen_level_up() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.78)
    # Uplifting retro-modern RPG victory arpeggio (C5 -> E5 -> G5 -> C6)
    partials = [(1.0, 1.0, 1.0), (2.0, 0.35, 0.6), (3.0, 0.18, 0.35), (5.0, 0.06, 0.2)]
    seq = [
        (0.00, 523.25, 0.10, -0.24, 0.75),
        (0.085, 659.25, 0.10, -0.08, 0.80),
        (0.17, 783.99, 0.12, 0.08, 0.85),
        (0.255, 1046.50, 0.26, 0.22, 0.98),
        (0.255, 1567.98, 0.24, -0.18, 0.35),
    ]
    for st, fq, dc, pn, am in seq:
        mix_bell_note(l, r, st, fq, am, dc, partials, pan=pn, attack=0.003)
    l, r = add_stereo_reverb(l, r, wet=0.20)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_zelda_chime() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.95)
    # Magical fantasy harp/celesta discovery shimmer (original 4-note lydian motif)
    partials = [(1.0, 1.0, 1.0), (2.0, 0.42, 0.7), (3.0, 0.16, 0.45), (4.0, 0.08, 0.3)]
    seq = [
        (0.00, 698.46, 0.15, -0.25, 0.72),  # F5
        (0.10, 783.99, 0.16, -0.08, 0.76),  # G5
        (0.20, 987.77, 0.18, 0.10, 0.82),   # B5 (Lydian lift)
        (0.31, 1396.91, 0.34, 0.24, 0.95),  # F6
        (0.31, 1046.50, 0.30, -0.18, 0.42), # C6 halo
    ]
    for st, fq, dc, pn, am in seq:
        mix_bell_note(l, r, st, fq, am, dc, partials, pan=pn, attack=0.004)
    l, r = add_stereo_reverb(l, r, wet=0.28)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_cyber_pulse() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.56)
    n = len(l)
    # Clean futuristic FM synth confirmation pulse
    for st, cf, mf, mod_idx, dur, pan in [
        (0.00, 440.0, 880.0, 2.2, 0.14, -0.2),
        (0.11, 659.25, 1318.5, 1.8, 0.30, 0.2),
    ]:
        i0 = int(st * SAMPLE_RATE)
        i1 = min(n, i0 + int((dur + 0.15) * SAMPLE_RATE))
        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        for i in range(i0, i1):
            t = (i - i0) / SAMPLE_RATE
            e = env_ad(t, 0.004, dur * 0.45)
            me = env_ad(t, 0.002, dur * 0.28)
            mod = mod_idx * me * math.sin(TWO_PI * mf * t)
            s = e * math.sin(TWO_PI * cf * t + mod)
            l[i] += s * gl * 0.78
            r[i] += s * gr * 0.78
    l, r = add_stereo_reverb(l, r, wet=0.22)
    return normalize_stereo(l, r, target_peak=0.70)


def gen_lofi_chord() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(1.05)
    n = len(l)
    # Warm Rhodes electric piano Fmaj7 rolled chord (F4, A4, C5, E5)
    notes = [
        (0.00, 349.23, -0.30, 0.65),
        (0.045, 440.00, -0.10, 0.68),
        (0.09, 523.25, 0.12, 0.72),
        (0.135, 659.25, 0.30, 0.78),
    ]
    for st, fq, pn, am in notes:
        i0 = int(st * SAMPLE_RATE)
        gl = am * math.sqrt(0.5 * (1.0 - pn))
        gr = am * math.sqrt(0.5 * (1.0 + pn))
        for i in range(i0, n):
            t = (i - i0) / SAMPLE_RATE
            e = env_ad(t, 0.008, 0.42)
            tine = env_ad(t, 0.002, 0.075) * 0.22 * math.sin(TWO_PI * (fq * 7.0) * t)
            trem = 1.0 + 0.06 * math.sin(TWO_PI * 4.5 * t)
            body = math.sin(TWO_PI * fq * t) + 0.25 * math.sin(TWO_PI * 2.0 * fq * t) * math.exp(-t * 4.0)
            s = (body * e + tine) * trem
            l[i] += s * gl
            r[i] += s * gr
    l, r = add_stereo_reverb(l, r, wet=0.24)
    return normalize_stereo(l, r, target_peak=0.70)


def gen_zen_bowl() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(1.25)
    n = len(l)
    # Tibetan singing bowl with gentle binaural beating and authentic overtones
    base = 396.0
    ratios = [(1.0, 1.0, 0.58), (2.756, 0.36, 0.38), (5.404, 0.12, 0.22)]
    for i in range(n):
        t = i / SAMPLE_RATE
        sl = 0.0
        sr = 0.0
        for ratio, ramp, dc in ratios:
            e = env_ad(t, 0.012, dc)
            f = base * ratio
            # Subtle 1.8 Hz stereo beat shimmer
            sl += ramp * e * math.sin(TWO_PI * f * t)
            sr += ramp * e * math.sin(TWO_PI * (f + 1.8) * t)
        l[i] = sl
        r[i] = sr
    l, r = add_stereo_reverb(l, r, wet=0.25)
    return normalize_stereo(l, r, target_peak=0.70)


def gen_marimba_ding() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.55)
    # Authentic rosewood marimba (1st + 4th harmonic tuning)
    partials = [(1.0, 1.0, 1.0), (4.0, 0.22, 0.28), (10.0, 0.05, 0.10)]
    mix_bell_note(l, r, 0.00, 880.00, 0.85, 0.11, partials, pan=-0.16, attack=0.002)
    mix_bell_note(l, r, 0.115, 1108.73, 0.95, 0.18, partials, pan=0.16, attack=0.002)
    l, r = add_stereo_reverb(l, r, wet=0.16)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_mech_click() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.24)
    n = len(l)
    rng = random.Random(42)
    # Tactile "thocky" mechanical switch double-click (downstroke + upstroke)
    for st, base_f, amp, pan in [
        (0.00, 1450.0, 0.95, -0.08),
        (0.062, 1850.0, 0.72, 0.10),
    ]:
        i0 = int(st * SAMPLE_RATE)
        i1 = min(n, i0 + int(0.055 * SAMPLE_RATE))
        gl = amp * math.sqrt(0.5 * (1.0 - pan))
        gr = amp * math.sqrt(0.5 * (1.0 + pan))
        for i in range(i0, i1):
            t = (i - i0) / SAMPLE_RATE
            click = env_ad(t, 0.0006, 0.0055) * (
                0.65 * math.sin(TWO_PI * base_f * t)
                + 0.35 * (rng.random() * 2.0 - 1.0)
            )
            thock = env_ad(t, 0.001, 0.015) * 0.55 * math.sin(TWO_PI * 240.0 * t)
            s = click + thock
            l[i] += s * gl
            r[i] += s * gr
    return normalize_stereo(l, r, target_peak=0.72, fade_out_ms=8.0)


def gen_radar_ping() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.82)
    # Clean submarine/sonar radar ping with gentle echo
    partials = [(1.0, 1.0, 1.0), (2.0, 0.12, 0.5)]
    mix_bell_note(l, r, 0.00, 1318.51, 0.90, 0.18, partials, pan=0.0, attack=0.005)
    mix_bell_note(l, r, 0.24, 1318.51, 0.34, 0.22, partials, pan=0.18, attack=0.008)
    l, r = add_stereo_reverb(l, r, wet=0.28)
    return normalize_stereo(l, r, target_peak=0.72)


def gen_soft_alert() -> Tuple[List[float], List[float]]:
    l, r = make_buffers(0.58)
    # Gentle, non-jarring descending minor third for errors/warnings (E5 -> C#5)
    partials = [(1.0, 1.0, 1.0), (2.0, 0.26, 0.45), (3.0, 0.08, 0.25)]
    mix_bell_note(l, r, 0.00, 659.25, 0.80, 0.11, partials, pan=-0.12, attack=0.004)
    mix_bell_note(l, r, 0.13, 493.88, 0.88, 0.20, partials, pan=0.12, attack=0.004)
    l, r = add_stereo_reverb(l, r, wet=0.16)
    return normalize_stereo(l, r, target_peak=0.70)


SOUND_CATALOG: List[Tuple[str, str, str, str, str, Callable[[], Tuple[List[float], List[float]]]]] = [
    ("crystal-chime", "水晶风铃", "Crystal Chime", "极简果味", "清透晶莹的现代风铃双和弦，适合任务完成", gen_crystal_chime),
    ("tri-tone", "经典三全音", "Tri-Tone", "热门经典", "致敬经典手机三全音的明亮三连跃升", gen_tri_tone),
    ("bubble-pop", "泡泡波普", "Bubble Pop", "热门社交", "清脆灵动的气泡弹跳声，适合弹出提问选项", gen_bubble_pop),
    ("slack-knock", "轻快敲击", "Workspace Knock", "办公效率", "温暖木质三连轻敲，柔和不打扰", gen_slack_knock),
    ("discord-ping", "开黑叮咚", "Chat Ping", "热门社交", "清爽饱满的双音跃升提示，辨识度极高", gen_discord_ping),
    ("wechat-drop", "清脆水滴", "Water Drop", "热门社交", "清亮通透的水滴落音与微弱余韵", gen_wechat_drop),
    ("coin-collect", "复古金币", "Retro Coin", "热门游戏", "经典 8-bit 像素游戏吃金币双音", gen_coin_collect),
    ("level-up", "任务升级", "Level Up", "热门游戏", "RPG 升级胜利短琶音，任务交付成就感拉满", gen_level_up),
    ("zelda-chime", "秘宝发现", "Secret Chime", "热门游戏", "奇幻钟琴四音上行短调，充满探索惊喜感", gen_zelda_chime),
    ("cyber-pulse", "赛博脉冲", "Cyber Pulse", "科技未来", "FM 合成器未来感科技确认双脉冲", gen_cyber_pulse),
    ("lofi-chord", "Lo-Fi 电钢", "Lo-Fi Rhodes", "氛围专注", "温暖松弛的电钢琴 Maj7 分解和弦", gen_lofi_chord),
    ("zen-bowl", "禅意颂钵", "Zen Bowl", "氛围专注", "空灵治愈的颂钵泛音，长时间写代码不刺耳", gen_zen_bowl),
    ("marimba-ding", "木琴叮当", "Marimba Ding", "办公效率", "温和圆润的红木马林巴双音", gen_marimba_ding),
    ("mech-click", "机械轴轻响", "Mech Click", "极客手感", "清脆利落的 Hi-Fi 机械轴双段确认音", gen_mech_click),
    ("radar-ping", "声呐雷达", "Radar Ping", "审批警示", "干净醒目的声呐探测波，适合命令/等待确认", gen_radar_ping),
    ("soft-alert", "柔和警示", "Soft Alert", "错误提醒", "低沉温和的双降音，用于错误与中断提醒", gen_soft_alert),
]


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "assets" / "sounds"
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest: List[Dict[str, object]] = []
    for sound_id, name_zh, name_en, category, desc, fn in SOUND_CATALOG:
        l, r = fn()
        wav_path = out_dir / f"{sound_id}.wav"
        dur = write_stereo_wav(wav_path, l, r)
        size_kb = round(wav_path.stat().st_size / 1024.0, 1)
        manifest.append(
            {
                "id": sound_id,
                "nameZh": name_zh,
                "nameEn": name_en,
                "category": category,
                "description": desc,
                "file": f"{sound_id}.wav",
                "durationSec": dur,
                "sizeKb": size_kb,
            }
        )
        print(f"  [OK] {sound_id:15s} ({name_zh}) -> {dur:.2f}s, {size_kb:.1f} KB")

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps({"version": 1, "sounds": manifest}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\nGenerated {len(manifest)} sounds into {out_dir}")


if __name__ == "__main__":
    main()
