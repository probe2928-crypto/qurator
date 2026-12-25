#!/usr/bin/env python3
"""QURATOR 「가까이, 한 점」 사운드 (연출아 2026-12-25).
음악·효과음은 전부 합성(외부 음원 없음). 음성 = QURATOR 앱 도슨트 실제 음성 audio/w-pearl/ko-17.mp3
("가장 유명한 진주를 가까이 들여다보십시오.") 0.25초, w-greatwave/ko-16 4.45초, w-grandejatte/ko-32 첫 덩어리 8.4초.
python3 src/sound.py [목표 RMS dB] -> assets/audio/closer-mix.wav   (큐 = index.html 동작 +1프레임)"""
import numpy as np, pathlib, sys, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

TARGET_RMS = float(sys.argv[1]) if len(sys.argv) > 1 else -17.0
SR = 48000; DUR = 15.0; N = int(SR * DUR); F = 1 / 30
ROOT = pathlib.Path(__file__).resolve().parents[4]          # qurator repo
rng = np.random.default_rng(20261225)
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


# 0–4.8 pearl → app: low D pad, two plucks on the stroke markers, zoom-out swell, soft landing
def whoosh(d=0.3, lo=500, hi=5000):
    t = t_(d); return bp(rng.standard_normal(len(t)), lo, hi) * (np.sin(np.pi * t / d) ** 3)
add(strings([73.4, 110.0, 146.8, 220.0], 4.65, 0.07, 0.02, 0.2), 0.0)
add(bp(rng.standard_normal(N), 120, 900) * 0.6, 0.0, 0.012)                       # room tone
add(pluck(880.0, .6), 0.25 + F, 0.2, -0.15)                                          # marker 1
add(pluck(1174.7, .6), 0.55 + F, 0.2, 0.15)                                          # marker 2
add(swell(0.9, 300, 2600), 0.95, 0.06)                                               # pull back into the app
add(bell(1174.7, 1.6), 2.0 + F, 0.045)                                               # phone lands
t = t_(2.4); add(bp(rng.standard_normal(len(t)), 3000, 9000) * np.sin(np.pi * t / 2.4) ** 2, 2.05, 0.02)   # docent camera glide
add(bell(1568.0, 1.8), 4.25 + F, 0.06)                                               # ring on the pearl
# 4.8 Hokusai (cut) → pull back into the app 5.6–6.7
add(whoosh(0.28), 4.48, 0.09)
add(strings([87.3, 130.8, 174.6, 261.6], 4.05, 0.065, 0.03, 0.25), 4.6)
add(swell(1.0, 300, 2200), 5.55, 0.05)
t = t_(1.2); add(bp(rng.standard_normal(len(t)), 3000, 9000) * np.sin(np.pi * t / 1.2) ** 2, 6.85, 0.018)
add(bell(1396.9, 1.6), 8.05 + F, 0.055)                                                # ring on Fuji
for k, f in enumerate([698.5, 880.0, 1046.5]): add(pluck(f, .7), 6.65 + F + k * .03, 0.13)
# 8.4 Seurat (cut): dots = sparse ticks; pull back 9.2–10.3, landing one step higher (resolution)
add(whoosh(0.26, 700, 6500), 8.49, 0.09)
add(strings([98.0, 146.8, 196.0, 293.7], 2.65, 0.065, 0.03, 0.3), 8.6)
for k in range(13):
    at = 8.65 + k * 0.06 + rng.uniform(0, .03); add(tick(rng.uniform(2200, 4200), .015), at, 0.03, rng.uniform(-.6, .6))
add(swell(0.9, 300, 2200), 9.55, 0.05)
for k, f in enumerate([783.99, 987.8, 1174.7, 1568.0]): add(pluck(f, .8), 10.55 + F + k * .03, 0.12)
# 11.0 phone settles into the end: D maj9, bell on CTA, presses
add(whoosh(0.45, 1500, 7000), 11.15, 0.035)
tt = t_(3.8); add(lp(np.sin(2 * np.pi * 146.8 * tt) + .5 * np.sin(2 * np.pi * 220 * tt) + .35 * np.sin(2 * np.pi * 277.2 * tt) + .25 * np.sin(2 * np.pi * 329.6 * tt) + .2 * np.sin(2 * np.pi * 440 * tt), 1500) * env(len(tt), .01, 1.6), 11.45 + F, 0.2)
add(strings([73.4, 146.8, 220.0, 277.2, 329.6], 3.85, 0.04, 0.3, 0.8), 11.15)
add(bell(1174.7, 1.6), 11.55 + F, 0.035)
add(tick(), 12.6 + F, 0.06); add(tick(), 14.0 + F, 0.05)

ir_t = t_(1.2); ir = rng.standard_normal((len(ir_t), 2)) * np.exp(-ir_t / 0.32)[:, None]
ir[:, 0] = hp(ir[:, 0], 250); ir[:, 1] = hp(ir[:, 1], 250)
wet = np.stack([fftconvolve(mus[:, c], ir[:, c])[:N] for c in range(2)], 1)
mus = mus + wet * (0.2 / np.abs(ir).sum(0).max() * 40)

# the app's real docent voice: ko-17 (sentence 17/27) then the start of ko-18, faded at the cut
def load(path):
    tmp = pathlib.Path('/tmp/claude-0') / (path.replace('/', '_') + '.wav'); tmp.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(ROOT / f'audio/{path}.mp3'), '-ar', str(SR), '-ac', '1', str(tmp)], check=True)
    _, v = wavfile.read(tmp); return v.astype(float) / 32768
vo = np.zeros(N)
# (file, start, fade-out at) — speech spans measured with silencedetect: pearl ko-17 .50–3.29 s, wave ko-16 .59–3.87 s, jatte ko-32 first chunk .51–1.70 s
for path, at, cut in [('w-pearl/ko-17', 0.25, 4.4), ('w-greatwave/ko-16', 4.3, 8.4), ('w-grandejatte/ko-32', 8.6, 10.35)]:
    v = load(path); i = int(at * SR); seg_ = np.zeros(N); seg_[i:i + len(v)] = v[: N - i]
    c0, c1 = int(cut * SR), int((cut + 0.2) * SR); seg_[c0:c1] *= np.linspace(1, 0, c1 - c0) ** 1.5; seg_[c1:] = 0
    vo += seg_
f1 = int(10.6 * SR)
act = np.abs(vo) > 0
duck = np.ones(N); d0, d1 = int(0.1 * SR), f1
duck[d0:d1] = 0.5; duck = np.convolve(duck, np.ones(int(.12 * SR)) / int(.12 * SR), 'same')
mus *= duck[:, None]
vv = vo[np.abs(vo) > 0.01]; vr = np.sqrt(np.mean(vv ** 2)); mr = np.sqrt(np.mean(mus[d0:d1] ** 2))
vo *= (mr * 10 ** (10 / 20)) / max(vr, 1e-9)
mix = mus + vo[:, None]
tail = np.ones(N); i0 = int((DUR - 0.6) * SR); tail[i0:] = np.linspace(1, 0, N - i0) ** 1.5
mix *= tail[:, None]
rms = np.sqrt(np.mean(mix ** 2)); mix *= 10 ** (TARGET_RMS / 20) / max(rms, 1e-9)
mix = np.tanh(mix * 1.15) / 1.15
pk = np.abs(mix).max()
if pk > 10 ** (-1.5 / 20): mix *= 10 ** (-1.5 / 20) / pk
dst = pathlib.Path(__file__).resolve().parent.parent / "assets/audio/closer-mix.wav"
wavfile.write(dst, SR, (mix * 32767).astype(np.int16))
print("wrote", dst, "peak", round(20 * np.log10(np.abs(mix).max()), 2), "dBFS")
