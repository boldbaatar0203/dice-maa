import numpy as np, json, wave, sys
SR = 48000
meta = json.load(open(sys.argv[1])); T = meta['TOTAL']; IMP = meta['IMPACTS']; CUTS = meta['CUTS']
N = int(T * SR) + SR; L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)
def add(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR); j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def bandnoise(dur, lo, hi):
    n = int(dur * SR); x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)
def kick(dur=0.6, f0=48, f1=160, k=28, dec=7):
    t = np.arange(int(dur * SR)) / SR; f = f0 + f1 * np.exp(-t * k); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * dec) + bandnoise(dur, 2000, 8000) * np.exp(-t * 120) * 0.3
def tom(f0=95):
    t = np.arange(int(0.35 * SR)) / SR; f = f0 + 70 * np.exp(-t * 30); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 13) + bandnoise(0.35, 300, 3000) * np.exp(-t * 60) * 0.15
def whoosh(dur=0.5, rev=False):
    t = np.arange(int(dur * SR)) / SR; env = np.sin(np.pi * t / dur) ** 2
    if rev: env = (t / dur) ** 2
    return bandnoise(dur, 400, 6000) * env
def splash_sfx():
    t = np.arange(int(0.7 * SR)) / SR; return bandnoise(0.7, 1500, 9000) * np.exp(-t * 7) * (1 + 0.5 * np.sin(t * 120))
def note(freq, dur, amp=1.0):
    t = np.arange(int(dur * SR)) / SR; env = np.minimum(1, t / 0.01) * np.exp(-t * 3.2)
    s = sum(np.sin(2 * np.pi * freq * h * t + h) / h ** 1.6 for h in range(1, 7)); vib = 1
    return s * env * amp

# ---- HOOK sfx ----
add(kick(1.2, 40, 180, 22, 3.5), 0.03, gain=1.0); add(bandnoise(1.0, 60, 400) * np.exp(-np.arange(SR) / SR * 4), 0.03, gain=0.4)
add(kick(1.2, 40, 180, 22, 3.5), 0.47, gain=1.0); add(splash_sfx(), 0.47, gain=0.5)
for k in range(8): add(kick(0.3, 60, 120, 40, 14), 1.1 + (k + 0.5) / 6, pan=0.2 * (-1) ** k, gain=0.55)
add(whoosh(0.8, rev=True), 2.4, gain=0.35)
for k, tt in enumerate([2.45, 2.57, 2.69]): add(tom(120 - k * 15), tt, gain=0.8)
add(kick(1.5, 38, 200, 20, 2.5), 3.2, gain=1.0)
add(splash_sfx(), 3.95, gain=0.4)
# churn thumps in S3 (impacts after 15s)
for tt in IMP:
    if 18 < tt < 26: add(kick(0.3, 55, 90, 30, 12), tt, gain=0.4); add(splash_sfx()[:SR // 4], tt + 0.02, gain=0.15)
# whooshes at cuts
for c in CUTS:
    if c > 3: add(whoosh(0.45), c - 0.3, pan=0.3, gain=0.45)
# ---- MUSIC from 3.2s ----
start = 3.2; bar = 0.9
A = 220.0; pent = [A * 2 ** (s / 12) for s in [0, 3, 5, 7, 10, 12, 15]]
# drone pad
n = int((T - start + 1) * SR); t = np.arange(n) / SR
pad = np.zeros(n)
for f, a in [(110, 1), (164.8, 0.6), (220, 0.4), (329.6, 0.15)]:
    for d in (-0.6, 0.6): pad += a * np.sin(2 * np.pi * (f + d) * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t + f))
pad *= np.minimum(1, t / 1.5) * 0.05; add(pad, start, gain=1.0)
# gallop rhythm
k = 0; tt = start
while tt < T - 0.8:
    for j, (off, g) in enumerate([(0, 0.45), (0.13, 0.35), (0.26, 0.75)]):
        add(tom(85 if j == 2 else 105), tt + off, pan=(-0.2, 0.2, 0)[j], gain=g * 0.55)
    tt += bar / 2; k += 1
# melody (pentatonic motif), pluck
motif = [0, 2, 3, 4, 3, 2, 0, None, 4, 5, 4, 3, 2, 3, 0, None]
tt = start + bar * 2; i = 0
while tt < T - 1.5:
    m = motif[i % len(motif)]
    if m is not None: add(note(pent[m], 0.9), tt, pan=0.15, gain=0.09)
    tt += bar / 2; i += 1
# final swell + boom
add(whoosh(1.2, rev=True), 36.0, gain=0.3); add(kick(2.0, 36, 160, 18, 1.8), 37.0, gain=0.8)
mix = np.stack([L, R], 1)[: int(T * SR)]
fade = np.ones(len(mix)); fl = int(1.5 * SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade[:, None]
mix /= np.abs(mix).max() * 1.12
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok', T)
