import numpy as np, cv2
from HersheyFonts import HersheyFonts

def text_paths(text, height, font='scripts'):
    f = HersheyFonts(); f.load_default_font(font); f.normalize_rendering(height)
    segs = list(f.lines_for_text(text))
    # chain segments into polylines
    paths = []; cur = []
    for (x1, y1), (x2, y2) in segs:
        if cur and abs(cur[-1][0] - x1) < 1e-6 and abs(cur[-1][1] - y1) < 1e-6: cur.append((x2, y2))
        else:
            if cur: paths.append(cur)
            cur = [(x1, y1), (x2, y2)]
    if cur: paths.append(cur)
    out = []
    for p in paths:
        a = np.array(p, float); a[:, 1] = -a[:, 1]  # y down
        out.append(a)
    allp = np.concatenate(out); mn = allp.min(0); mx = allp.max(0)
    return [p - (mn + mx) / 2 for p in out], (mx - mn)

def resample(p, step=1.5):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if d[-1] < 1e-6: return p, d
    n = max(2, int(d[-1] / step)); s = np.linspace(0, d[-1], n)
    return np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], s

class LightText:
    """Light-painting text: multiple wobbly passes, bright core + bloom. Coordinates are layer-local."""
    def __init__(self, text, height, colors, size, center, passes=3, seed=4, font='scripts', wob=1.0):
        self.W, self.H = size; self.center = np.array(center, float)
        paths, self.extent = text_paths(text, height, font)
        rng = np.random.default_rng(seed)
        # which letter does each path belong to -> color by x position
        self.items = []; total = 0
        for p in paths:
            rp, s = resample(p)
            if len(rp) < 2: continue
            for k in range(passes):
                ph = rng.uniform(0, 6.28, 4); amp = height * (0.02 + 0.018 * k) * wob
                t = s / (height * 0.9)
                off = np.c_[amp * np.sin(t * 2.1 + ph[0]) + amp * 0.5 * np.sin(t * 5.3 + ph[1]), amp * np.sin(t * 1.7 + ph[2]) + amp * 0.5 * np.sin(t * 4.1 + ph[3])]
                q = rp + off + self.center
                self.items.append(dict(pts=q, start=total, length=s[-1], k=k))
            total += s[-1]
        self.total = total
        # letter colors by x fraction
        self.colors = colors
    def color_at(self, x):
        fx = (x - (self.center[0] - self.extent[0] / 2)) / self.extent[0]
        for edge, c in self.colors:
            if fx <= edge: return np.array(c, float)
        return np.array(self.colors[-1][1], float)
    def render(self, reveal=1.0, flicker=1.0, head=True):
        """returns float32 RGB layer (linear-ish, may exceed 1 in core)"""
        core = np.zeros((self.H, self.W, 3), np.float32)
        upto = reveal * self.total
        tip = None
        for it in self.items:
            if it['start'] >= upto: continue
            frac = min(1.0, (upto - it['start']) / max(it['length'], 1e-6)); n = max(2, int(len(it['pts']) * frac))
            pts = it['pts'][:n]
            col = self.color_at(pts[:, 0].mean()) * (1.0 if it['k'] == 0 else 0.75)
            cv2.polylines(core, [np.round(pts * 4).astype(np.int32)], False, tuple(float(c) for c in col), 2 if it['k'] == 0 else 1, cv2.LINE_AA, shift=2)
            if frac < 1 and it['k'] == 0: tip = pts[-1]
        out = core * 1.0
        for sig, gn in [(1.8, 1.3), (5.5, 0.85), (18, 0.55)]:
            out += cv2.GaussianBlur(core, (0, 0), sig) * gn
        if head and tip is not None and reveal < 1:
            cv2.circle(out, tuple(int(v) for v in tip), 7, (1.6, 1.6, 1.6), -1, cv2.LINE_AA)
            g = np.zeros_like(out); cv2.circle(g, tuple(int(v) for v in tip), 4, (3, 3, 3), -1); out += cv2.GaussianBlur(g, (0, 0), 14)
        return out * flicker
