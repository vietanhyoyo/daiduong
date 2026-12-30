"""Âm thanh cho ăn: thả mồi (0 giây), đớp (3,4 giây) rồi nhai. Khớp với kịch bản trong FishScript.swift.
Chạy: uv run --no-project --with numpy python tools/make_sound.py <file.wav>
"""
import sys, wave
import numpy as np
SR = 44100
rng = np.random.default_rng(7)
buf = np.zeros(int(SR * 5.2))


def put(at, sig, gain=1.0):
    i = int(at * SR)
    buf[i:i + len(sig)] += sig[:len(buf) - i] * gain


def tone(f0, f1, dur, decay, curve=1.0):
    t = np.arange(int(SR * dur)) / SR
    f = f0 + (f1 - f0) * (t / dur) ** curve
    env = np.minimum(1, t / 0.004) * np.exp(-t / decay)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env


def band(dur, lo, hi, decay):
    n = int(SR * dur)
    s = np.fft.rfft(rng.standard_normal(n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    s *= np.exp(-((np.log(np.maximum(fr, 1)) - np.log((lo * hi) ** 0.5)) / (np.log(hi / lo) / 2)) ** 2)
    x = np.fft.irfft(s, n)
    t = np.arange(n) / SR
    return x / np.abs(x).max() * np.minimum(1, t / 0.002) * np.exp(-t / decay)


def bubble(at, f, g):
    put(at, tone(f, f * 1.9, 0.09, 0.035), g)


# tõm
put(0.02, tone(320, 900, 0.16, 0.05, 1.6), 0.8)
put(0.02, band(0.12, 900, 5000, 0.025), 0.25)
put(0.13, tone(520, 1300, 0.10, 0.035), 0.4)
for k, at in enumerate((0.55, 0.72, 0.95, 1.6, 1.78, 2.5, 2.62)):  # bọt khí khi đuổi
    bubble(at, 480 + 90 * (k * 5 % 7), 0.16)
# đớp
put(3.38, tone(700, 170, 0.14, 0.05, 0.7), 0.9)
put(3.40, band(0.09, 500, 3800, 0.02), 0.7)
for at in (3.75, 4.00, 4.25):  # nhai
    put(at, band(0.07, 700, 4200, 0.016), 0.42)
    put(at, tone(330, 190, 0.07, 0.03), 0.42)
bubble(4.62, 640, 0.25)
bubble(4.74, 860, 0.2)
x = np.tanh(buf / np.abs(buf).max() * 1.5)
x = x / np.abs(x).max() * 0.85
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype("<i2").tobytes())
print("sound", round(len(x) / SR, 2), "s peak", round(float(np.abs(x).max()), 2))
