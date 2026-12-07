import sys, numpy as np, cv2
sys.path.insert(0, sys.argv[1]); from lighttext import LightText
GREEN = (0.72, 1.0, 0.62); WHITE = (0.95, 0.97, 1.0)
rows = []
for font, h in [('futural', 92), ('scripts', 120), ('cursive', 115)]:
    lt = LightText('airag_brand', h, [(0.47, GREEN), (1.0, WHITE)], (720, 260), (360, 130), font=font)
    img = lt.render(1.0); print(font, lt.extent)
    rows.append(np.clip(img[..., ::-1], 0, 1) ** (1/1.1) * 255)
cv2.imwrite(sys.argv[2], np.vstack(rows).astype(np.uint8))
