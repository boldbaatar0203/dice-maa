import sys, json, numpy as np, cv2, subprocess
sys.path.insert(0, sys.argv[1]); from lighttext import LightText
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
SRC, MODEL, AUDIO, OUT, MODE = sys.argv[2:7]
cap = cv2.VideoCapture(SRC); FPS = cap.get(cv2.CAP_PROP_FPS); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
N = len(frames); H, W = frames[0].shape[:2]; print('frames', N, W, H, FPS, flush=True)
END = int(12.08 * FPS)  # outro (CapCut) starts after this
# ---- segmentation ----
opts = vision.ImageSegmenterOptions(base_options=mpt.BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True, output_category_mask=False)
seg = vision.ImageSegmenter.create_from_options(opts); masks = []
for i, f in enumerate(frames):
    if i > END: masks.append(np.zeros((H, W), np.float32)); continue
    r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), int(i * 1000 / FPS))
    bgc = r.confidence_masks[0].numpy_view().astype(np.float32)
    m = 1.0 - bgc; m = cv2.resize(m, (W, H)) if m.shape != (H, W) else m
    masks.append(np.clip(m, 0, 1))
print('seg done', flush=True)
# ---- camera tracking (frame0 -> frame t) ----
Ms = [np.eye(3)]; prev = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
for i in range(1, N):
    cur = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
    if i > END: Ms.append(Ms[-1]); prev = cur; continue
    bgmask = ((masks[i - 1] < 0.2).astype(np.uint8)); bgmask = cv2.erode(bgmask, np.ones((25, 25), np.uint8)); bgmask[int(H * 0.55):] = 0
    p0 = cv2.goodFeaturesToTrack(prev, 400, 0.01, 12, mask=bgmask * 255)
    A = None
    if p0 is not None and len(p0) > 12:
        p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, p0, None, winSize=(21, 21), maxLevel=3)
        g0 = p0[st[:, 0] == 1]; g1 = p1[st[:, 0] == 1]
        if len(g0) > 10: A, inl = cv2.estimateAffinePartial2D(g0, g1, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    A3 = np.eye(3) if A is None else np.vstack([A, [0, 0, 1]])
    Ms.append(A3 @ Ms[-1]); prev = cur
print('tracking done; final shift', Ms[END][:2, 2].round(1), 'scale', np.sqrt(abs(np.linalg.det(Ms[END][:2, :2]))).round(3), flush=True)
GREEN = (0.72, 1.0, 0.62); WHITE = (0.95, 0.97, 1.0)
def make(cy): return LightText('airag_brand', 86, [(0.47, GREEN), (1.0, WHITE)], (W, H), (W / 2, cy), font='futural')
def warp(img, M): return cv2.warpAffine(img, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
# ---- choose lowest placement with clearance from all people ----
best = None
for cy in ([int(sys.argv[7])] if len(sys.argv) > 7 else range(260, 100, -6)):
    lt = make(cy); full = lt.render(1.0); alpha = (full.max(2) > 0.06).astype(np.float32)
    alpha = cv2.dilate(alpha, np.ones((19, 19), np.uint8))  # ~9px clearance
    worst = 0
    for i in range(0, END + 1, 3):
        a = warp(alpha, Ms[i]); worst = max(worst, float((a * (masks[i] > 0.35)).sum()))
        if worst > 0: break
    print('cy', cy, 'overlap', worst, flush=True)
    if worst == 0: best = cy; break
print('chosen cy', best, flush=True)
json.dump({'cy': best}, open(OUT + '.json', 'w'))
if MODE == 'probe': sys.exit()
lt = make(best); full = lt.render(1.0)
T0, T1 = 0.35, 2.6  # write-on
rng = np.random.default_rng(1); flick = np.convolve(rng.normal(0, 1, N + 20), np.ones(8) / 8, 'same')[:N]
ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', AUDIO, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
maxov = 0
for i, f in enumerate(frames):
    t = i / FPS
    if i <= END + 6:
        rev = np.clip((t - T0) / (T1 - T0), 0, 1)
        layer = full if rev >= 1 else lt.render(rev ** 0.9)
        fade = np.clip((END + 6 - i) / 6, 0, 1) * np.clip((t - T0) / 0.15, 0, 1) if rev > 0 else 0
        k = (1 + 0.035 * flick[i]) * fade
        if k > 0:
            L = warp(layer, Ms[min(i, END)]) * k
            L = cv2.GaussianBlur(L, (0, 0), 0.6)
            vis = 1.0 - masks[min(i, END)]; vis = cv2.GaussianBlur(vis, (0, 0), 1.5)
            maxov = max(maxov, float(((L.max(2) > 0.06) & (masks[min(i, END)] > 0.35)).sum()))
            L = L * vis[..., None]
            bg = f.astype(np.float32) / 255.0
            Lb = L[..., ::-1]
            out = 1.0 - (1.0 - bg) * (1.0 - np.clip(Lb, 0, 1)) + np.clip(Lb - 1, 0, None) * 0.25
            f = np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)
    ff.stdin.write(f.tobytes())
ff.stdin.close(); ff.wait()
print('done; max overlap px with person', maxov, flush=True)
