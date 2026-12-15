# for the syllables the newest method misses, try the earlier one; keep whichever stays on the ink better
import json, numpy as np, cv2, sys
from multiprocessing import Pool
import split as A, split_v1 as B
def score(ch, r):
    m = A.ink(ch); m = cv2.dilate(m.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; worst = 1
    for med in r['medians']:
        P = np.array([[x * A.R, (900 - y) * A.R] for x, y in med])
        pts = np.concatenate([a + (b - a) * t[:, None] for a, b in zip(P[:-1], P[1:]) for t in [np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / 2)))]])
        worst = min(worst, float(np.mean([A.inside(m, p) for p in pts])))
    if any(not s for s in r['strokes']): worst = 0
    return worst
def job(ch, S, G):
    ra = A.split(ch, S, G)[0]; rb = B.split(ch, S, G)[0]
    sa = score(ch, ra) if ra else 0; sb = score(ch, rb) if rb else 0
    return (ra, sa) if sa >= sb else (rb, sb)
if __name__ == '__main__':
    gen = json.load(open('gen.json', encoding='utf-8')); grp = json.load(open('groups.json', encoding='utf-8'))
    out = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'split_new.json', encoding='utf-8'))
    fails = open('redo.txt', encoding='utf-8').read().strip() if len(sys.argv) > 1 else json.loads(open('check-all.txt', encoding='utf-8').read().split('\n', 1)[1])
    todo = [(ch, gen[ch], grp.get(ch)) for ch in fails]
    with Pool(7) as p: res = p.starmap(job, todo)
    left = {}
    for (ch, _, _), (r, sc) in zip(todo, res):
        out[ch] = r
        if sc < .9: left[ch] = round(sc, 2)
    json.dump(out, open('split.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(left, open('left.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(left), 'still below 0.9:', ''.join(left))
    print('below 0.6:', ''.join(c for c, v in left.items() if v < .6))
