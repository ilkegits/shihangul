import json, sys, numpy as np, split
d = json.load(open('split.json', encoding='utf-8')); gen = json.load(open('gen.json', encoding='utf-8'))
bad = {}
for ch, r in d.items():
    m = split.ink(ch); import cv2; m = cv2.dilate(m.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0   # within about half a stroke of the ink
    for k, med in enumerate(r['medians']):
        P = np.array([[x * split.R, (900 - y) * split.R] for x, y in med])
        pts = np.concatenate([a + (b - a) * t[:, None] for a, b in zip(P[:-1], P[1:]) for t in [np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / 2)))]])
        on = np.mean([split.inside(m, p) for p in pts])
        if on < .9: bad.setdefault(ch, []).append((k, round(float(on), 2)))
print(len(bad), 'of', len(d)); print(json.dumps(bad, ensure_ascii=False))
