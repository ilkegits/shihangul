# run after split.py / ensemble.py / nudge.py. 예 in NanumSquare Round, laid out by hand from the measured ink (R = 0.5 px per grid unit): the ring from the cutter,
# ㅖ's two ticks and two uprights at the font's own positions; outlines cut exactly as split.py does
import json, numpy as np, cv2
import split as A
R = A.R
out = json.load(open('split.json', encoding='utf-8'))
ring = [[301, 737], [218, 696], [162, 588], [154, 448], [195, 324], [272, 257], [358, 271], [426, 360], [451, 495], [426, 630], [358, 719], [301, 737]]   # the cutter's own ring (first pass)
meds = [ring, [[500, 594], [642, 594]], [[500, 390], [642, 390]], [[642, 766], [642, 86]], [[812, 790], [812, 44]]]
m = A.ink('예'); ys, xs = np.nonzero(m); px = np.stack([xs, ys], 1).astype(float)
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
out['예'] = {'strokes': strokes, 'medians': meds}
json.dump(out, open('split.json', 'w', encoding='utf-8'), ensure_ascii=False); print('ok')
