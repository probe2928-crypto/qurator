#!/usr/bin/env python3
"""QURATOR 특집 「빛을 따라, 그림을 읽다」 사운드: 전부 합성(외부 음원·음성 없음).
python3 src/sound.py [목표 RMS dB] -> assets/audio/baroque-mix.wav
큐는 index.html 동작 +1프레임."""
import numpy as np, pathlib, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

TARGET_RMS = float(sys.argv[1]) if len(sys.argv) > 1 else -16.0
SR = 48000; DUR = 14.8; N = int(SR * DUR); F = 1 / 30
rng = np.random.default_rng(20261204)
out = np.zeros((N, 2))

def t_(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def add(x, at, gain=1.0, pan=0.0):
    i = int(at * SR); x = x[: max(0, N - i)]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    out[i:i + len(x), 0] += x * gain * l * 1.414; out[i:i + len(x), 1] += x * gain * r * 1.414
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)

def strings(freqs, start, end, gain, fi=0.6, fo=0.8):
    """bowed-string-like pad: detuned saws, slow vibrato, low-passed"""
    t = t_(end - start); x = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            ph = rng.uniform(0, 1); vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.1 * t + rng.uniform(0, 6))
            p = (f + det) * np.cumsum(vib) / SR + ph
            x += 2 * (p % 1) - 1
    x = lp(x, 1500, 4) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t))
    e = np.minimum(1, t / fi) * np.minimum(1, np.maximum(0, t[-1] - t) / fo)
    return x * e * gain / len(freqs)

# harmony: D minor (Caravaggio's dark room) -> Bb maj7 at the Meninas cut -> F add9 for the paper end
add(strings([73.4, 146.8, 220.0, 293.7, 349.2], 0.0, 5.7, 0.07, 0.05, 0.4), 0.0)
add(strings([58.3, 116.5, 233.1, 293.7, 440.0], 5.45, 11.3, 0.065, 0.12, 0.5), 5.45)
add(strings([87.3, 174.6, 261.6, 392.0, 440.0], 11.1, 14.8, 0.07, 0.3, 1.2), 11.1)
add(bp(rng.standard_normal(N), 120, 900) * 0.6, 0.0, 0.016)  # room tone

def whoosh(d, lo, hi):
    t = t_(d); y = bp(rng.standard_normal(len(t)), lo, hi); return y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.8
def tick(f=2200, d=0.03):
    t = t_(d); n = rng.standard_normal(len(t)); return (bp(n, f * .6, f * 1.6) + .6 * np.sin(2 * np.pi * f * t)) * env(len(t), .0008, d / 5)
def bell(f, d):
    tt = t_(d); return sum(a * np.sin(2 * np.pi * f * m * tt) * env(len(tt), .004, d * k) for m, a, k in [(1, .6, .5), (2.76, .2, .25), (5.4, .07, .12)])
def shimmer(d):
    t = t_(d); y = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (1760, 2217, 2637, 3520)); return y * np.sin(np.pi * t / d) ** 2 / 4

add(shimmer(1.6), 0.4, 0.035, 0.2)                    # light: pan follows the beam
add(whoosh(1.0, 250, 2200), 2.0 + F, 0.09)            # pull-out into the card
add(whoosh(0.8, 300, 1600), 3.1 + F, 0.05)            # push + scroll
for k, at in enumerate((4.0, 4.18, 4.42)): add(tick(2600 + 200 * k, 0.025), at + F, 0.07)   # underline
add(bell(880.0, 2.0), 4.45 + F, 0.035, -0.1)           # the answer lands
add(whoosh(0.4, 250, 1400), 5.0 + F, 0.04)            # pull back
# hard cut on light: low felt piano-ish note
tt = t_(2.4); add(lp(np.sin(2 * np.pi * 116.5 * tt) + .4 * np.sin(2 * np.pi * 233.1 * tt), 900) * env(len(tt), .006, .8), 5.5 + F, 0.18)
add(shimmer(1.2), 7.4, 0.025, -0.2)                   # arriving at the mirror
add(whoosh(1.0, 250, 2000), 8.5 + F, 0.08)            # into the cover
t = t_(0.6); add(bp(rng.standard_normal(len(t)), 3500, 9000) * np.sin(np.pi * t / .6) ** 2, 10.9, 0.05)  # paper floods
tt = t_(2.4); add(lp(np.sin(2 * np.pi * 174.6 * tt) + .5 * np.sin(2 * np.pi * 261.6 * tt) + .25 * np.sin(2 * np.pi * 349.2 * tt), 1400) * env(len(tt), .008, .8), 11.28 + F, 0.26)
add(bell(1046.5, 1.8), 11.62 + F, 0.035)              # CTA
add(tick(2400, 0.02), 13.2 + F, 0.06)                  # CTA press

ir_t = t_(1.1); ir = rng.standard_normal((len(ir_t), 2)) * np.exp(-ir_t / 0.3)[:, None]
ir[:, 0] = hp(ir[:, 0], 250); ir[:, 1] = hp(ir[:, 1], 250)
wet = np.stack([fftconvolve(out[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = out + wet * (0.18 / np.abs(ir).sum(0).max() * 40)
tail = np.ones(N); i0 = int((DUR - 0.7) * SR); tail[i0:] = np.linspace(1, 0, N - i0) ** 1.5
mix *= tail[:, None]
rms = np.sqrt(np.mean(mix ** 2)); mix *= 10 ** (TARGET_RMS / 20) / max(rms, 1e-9)
mix = np.tanh(mix * 1.2) / 1.2
pk = np.abs(mix).max()
if pk > 10 ** (-1.5 / 20): mix *= 10 ** (-1.5 / 20) / pk
dst = pathlib.Path(__file__).resolve().parent.parent / "assets/audio/baroque-mix.wav"
wavfile.write(dst, SR, (mix * 32767).astype(np.int16))
print("wrote", dst, "peak", round(20 * np.log10(np.abs(mix).max()), 2), "dBFS rms", round(20 * np.log10(np.sqrt(np.mean(mix ** 2))), 2))
