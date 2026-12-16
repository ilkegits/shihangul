# run after hand_ye.py. 혹 in NanumSquare Round, laid out by hand from the measured ink (px at R = 0.5; grid x = 2px, y = 900 - 2px)
import json, math, numpy as np, cv2
import split as A
R = A.R
out = json.load(open('split.json', encoding='utf-8'))
cx, cy, rx, ry = 253, 189.5, 108, 37.5   # the ring's centre line, in px
ring = [[round(2 * (cx - rx * math.sin(t))), round(900 - 2 * (cy - ry * math.cos(t)))] for t in np.linspace(0, 2 * math.pi, 13)]
meds = [[[506, 840], [506, 772]], [[206, 732], [806, 732]], ring, [[506, 400], [506, 330]], [[140, 288], [874, 288]], [[240, 146], [752, 146], [752, -30]]]
m = A.ink('혹'); ys, xs = np.nonzero(m); px = np.stack([xs, ys], 1).astype(float)
Ps = [np.array([[x * R, (900 - y) * R] for x, y in md], float) for md in meds]
D = np.stack([A.seg_dist(px, P) for P in Ps], 1); lab = D.argmin(1)
L = np.full(m.shape, -1, int); L[ys, xs] = lab
strokes = []
for s in range(len(Ps)):
    reg = (L == s).astype(np.uint8)
    reg = cv2.dilate(reg, np.ones((3, 3), np.uint8), iterations=1) & m.astype(np.uint8)
    cs, _ = cv2.findContours(reg, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); d = ''
    for c in cs:
        if cv2.contourArea(c) < 3: continue
        c = cv2.approxPolyDP(c, 0.6, True)[:, 0, :]
        d += 'M' + 'L'.join(f'{round(x / R)} {round(900 - y / R)}' for x, y in c) + 'Z'
    strokes.append(d)
assert all(strokes)
out['혹'] = {'strokes': strokes, 'medians': meds}
json.dump(out, open('split.json', 'w', encoding='utf-8'), ensure_ascii=False); print('ok')
