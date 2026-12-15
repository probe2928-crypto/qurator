#!/usr/bin/env python3
"""QURATOR 「칸딘스키 160년」 사운드 (연출아 2026-12-15).
음악·효과음은 전부 합성(외부 음원 없음). 음성 = QURATOR 앱 도슨트 실제 음성 파일 audio/w-kandinsky7/ko-25.mp3
("칸딘스키는 색이 음악처럼 마음을 직접 울린다고 믿었습니다.", 앱 음성 supertonic3:M5) 6.9초부터.
python3 src/sound.py [목표 RMS dB] -> assets/audio/kandinsky-mix.wav   (큐 = index.html 동작 +1프레임)"""
import numpy as np, pathlib, sys, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

TARGET_RMS = float(sys.argv[1]) if len(sys.argv) > 1 else -17.0
SR = 48000; DUR = 15.0; N = int(SR * DUR); F = 1 / 30
ROOT = pathlib.Path(__file__).resolve().parents[4]          # qurator repo
rng = np.random.default_rng(20261215)
mus = np.zeros((N, 2))

def t_(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def add(x, at, gain=1.0, pan=0.0, buf=None):
    buf = mus if buf is None else buf
    i = int(at * SR); x = x[: max(0, N - i)]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * gain * l * 1.414; buf[i:i + len(x), 1] += x * gain * r * 1.414
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def strings(freqs, dur, gain, fi=0.6, fo=0.8):
    t = t_(dur); x = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.1 * t + rng.uniform(0, 6))
            p = (f + det) * np.cumsum(vib) / SR + rng.uniform(0, 1); x += 2 * (p % 1) - 1
    x = lp(x, 1400, 4) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t))
    e = np.minimum(1, t / fi) * np.minimum(1, np.maximum(0, t[-1] - t) / fo)
    return x * e * gain / len(freqs)
def bell(f, d):
    tt = t_(d); return sum(a * np.sin(2 * np.pi * f * m * tt) * env(len(tt), .003, d * k) for m, a, k in [(1, .6, .45), (2.76, .22, .22), (5.4, .08, .1)])
def pluck(f, d=0.5):     # pizzicato: Karplus-Strong
    n = int(d * SR); p = int(SR / f); buf = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n):
        y[i] = buf[i % p]; buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.994
    return lp(y, 3500) * env(n, .002, d / 3)
def marimba(f, d=0.7):
    tt = t_(d); return (np.sin(2 * np.pi * f * tt) + .25 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt / .05)) * env(len(tt), .002, .18)
def swell(d, lo, hi):
    t = t_(d); y = bp(rng.standard_normal(len(t)), lo, hi); return y * (t / d) ** 2 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5
def tick(f=2400, d=0.02):
    t = t_(d); return (bp(rng.standard_normal(len(t)), f * .6, f * 1.6) + .6 * np.sin(2 * np.pi * f * t)) * env(len(t), .0008, d / 5)

# 0–6.6 the painting "plays": low drone (D), bells on the two snaps, then each tour zone its own voice
add(strings([73.4, 110.0, 146.8, 220.0], 6.75, 0.075, 0.03, 0.25), 0.0)
add(bp(rng.standard_normal(N), 120, 900) * 0.6, 0.0, 0.014)                       # room tone
add(bell(1174.7, 1.6), 0.65 + F, 0.07, -0.1)                                        # snap 1 lands (0.65)
add(bell(1568.0, 1.8), 1.10 + F, 0.075, 0.1)                                        # snap 2 lands (1.10)
add(swell(0.4, 400, 2400), 1.6, 0.05)                                               # glide to wedges
for k, (at, f) in enumerate([(1.97, 587.3), (2.27, 880.0), (2.57, 698.5), (2.92, 1174.7)]):   # wedges: staccato
    add(pluck(f, .45), at + F, 0.22, (-.3, .3, -.1, .2)[k])
add(swell(0.4, 300, 2000), 3.5, 0.045)                                              # glide to black lines
for k, (at, f) in enumerate([(3.9, 523.3), (4.15, 659.3), (4.4, 784.0), (4.65, 987.8), (4.9, 784.0)]):  # lines: marimba
    add(marimba(f), at + F, 0.16, (-.25, -.1, .05, .2, .1)[k])
# 5.3 hard cut to the white plane = a rest: drone drops out, one soft high pad
add(strings([587.3, 880.0], 1.0, 0.03, 0.08, 0.4), 5.3)
# 6.6 pull-back: all three ideas in one chord (Bb maj9) under the docent voice
add(strings([58.3, 116.5, 174.6, 233.1, 293.7, 440.0, 523.3], 5.3, 0.07, 0.35, 0.9), 6.2)
add(swell(0.45, 250, 1800), 6.15, 0.06)
for at, f in [(6.22, 1174.7), (6.3, 880.0), (6.38, 1396.9)]: add(pluck(f, .4), at + F, 0.1)
t = t_(0.5); add(bp(rng.standard_normal(len(t)), 2500, 8000) * np.sin(np.pi * t / .5) ** 2, 11.1, 0.035)   # phone settles away
tt = t_(3.0); add(lp(np.sin(2 * np.pi * 174.6 * tt) + .5 * np.sin(2 * np.pi * 261.6 * tt) + .3 * np.sin(2 * np.pi * 349.2 * tt) + .2 * np.sin(2 * np.pi * 440 * tt), 1500) * env(len(tt), .008, .9), 11.38 + F, 0.22)
add(bell(1046.5, 1.6), 11.68 + F, 0.035)                                            # CTA
add(tick(), 12.9 + F, 0.06); add(tick(), 14.1 + F, 0.05)                                                        # CTA press

# reverb on music
ir_t = t_(1.2); ir = rng.standard_normal((len(ir_t), 2)) * np.exp(-ir_t / 0.32)[:, None]
ir[:, 0] = hp(ir[:, 0], 250); ir[:, 1] = hp(ir[:, 1], 250)
wet = np.stack([fftconvolve(mus[:, c], ir[:, c])[:N] for c in range(2)], 1)
mus = mus + wet * (0.2 / np.abs(ir).sum(0).max() * 40)

# the app's real docent voice
tmp = pathlib.Path('/tmp/claude-0/ko25.wav'); tmp.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(ROOT / 'audio/w-kandinsky7/ko-25.mp3'), '-ar', str(SR), '-ac', '1', str(tmp)], check=True)
_, v = wavfile.read(tmp); v = v.astype(float) / 32768
V_AT = 6.6; vi = int(V_AT * SR); vo = np.zeros(N); vo[vi:vi + len(v)] = v[: N - vi]
# duck the music under the voice (sidechain-ish, 6 dB)
duck = np.ones(N); d0, d1 = vi - int(.15 * SR), vi + len(v)
duck[d0:d1] = 0.5; duck = np.convolve(duck, np.ones(int(.12 * SR)) / int(.12 * SR), 'same')
mus *= duck[:, None]
vr = np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2)); mr = np.sqrt(np.mean(mus[vi:d1] ** 2))
vo *= (mr * 10 ** (10 / 20)) / max(vr, 1e-9)          # voice ~10 dB over the bed
mix = mus + vo[:, None]

tail = np.ones(N); i0 = int((DUR - 0.6) * SR); tail[i0:] = np.linspace(1, 0, N - i0) ** 1.5
mix *= tail[:, None]
rms = np.sqrt(np.mean(mix ** 2)); mix *= 10 ** (TARGET_RMS / 20) / max(rms, 1e-9)
mix = np.tanh(mix * 1.15) / 1.15
pk = np.abs(mix).max()
if pk > 10 ** (-1.5 / 20): mix *= 10 ** (-1.5 / 20) / pk
dst = pathlib.Path(__file__).resolve().parent.parent / "assets/audio/kandinsky-mix.wav"
wavfile.write(dst, SR, (mix * 32767).astype(np.int16))
print("wrote", dst, "peak", round(20 * np.log10(np.abs(mix).max()), 2), "dBFS")
