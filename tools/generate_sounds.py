#!/usr/bin/env python3
"""Synthesize all 39 WAV sound effects for Arrow Shooter (44.1 kHz, 16-bit PCM).

Spatialized game sounds are strictly 1-channel mono so NVGT HRTF and 2D panning
work accurately. Ambience, fanfares, and UI confirmation stingers are stereo.
Looping sounds are generated cleanly with exact integer cycle counts or smooth
crossfaded loop boundaries so they loop without clicks.
"""

from __future__ import annotations

import datetime
import json
import math
import os
import random
import struct
import wave
from typing import Callable, List, Sequence, Tuple

SAMPLE_RATE = 44100
TWO_PI = 2.0 * math.pi

PROGRESS_PATH = "/home/josh/.local/state/sona/progress/arrow-shooter-sounds.json"


def save_progress(percent: int, step: str) -> None:
    """Write and flush a 10% progress checkpoint for sound synthesis."""
    os.makedirs(os.path.dirname(PROGRESS_PATH), exist_ok=True)
    filled = "#" * (percent // 10)
    empty = "-" * (10 - (percent // 10))
    print(f"[{filled}{empty}] {percent}% - {step}", flush=True)
    payload = {
        "job": "arrow-shooter-sounds",
        "percent": percent,
        "step": step,
        "timestamp": datetime.datetime.now().isoformat(),
    }
    with open(PROGRESS_PATH, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.flush()


def clamp_sample(val: float) -> int:
    """Convert normalized float [-1, 1] into signed 16-bit PCM integer."""
    if val > 0.98:
        val = 0.98
    elif val < -0.98:
        val = -0.98
    return int(round(val * 32767.0))


def write_wav_mono(path: str, samples: Sequence[float]) -> None:
    """Write 1-channel 16-bit PCM WAV file."""
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        data = struct.pack(f"<{len(samples)}h", *(clamp_sample(s) for s in samples))
        wf.writeframes(data)


def write_wav_stereo(path: str, left: Sequence[float], right: Sequence[float]) -> None:
    """Write 2-channel 16-bit PCM WAV file."""
    n = min(len(left), len(right))
    interleaved: List[int] = []
    for i in range(n):
        interleaved.append(clamp_sample(left[i]))
        interleaved.append(clamp_sample(right[i]))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        data = struct.pack(f"<{len(interleaved)}h", *interleaved)
        wf.writeframes(data)


def lowpass_inplace(samples: List[float], alpha: float) -> List[float]:
    """Simple single-pole low-pass filter."""
    y = 0.0
    for i, x in enumerate(samples):
        y = y + alpha * (x - y)
        samples[i] = y
    return samples


def highpass_inplace(samples: List[float], alpha: float) -> List[float]:
    """Simple single-pole high-pass filter."""
    y = 0.0
    prev_x = 0.0
    for i, x in enumerate(samples):
        y = alpha * (y + x - prev_x)
        prev_x = x
        samples[i] = y
    return samples


def make_seamless_loop(samples: List[float], fade_ms: float = 25.0) -> List[float]:
    """Crossfade end into start so a buffer loops without any click."""
    fade_n = min(int(SAMPLE_RATE * fade_ms / 1000.0), len(samples) // 4)
    if fade_n < 8:
        return samples
    out = list(samples)
    head = samples[:fade_n]
    tail = samples[-fade_n:]
    for i in range(fade_n):
        t = i / float(fade_n)
        # Equal-power crossfade near start, taper tail cleanly
        w_in = math.sin(t * math.pi * 0.5)
        w_out = math.cos(t * math.pi * 0.5)
        out[i] = head[i] * w_in + tail[i] * w_out
    return out[:-fade_n]


def fade_edges(samples: List[float], fade_in_ms: float = 3.0, fade_out_ms: float = 12.0) -> List[float]:
    """Apply short click-free fade-in and fade-out to one-shot sound."""
    n = len(samples)
    fi = min(int(SAMPLE_RATE * fade_in_ms / 1000.0), n // 3)
    fo = min(int(SAMPLE_RATE * fade_out_ms / 1000.0), n // 2)
    out = list(samples)
    for i in range(fi):
        out[i] *= i / float(max(1, fi))
    for i in range(fo):
        out[n - 1 - i] *= i / float(max(1, fo))
    return out


def gen_step(variant: int) -> List[float]:
    """Crisp outdoor grass/dirt footstep (mono ~0.09s)."""
    rng = random.Random(100 + variant)
    dur = 0.092
    n = int(SAMPLE_RATE * dur)
    base_freq = [135.0, 148.0, 126.0][variant - 1]
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.28)
    highpass_inplace(noise, 0.88)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env_thump = math.exp(-t * 48.0)
        env_crunch = math.exp(-t * 32.0) * (0.6 + 0.4 * math.sin(TWO_PI * 26.0 * t))
        thump = math.sin(TWO_PI * (base_freq * math.exp(-t * 14.0)) * t) * env_thump * 0.45
        crunch = noise[i] * env_crunch * 0.55
        out.append(thump + crunch)
    return fade_edges(out, 2.0, 14.0)


def gen_turn() -> List[float]:
    """Soft leather/bow swivel click (mono ~0.07s)."""
    rng = random.Random(201)
    n = int(SAMPLE_RATE * 0.07)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.22)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        tone = math.sin(TWO_PI * (420.0 + 180.0 * math.exp(-t * 60.0)) * t) * math.exp(-t * 65.0)
        brush = noise[i] * math.exp(-t * 45.0)
        out.append(0.32 * tone + 0.28 * brush)
    return fade_edges(out, 2.0, 12.0)


def gen_wall() -> List[float]:
    """Wooden garden fence bump thud (mono ~0.12s)."""
    rng = random.Random(202)
    n = int(SAMPLE_RATE * 0.12)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.15)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        body = math.sin(TWO_PI * (110.0 * math.exp(-t * 10.0)) * t) * math.exp(-t * 28.0)
        knock = math.sin(TWO_PI * 225.0 * t) * math.exp(-t * 46.0) * 0.4
        out.append(0.65 * body + 0.25 * knock + 0.25 * noise[i] * math.exp(-t * 35.0))
    return fade_edges(out, 2.0, 18.0)


def gen_bow_shoot() -> List[float]:
    """Crisp, punchy high-power bowstring release snap (mono ~0.10s)."""
    rng = random.Random(203)
    n = int(SAMPLE_RATE * 0.10)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    highpass_inplace(noise, 0.85)
    lowpass_inplace(noise, 0.52)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        f = 280.0 + 190.0 * math.exp(-t * 48.0)
        twang = (
            math.sin(TWO_PI * f * t)
            + 0.50 * math.sin(TWO_PI * f * 2.0 * t)
            + 0.24 * math.sin(TWO_PI * f * 3.0 * t)
        ) * math.exp(-t * 32.0)
        punch = math.sin(TWO_PI * (150.0 * math.exp(-t * 35.0) + 70.0) * t) * math.exp(-t * 44.0)
        snap = noise[i] * math.exp(-t * 82.0)
        out.append(0.38 * twang + 0.25 * punch + 0.52 * snap)
    return fade_edges(out, 1.0, 14.0)


def gen_bomb_shoot() -> List[float]:
    """Heavy arrow bomb launch thump + rising fuse hiss (mono ~0.24s)."""
    rng = random.Random(207)
    n = int(SAMPLE_RATE * 0.24)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    highpass_inplace(noise, 0.82)
    lowpass_inplace(noise, 0.45)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        f_thump = 165.0 * math.exp(-t * 14.0) + 58.0
        thump = math.sin(TWO_PI * f_thump * t) * math.exp(-t * 16.0)
        snap = math.sin(TWO_PI * 340.0 * t) * math.exp(-t * 38.0) * 0.35
        fuse = noise[i] * (0.25 + 0.75 * min(1.0, t / 0.12)) * math.exp(-max(0.0, t - 0.10) * 10.0)
        out.append(0.55 * thump + snap + 0.38 * fuse)
    return fade_edges(out, 1.5, 24.0)


def gen_bomb_fly() -> List[float]:
    """Sizzling fuse crackle + deeper whistle swoosh (mono ~0.35s seamless loop)."""
    rng = random.Random(208)
    n = int(SAMPLE_RATE * 0.38)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    highpass_inplace(noise, 0.86)
    lowpass_inplace(noise, 0.48)
    crackle_rng = random.Random(209)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        whistle = math.sin(TWO_PI * 620.0 * t) * 0.18 + math.sin(TWO_PI * 930.0 * t) * 0.08
        mod = 0.72 + 0.28 * math.sin(TWO_PI * 15.0 * t)
        spark = 1.0 if crackle_rng.random() < 0.015 else 0.0
        sizzle = noise[i] * 0.48 + spark * crackle_rng.uniform(-0.35, 0.35)
        out.append((sizzle + whistle) * mod)
    return make_seamless_loop(out, fade_ms=30.0)


def gen_bomb_explode() -> List[float]:
    """Deep booming sub-bass drop + explosion roar + crisp blast transient (mono ~0.55s)."""
    rng = random.Random(210)
    n = int(SAMPLE_RATE * 0.55)
    roar_noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(roar_noise, 0.22)
    blast_noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(blast_noise, 0.60)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        f_sub = 32.0 + 78.0 * math.exp(-t * 10.0)
        boom = math.sin(TWO_PI * f_sub * t) * math.exp(-t * 5.8)
        transient = blast_noise[i] * math.exp(-t * 42.0) * 0.65
        roar = roar_noise[i] * math.exp(-t * 6.5) * (0.75 + 0.25 * math.sin(TWO_PI * 24.0 * t))
        out.append(0.58 * boom + transient + 0.55 * roar)
    return fade_edges(out, 1.0, 45.0)


def gen_boost_get() -> Tuple[List[float], List[float]]:
    """Exhilarating ascending power chord shimmer (stereo ~0.55s)."""
    n = int(SAMPLE_RATE * 0.55)
    left = [0.0] * n
    right = [0.0] * n
    notes = [
        (0.00, 523.25),   # C5
        (0.06, 659.25),   # E5
        (0.12, 783.99),   # G5
        (0.18, 1046.50),  # C6
        (0.24, 1318.51),  # E6
    ]
    for idx, (st, freq) in enumerate(notes):
        s_idx = int(st * SAMPLE_RATE)
        pan = idx / float(len(notes) - 1)
        l_gain = 0.85 - 0.35 * pan
        r_gain = 0.50 + 0.35 * pan
        for i in range(s_idx, n):
            dt = (i - s_idx) / SAMPLE_RATE
            env = math.exp(-dt * 7.5) * (1.0 - math.exp(-dt * 220.0))
            shimmer = 1.0 + 0.12 * math.sin(TWO_PI * 18.0 * dt)
            sig = (math.sin(TWO_PI * freq * dt) + 0.32 * math.sin(TWO_PI * freq * 2.0 * dt)) * env * shimmer * 0.28
            left[i] += sig * l_gain
            right[i] += sig * r_gain
    return fade_edges(left, 2.0, 45.0), fade_edges(right, 2.0, 45.0)


def gen_bomb_empty() -> List[float]:
    """Two quick dry low metallic clicks for empty bomb quiver (mono ~0.12s)."""
    n = int(SAMPLE_RATE * 0.12)
    out = [0.0] * n
    for st in (0.005, 0.055):
        s_idx = int(st * SAMPLE_RATE)
        clen = int(0.035 * SAMPLE_RATE)
        for j in range(clen):
            if s_idx + j >= n:
                break
            dt = j / SAMPLE_RATE
            env = math.exp(-dt * 95.0)
            sig = math.sin(TWO_PI * 240.0 * dt) * 0.6 + math.sin(TWO_PI * 390.0 * dt) * 0.3
            out[s_idx + j] += sig * env * 0.55
    return fade_edges(out, 1.0, 12.0)


def gen_arrow_fly() -> List[float]:
    """Airy whistling arrow whoosh (mono ~0.35s loopable)."""
    rng = random.Random(204)
    n = int(SAMPLE_RATE * 0.38)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    highpass_inplace(noise, 0.90)
    lowpass_inplace(noise, 0.30)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        whistle = math.sin(TWO_PI * 1080.0 * t) * 0.16 + math.sin(TWO_PI * 1620.0 * t) * 0.06
        mod = 0.75 + 0.25 * math.sin(TWO_PI * 12.0 * t)
        out.append((noise[i] * 0.42 + whistle) * mod)
    return make_seamless_loop(out, fade_ms=30.0)


def gen_arrow_wall() -> List[float]:
    """Woody thwack when arrow hits fence (mono ~0.12s)."""
    rng = random.Random(205)
    n = int(SAMPLE_RATE * 0.12)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.35)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        wood = (
            math.sin(TWO_PI * 310.0 * t) * 0.55
            + math.sin(TWO_PI * 520.0 * t) * 0.35
            + math.sin(TWO_PI * 160.0 * t) * 0.45
        ) * math.exp(-t * 42.0)
        crack = noise[i] * math.exp(-t * 65.0) * 0.45
        out.append(0.58 * wood + crack)
    return fade_edges(out, 1.0, 18.0)


def gen_target_lock() -> List[float]:
    """Soft gentle harmonic tick when bug is aligned (mono ~0.06s)."""
    n = int(SAMPLE_RATE * 0.06)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 62.0)
        tone = math.sin(TWO_PI * 1174.66 * t) * 0.55 + math.sin(TWO_PI * 1760.0 * t) * 0.22
        out.append(tone * env * 0.5)
    return fade_edges(out, 2.0, 12.0)


def gen_player_hurt() -> List[float]:
    """Punchy bug sting + low impact thud (mono ~0.28s)."""
    rng = random.Random(206)
    n = int(SAMPLE_RATE * 0.28)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.25)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        f_drop = 190.0 * math.exp(-t * 6.0) + 55.0
        thud = math.sin(TWO_PI * f_drop * t) * math.exp(-t * 11.0)
        sting = math.sin(TWO_PI * (540.0 - 210.0 * t) * t) * math.exp(-t * 18.0) * 0.45
        out.append(0.55 * thud + sting + 0.3 * noise[i] * math.exp(-t * 22.0))
    return fade_edges(out, 2.0, 28.0)


def gen_player_heal() -> List[float]:
    """Bright ascending major-triad chime (mono ~0.40s)."""
    notes = [(0.00, 523.25), (0.09, 659.25), (0.18, 783.99)]
    n = int(SAMPLE_RATE * 0.40)
    out = [0.0] * n
    for start_t, freq in notes:
        s_idx = int(start_t * SAMPLE_RATE)
        for i in range(s_idx, n):
            dt = (i - s_idx) / SAMPLE_RATE
            env = math.exp(-dt * 11.0) * (1.0 - math.exp(-dt * 180.0))
            out[i] += (math.sin(TWO_PI * freq * dt) + 0.25 * math.sin(TWO_PI * 2 * freq * dt)) * env * 0.35
    return fade_edges(out, 2.0, 35.0)


def gen_bug_beetle() -> List[float]:
    """Organic rhythmic insect clicking/skittering (mono ~0.70s seamless loop)."""
    rng = random.Random(301)
    n = int(SAMPLE_RATE * 0.725)
    out = [0.0] * n
    # 7 distinct little carapace clicks across the loop
    click_times = [0.04, 0.13, 0.22, 0.35, 0.44, 0.52, 0.63]
    for idx, ct in enumerate(click_times):
        start = int(ct * SAMPLE_RATE)
        cf = 680.0 + (idx % 3) * 140.0
        clen = int(0.032 * SAMPLE_RATE)
        for j in range(clen):
            if start + j >= n:
                break
            dt = j / SAMPLE_RATE
            env = math.exp(-dt * 110.0)
            sig = (math.sin(TWO_PI * cf * dt) + 0.5 * math.sin(TWO_PI * cf * 1.9 * dt) + 0.25 * rng.uniform(-1.0, 1.0))
            out[start + j] += sig * env * 0.45
    # Underlying quiet scuttle hum
    for i in range(n):
        t = i / SAMPLE_RATE
        out[i] += math.sin(TWO_PI * 145.0 * t) * 0.10 * (0.6 + 0.4 * math.sin(TWO_PI * 9.0 * t))
    return make_seamless_loop(out, fade_ms=25.0)


def gen_bug_fly() -> List[float]:
    """Warm modulated fly buzz (mono ~0.60s seamless loop)."""
    n = int(SAMPLE_RATE * 0.625)
    out: List[float] = []
    # Exact cycle ratios relative to 0.60s loop after crossfade
    for i in range(n):
        t = i / SAMPLE_RATE
        # Rapid wing-flutter AM around 22 Hz, carrier 215 Hz + warm harmonics (not harsh)
        lfo = 0.55 + 0.45 * math.sin(TWO_PI * 22.0 * t)
        vib = 14.0 * math.sin(TWO_PI * 5.0 * t)
        f = 215.0 + vib
        wave_sig = (
            0.55 * math.sin(TWO_PI * f * t)
            + 0.30 * math.sin(TWO_PI * f * 2.0 * t)
            + 0.15 * math.sin(TWO_PI * f * 3.0 * t)
        )
        out.append(wave_sig * lfo * 0.45)
    return make_seamless_loop(out, fade_ms=25.0)


def gen_bug_wasp() -> List[float]:
    """Aggressive deeper hornet/wasp drone (mono ~0.65s seamless loop)."""
    n = int(SAMPLE_RATE * 0.675)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        lfo = 0.65 + 0.35 * math.sin(TWO_PI * 14.0 * t)
        f = 152.0 + 18.0 * math.sin(TWO_PI * 7.0 * t)
        sig = (
            0.48 * math.sin(TWO_PI * f * t)
            + 0.35 * math.sin(TWO_PI * f * 2.0 * t)
            + 0.22 * math.sin(TWO_PI * f * 3.0 * t)
            + 0.12 * math.sin(TWO_PI * f * 4.0 * t)
        )
        out.append(sig * lfo * 0.45)
    return make_seamless_loop(out, fade_ms=25.0)


def gen_bug_tank() -> List[float]:
    """Heavy armored beetle rumble + crunch steps (mono ~0.85s seamless loop)."""
    rng = random.Random(304)
    n = int(SAMPLE_RATE * 0.88)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.12)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        pulse = 0.5 + 0.5 * math.sin(TWO_PI * 4.0 * t)
        rumble = (
            0.55 * math.sin(TWO_PI * 78.0 * t)
            + 0.35 * math.sin(TWO_PI * 117.0 * t)
            + 0.20 * math.sin(TWO_PI * 156.0 * t)
        )
        crunch = noise[i] * (0.3 + 0.7 * max(0.0, math.sin(TWO_PI * 4.0 * t)) ** 3)
        out.append((rumble * (0.55 + 0.45 * pulse) + crunch * 0.35) * 0.52)
    return make_seamless_loop(out, fade_ms=30.0)


def gen_bug_boss() -> List[float]:
    """Dramatic layered Swarm Queen hum with menacing pulse (mono ~1.00s seamless loop)."""
    n = int(SAMPLE_RATE * 1.03)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        pulse = 0.65 + 0.35 * math.sin(TWO_PI * 3.0 * t)
        f1 = 110.0 + 8.0 * math.sin(TWO_PI * 6.0 * t)
        f2 = 165.0 + 10.0 * math.cos(TWO_PI * 4.0 * t)
        sig = (
            0.42 * math.sin(TWO_PI * f1 * t)
            + 0.32 * math.sin(TWO_PI * f2 * t)
            + 0.24 * math.sin(TWO_PI * 220.0 * t)
            + 0.18 * math.sin(TWO_PI * 330.0 * t)
        )
        out.append(sig * pulse * 0.52)
    return make_seamless_loop(out, fade_ms=30.0)


def gen_bug_hit() -> List[float]:
    """Chitin crack / stunned buzz when hitting multi-HP bug (mono ~0.14s)."""
    rng = random.Random(306)
    n = int(SAMPLE_RATE * 0.14)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.38)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        crack = math.sin(TWO_PI * (480.0 * math.exp(-t * 18.0) + 120.0) * t) * math.exp(-t * 28.0)
        buzz = math.sin(TWO_PI * 260.0 * t) * math.exp(-t * 16.0) * 0.3
        out.append(0.55 * crack + buzz + 0.35 * noise[i] * math.exp(-t * 40.0))
    return fade_edges(out, 1.5, 18.0)


def gen_bug_splat(variant: int) -> List[float]:
    """Satisfying juicy bug splat + pop (mono ~0.22s)."""
    rng = random.Random(400 + variant)
    n = int(SAMPLE_RATE * 0.22)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.28)
    start_f = 340.0 if variant == 1 else 390.0
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        f_pop = start_f * math.exp(-t * 16.0) + 65.0
        pop = math.sin(TWO_PI * f_pop * t) * math.exp(-t * 18.0)
        squish = noise[i] * math.exp(-t * 14.0) * (0.6 + 0.4 * math.sin(TWO_PI * 38.0 * t))
        # Tiny bright reward blip at the end
        chime = math.sin(TWO_PI * (660.0 if variant == 1 else 740.0) * t) * math.exp(-max(0.0, t - 0.04) * 28.0) * (1.0 if t > 0.03 else 0.0)
        out.append(0.50 * pop + 0.45 * squish + 0.22 * chime)
    return fade_edges(out, 1.5, 24.0)


def gen_bug_spawn() -> List[float]:
    """Quick wing-flutter pop-in sound (mono ~0.18s)."""
    rng = random.Random(402)
    n = int(SAMPLE_RATE * 0.18)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    highpass_inplace(noise, 0.80)
    lowpass_inplace(noise, 0.35)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        flutter = 0.5 + 0.5 * math.sin(TWO_PI * 34.0 * t)
        rise = math.sin(TWO_PI * (220.0 + 380.0 * t) * t) * math.exp(-t * 14.0)
        out.append((rise * 0.35 + noise[i] * 0.35 * math.exp(-t * 14.0)) * flutter)
    return fade_edges(out, 3.0, 22.0)


def gen_boss_defeat() -> Tuple[List[float], List[float]]:
    """Booming boss burst + triumphant chord cascade (stereo ~1.10s)."""
    rng = random.Random(501)
    n = int(SAMPLE_RATE * 1.10)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(noise, 0.16)
    left = [0.0] * n
    right = [0.0] * n
    notes = [(0.12, 392.00), (0.24, 493.88), (0.36, 587.33), (0.50, 783.99)]
    for i in range(n):
        t = i / SAMPLE_RATE
        boom = math.sin(TWO_PI * (120.0 * math.exp(-t * 5.0) + 40.0) * t) * math.exp(-t * 4.5) * 0.55
        rumble = noise[i] * math.exp(-t * 4.0) * 0.45
        left[i] = boom + rumble
        right[i] = boom - rumble * 0.25
    for idx, (st, freq) in enumerate(notes):
        s_idx = int(st * SAMPLE_RATE)
        pan_l = 0.85 if idx % 2 == 0 else 0.55
        pan_r = 0.55 if idx % 2 == 0 else 0.85
        for i in range(s_idx, n):
            dt = (i - s_idx) / SAMPLE_RATE
            env = math.exp(-dt * 4.0) * (1.0 - math.exp(-dt * 140.0))
            tone = (math.sin(TWO_PI * freq * dt) + 0.3 * math.sin(TWO_PI * freq * 2.0 * dt)) * env * 0.32
            left[i] += tone * pan_l
            right[i] += tone * pan_r
    return fade_edges(left, 2.0, 60.0), fade_edges(right, 2.0, 60.0)


def gen_pickup_loop() -> List[float]:
    """Gentle sparkling chime pulse for power-ups (mono ~0.90s seamless loop)."""
    n = int(SAMPLE_RATE * 0.93)
    out = [0.0] * n
    pulses = [(0.05, 880.0), (0.28, 1046.5), (0.52, 1318.5)]
    for st, freq in pulses:
        s_idx = int(st * SAMPLE_RATE)
        plen = int(0.32 * SAMPLE_RATE)
        for j in range(plen):
            if s_idx + j >= n:
                break
            dt = j / SAMPLE_RATE
            env = math.exp(-dt * 9.0) * (1.0 - math.exp(-dt * 200.0))
            out[s_idx + j] += (math.sin(TWO_PI * freq * dt) + 0.2 * math.sin(TWO_PI * freq * 2.0 * dt)) * env * 0.36
    return make_seamless_loop(out, fade_ms=30.0)


def gen_pickup_get() -> Tuple[List[float], List[float]]:
    """Celebratory upbeat power-up arpeggio (stereo ~0.45s)."""
    n = int(SAMPLE_RATE * 0.45)
    left = [0.0] * n
    right = [0.0] * n
    notes = [(0.00, 587.33), (0.07, 739.99), (0.14, 880.00), (0.21, 1174.66)]
    for idx, (st, freq) in enumerate(notes):
        s_idx = int(st * SAMPLE_RATE)
        l_gain = 0.85 - 0.12 * idx
        r_gain = 0.50 + 0.12 * idx
        for i in range(s_idx, n):
            dt = (i - s_idx) / SAMPLE_RATE
            env = math.exp(-dt * 9.5) * (1.0 - math.exp(-dt * 200.0))
            sig = (math.sin(TWO_PI * freq * dt) + 0.3 * math.sin(TWO_PI * freq * 2.0 * dt)) * env * 0.35
            left[i] += sig * l_gain
            right[i] += sig * r_gain
    return fade_edges(left, 2.0, 40.0), fade_edges(right, 2.0, 40.0)


def gen_radar_ping() -> List[float]:
    """Clean sonar ping (mono ~0.25s)."""
    n = int(SAMPLE_RATE * 0.25)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 14.0) * (1.0 - math.exp(-t * 260.0))
        sig = math.sin(TWO_PI * 1320.0 * t) * 0.65 + math.sin(TWO_PI * 1980.0 * t) * 0.18
        out.append(sig * env * 0.65)
    return fade_edges(out, 2.0, 30.0)


def gen_ambience() -> Tuple[List[float], List[float]]:
    """Gentle quiet outdoor garden breeze (stereo ~4.00s seamless loop)."""
    rng_l = random.Random(601)
    rng_r = random.Random(602)
    n = int(SAMPLE_RATE * 4.05)
    nl = [rng_l.uniform(-1.0, 1.0) for _ in range(n)]
    nr = [rng_r.uniform(-1.0, 1.0) for _ in range(n)]
    lowpass_inplace(nl, 0.045)
    lowpass_inplace(nr, 0.045)
    highpass_inplace(nl, 0.992)
    highpass_inplace(nr, 0.992)
    left: List[float] = []
    right: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        sway_l = 0.65 + 0.35 * math.sin(TWO_PI * 0.25 * t)
        sway_r = 0.65 + 0.35 * math.sin(TWO_PI * 0.25 * t + 1.3)
        left.append(nl[i] * sway_l * 0.65)
        right.append(nr[i] * sway_r * 0.65)
    return make_seamless_loop(left, fade_ms=50.0), make_seamless_loop(right, fade_ms=50.0)


def gen_chord_fanfare(notes: Sequence[Tuple[float, float]], dur: float, decay: float = 6.5) -> Tuple[List[float], List[float]]:
    """Helper to generate clean stereo arpeggio/chord fanfares."""
    n = int(SAMPLE_RATE * dur)
    left = [0.0] * n
    right = [0.0] * n
    for idx, (st, freq) in enumerate(notes):
        s_idx = int(st * SAMPLE_RATE)
        pan = (idx / max(1, len(notes) - 1)) * 0.5 + 0.25  # 0.25..0.75
        lg = 1.0 - pan * 0.5
        rg = 0.5 + pan * 0.5
        for i in range(s_idx, n):
            dt = (i - s_idx) / SAMPLE_RATE
            env = math.exp(-dt * decay) * (1.0 - math.exp(-dt * 180.0))
            tone = (
                math.sin(TWO_PI * freq * dt)
                + 0.28 * math.sin(TWO_PI * freq * 2.0 * dt)
                + 0.10 * math.sin(TWO_PI * freq * 3.0 * dt)
            ) * env * 0.28
            left[i] += tone * lg
            right[i] += tone * rg
    return fade_edges(left, 2.0, 50.0), fade_edges(right, 2.0, 50.0)


def gen_menu_click() -> List[float]:
    """Crisp subtle wooden menu tick (mono ~0.04s)."""
    n = int(SAMPLE_RATE * 0.04)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 110.0)
        sig = math.sin(TWO_PI * 760.0 * t) * 0.6 + math.sin(TWO_PI * 1140.0 * t) * 0.3
        out.append(sig * env * 0.55)
    return fade_edges(out, 1.0, 8.0)


def gen_menu_edge() -> List[float]:
    """Soft low boundary thump (mono ~0.08s)."""
    n = int(SAMPLE_RATE * 0.08)
    out: List[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 48.0)
        sig = math.sin(TWO_PI * 190.0 * t) * 0.7 + math.sin(TWO_PI * 285.0 * t) * 0.25
        out.append(sig * env * 0.5)
    return fade_edges(out, 1.5, 14.0)


def main() -> None:
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sounds")
    os.makedirs(out_dir, exist_ok=True)

    tasks: List[Tuple[str, Callable[[], None]]] = [
        ("step1.wav", lambda: write_wav_mono(os.path.join(out_dir, "step1.wav"), gen_step(1))),
        ("step2.wav", lambda: write_wav_mono(os.path.join(out_dir, "step2.wav"), gen_step(2))),
        ("step3.wav", lambda: write_wav_mono(os.path.join(out_dir, "step3.wav"), gen_step(3))),
        ("turn.wav", lambda: write_wav_mono(os.path.join(out_dir, "turn.wav"), gen_turn())),
        ("wall.wav", lambda: write_wav_mono(os.path.join(out_dir, "wall.wav"), gen_wall())),
        ("bow_shoot.wav", lambda: write_wav_mono(os.path.join(out_dir, "bow_shoot.wav"), gen_bow_shoot())),
        ("bomb_shoot.wav", lambda: write_wav_mono(os.path.join(out_dir, "bomb_shoot.wav"), gen_bomb_shoot())),
        ("bomb_fly.wav", lambda: write_wav_mono(os.path.join(out_dir, "bomb_fly.wav"), gen_bomb_fly())),
        ("bomb_explode.wav", lambda: write_wav_mono(os.path.join(out_dir, "bomb_explode.wav"), gen_bomb_explode())),
        ("bomb_empty.wav", lambda: write_wav_mono(os.path.join(out_dir, "bomb_empty.wav"), gen_bomb_empty())),
        ("arrow_fly.wav", lambda: write_wav_mono(os.path.join(out_dir, "arrow_fly.wav"), gen_arrow_fly())),
        ("arrow_wall.wav", lambda: write_wav_mono(os.path.join(out_dir, "arrow_wall.wav"), gen_arrow_wall())),
        ("target_lock.wav", lambda: write_wav_mono(os.path.join(out_dir, "target_lock.wav"), gen_target_lock())),
        ("player_hurt.wav", lambda: write_wav_mono(os.path.join(out_dir, "player_hurt.wav"), gen_player_hurt())),
        ("player_heal.wav", lambda: write_wav_mono(os.path.join(out_dir, "player_heal.wav"), gen_player_heal())),
        ("bug_beetle.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_beetle.wav"), gen_bug_beetle())),
        ("bug_fly.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_fly.wav"), gen_bug_fly())),
        ("bug_wasp.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_wasp.wav"), gen_bug_wasp())),
        ("bug_tank.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_tank.wav"), gen_bug_tank())),
        ("bug_boss.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_boss.wav"), gen_bug_boss())),
        ("bug_hit.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_hit.wav"), gen_bug_hit())),
        ("bug_splat1.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_splat1.wav"), gen_bug_splat(1))),
        ("bug_splat2.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_splat2.wav"), gen_bug_splat(2))),
        ("bug_spawn.wav", lambda: write_wav_mono(os.path.join(out_dir, "bug_spawn.wav"), gen_bug_spawn())),
        ("boss_defeat.wav", lambda: write_wav_stereo(os.path.join(out_dir, "boss_defeat.wav"), *gen_boss_defeat())),
        ("pickup_loop.wav", lambda: write_wav_mono(os.path.join(out_dir, "pickup_loop.wav"), gen_pickup_loop())),
        ("pickup_get.wav", lambda: write_wav_stereo(os.path.join(out_dir, "pickup_get.wav"), *gen_pickup_get())),
        ("boost_get.wav", lambda: write_wav_stereo(os.path.join(out_dir, "boost_get.wav"), *gen_boost_get())),
        ("radar_ping.wav", lambda: write_wav_mono(os.path.join(out_dir, "radar_ping.wav"), gen_radar_ping())),
        ("ambience.wav", lambda: write_wav_stereo(os.path.join(out_dir, "ambience.wav"), *gen_ambience())),
        ("wave_start.wav", lambda: write_wav_stereo(os.path.join(out_dir, "wave_start.wav"), *gen_chord_fanfare([(0.0, 440.0), (0.10, 554.37), (0.20, 659.25)], 0.65, 7.0))),
        ("wave_clear.wav", lambda: write_wav_stereo(os.path.join(out_dir, "wave_clear.wav"), *gen_chord_fanfare([(0.0, 523.25), (0.10, 659.25), (0.20, 783.99), (0.32, 1046.50)], 0.85, 5.5))),
        ("game_over.wav", lambda: write_wav_stereo(os.path.join(out_dir, "game_over.wav"), *gen_chord_fanfare([(0.0, 392.00), (0.18, 349.23), (0.36, 311.13), (0.54, 261.63)], 1.10, 4.0))),
        ("new_highscore.wav", lambda: write_wav_stereo(os.path.join(out_dir, "new_highscore.wav"), *gen_chord_fanfare([(0.0, 523.25), (0.09, 659.25), (0.18, 783.99), (0.27, 1046.50), (0.40, 1318.51)], 1.20, 4.5))),
        ("menu_click.wav", lambda: write_wav_mono(os.path.join(out_dir, "menu_click.wav"), gen_menu_click())),
        ("menu_select.wav", lambda: write_wav_stereo(os.path.join(out_dir, "menu_select.wav"), *gen_chord_fanfare([(0.0, 659.25), (0.05, 880.00)], 0.18, 16.0))),
        ("menu_edge.wav", lambda: write_wav_mono(os.path.join(out_dir, "menu_edge.wav"), gen_menu_edge())),
        ("menu_open.wav", lambda: write_wav_stereo(os.path.join(out_dir, "menu_open.wav"), *gen_chord_fanfare([(0.0, 440.0), (0.06, 554.37), (0.12, 659.25)], 0.28, 12.0))),
        ("menu_close.wav", lambda: write_wav_stereo(os.path.join(out_dir, "menu_close.wav"), *gen_chord_fanfare([(0.0, 587.33), (0.06, 440.0)], 0.22, 13.0))),
    ]

    total = len(tasks)
    next_pct = 10
    for idx, (name, fn) in enumerate(tasks, start=1):
        fn()
        pct = int((idx * 100) / total)
        while next_pct <= 100 and pct >= next_pct:
            save_progress(next_pct, f"Synthesized {idx}/{total} WAV files (latest: {name})")
            next_pct += 10


if __name__ == "__main__":
    main()
