import numpy as np, json, wave, sys
SR = 48000; meta = json.load(open(sys.argv[1])); T = meta['TOTAL']
N = int((T + 2) * SR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(3)
def tt(d): return np.arange(int(d * SR)) / SR
def add(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR); j = min(N, i + len(sig)); s = sig[:j - i] * gain; L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def band(d, lo, hi):
    n = max(2, int(d * SR)); x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)
def sweep(f0, f1, d, k):
    t = tt(d); f = f1 + (f0 - f1) * np.exp(-t * k); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def boom(): t = tt(1.4); return sweep(200, 38, 1.4, 22) * np.exp(-t * 3.2) + band(1.4, 40, 300) * np.exp(-t * 5) * 0.5 + band(1.4, 2000, 8000) * np.exp(-t * 90) * 0.3
def hit(): t = tt(0.5); return sweep(220, 60, 0.5, 35) * np.exp(-t * 9) + band(0.5, 800, 6000) * np.exp(-t * 40) * 0.5
def whoosh(d=0.45): t = tt(d); return band(d, 500, 7000) * np.sin(np.pi * t / d) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
def splash(): t = tt(0.8); return band(0.8, 1200, 10000) * np.exp(-t * 6) * (1 + 0.6 * np.sin(t * 140))
def pop(): t = tt(0.18); return np.sin(2 * np.pi * np.cumsum(500 + 900 * np.exp(-t * 40)) / SR) * np.exp(-t * 28)
def tick(): t = tt(0.06); return band(0.06, 2500, 9000) * np.exp(-t * 90)
def chime():
    t = tt(2.0); out = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (2 + i)) / (i + 1) for i, f in enumerate([1318.5, 1760, 2637, 3520])); return out
def tapestop(): t = tt(0.6); f = 300 * (1 - t / 0.6) ** 2 + 30; return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + band(0.6, 60, 1200) * 0.4) * (1 - t / 0.6)
def riser(d): t = tt(d); f = 200 + 1600 * (t / d) ** 2; return (band(d, 1000, 9000) * 0.6 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3) * (t / d) ** 2
def gallop(d, speed=1.0):
    out = np.zeros(int(d * SR) + SR); cyc = 0.42 / speed; k = 0; t0 = 0
    while t0 < d:
        for off, gn in [(0, 0.6), (0.07, 0.5), (0.15, 0.9)]:
            s = hit() * 0.0; t = tt(0.12); th = sweep(140, 70, 0.12, 40) * np.exp(-t * 30) + band(0.12, 200, 2500) * np.exp(-t * 50) * 0.6
            i = max(0, int((t0 + off + rng.uniform(-0.01, 0.01)) * SR)); out[i:i + len(th)] += th * gn
        t0 += cyc
    return out[:int(d * SR)]
def cart(d):
    out = np.zeros(int(d * SR) + SR); t0 = 0
    while t0 < d:
        t = tt(0.25); th = band(0.25, 120, 900) * np.exp(-t * 18) + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 20) * 0.5
        i = int(t0 * SR); out[i:i + len(th)] += th; t0 += 0.9
    t = tt(d); creak = np.sin(2 * np.pi * np.cumsum(420 + 60 * np.sin(2 * np.pi * 0.7 * t)) / SR) * (np.sin(2 * np.pi * 0.55 * t) > 0.85) * 0.12
    return out[:len(t)] + creak
def wind(d): t = tt(d); env = np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0); return band(d, 200, 1400) * env * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t))
def fire(d):
    t = tt(d); x = band(d, 300, 3000) * 0.25; cr = np.zeros_like(t)
    for _ in range(int(d * 18)): i = rng.integers(0, len(t) - 2000); cr[i:i + 600] += band(600 / SR, 2000, 9000) * rng.uniform(0.2, 0.8)
    return (x + cr) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
def water(d): t = tt(d); return band(d, 800, 6000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * t + np.sin(t * 13)))) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.6) * 0.5
def heart(d):
    out = np.zeros(int(d * SR) + SR); t0 = 0
    while t0 < d:
        for off, gn in [(0, 1.0), (0.22, 0.7)]:
            t = tt(0.25); th = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 6) + 40) / SR) * np.exp(-t * 18); i = int((t0 + off) * SR); out[i:i + len(th)] += th * gn
        t0 += 0.9
    return out[:int(d * SR)]
def cry(d):
    t = tt(d); seg = (t % 1.3) / 1.3; env = np.sin(np.pi * np.clip(seg / 0.85, 0, 1)) ** 0.7 * (seg < 0.85)
    f = 430 + 120 * np.sin(np.pi * seg) + 12 * np.sin(2 * np.pi * 6 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    v = sum(np.sin(ph * k) / k ** 1.3 for k in range(1, 7)); v = np.tanh(v * 1.5)
    return v * env * np.minimum(1, (d - t) / 0.4) * 0.5
def shh(): t = tt(1.1); return band(1.1, 2200, 9000) * np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** 1.5
def crack():
    t = tt(1.0); x = band(1.0, 300, 6000) * np.exp(-t * 7)
    for k in range(6): i = int(rng.uniform(0, 0.25) * SR); x[i:i + 800] += band(800 / SR, 1500, 9000) * np.exp(-np.arange(800) / 150) * 1.5
    return x + sweep(160, 50, 1.0, 10) * np.exp(-t * 5) * 0.8
def crowd(d):
    t = tt(d); x = sum(band(d, 300 + k * 120, 900 + k * 300) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.3 + k * 0.17) * t + k)) for k in range(4)) / 4
    return x * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.6)
G = {'boom': (boom, 0.9), 'hit': (hit, 0.7), 'whoosh': (whoosh, 0.5), 'splash': (splash, 0.5), 'pop': (pop, 0.35), 'tick': (tick, 0.15), 'chime': (chime, 0.25), 'tapestop': (tapestop, 0.6), 'shh': (shh, 0.5), 'crack': (crack, 0.8)}
for e in meta['SFX']:
    ty, at, gn, d = e['type'], e['t'], e['g'], e['d']
    if ty in G: f, base = G[ty]; add(f(), at, pan=rng.uniform(-0.25, 0.25), gain=base * gn)
    elif ty == 'gallop': add(gallop(d), at, gain=0.45 * gn)
    elif ty == 'riser': add(riser(d), at, gain=0.5 * gn)
    elif ty == 'cart': add(cart(d), at, pan=-0.2, gain=0.35 * gn)
    elif ty == 'wind': add(wind(d), at, gain=0.35 * gn)
    elif ty == 'fire': add(fire(d), at, gain=0.5 * gn)
    elif ty == 'water': add(water(d), at, gain=0.4 * gn)
    elif ty == 'crowd': add(crowd(d), at, gain=0.5 * gn)
    elif ty == 'heart': add(heart(d), at, gain=0.6 * gn)
    elif ty == 'cry': add(cry(d), at, pan=0.1, gain=0.25 * gn)
    else: print('unknown', ty)
mix = np.stack([L, R], 1)[:int(T * SR)]; fl = int(0.6 * SR); mix[-fl:] *= np.linspace(1, 0, fl)[:, None]
mix /= np.abs(mix).max() * 1.1
with wave.open(sys.argv[2], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok', T, len(meta['SFX']))
