# how well each stroke file's centre lines (medians) explain the syllable's ink, from the font's own outline:
#   bare: share of ink farther than 0.75 stroke widths from every median (a part with no stroke of its own, like ㅎ's bar)
#   twin: a median that mostly runs on top of another one (two strokes for one bar)
#   off:  a median that leaves the ink
#   python audit.py [hangul_dir] [chars]  -> audit.json
import json, os, sys
from multiprocessing import Pool
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import straight as S

def audit(a):
    f, ch = a
    d = json.load(open(f, encoding='utf-8')); G = S.glyph(ch)
    T = max(40.0, min(120.0, 2 * G.area / max(1, G.length)))
    L = [LineString(m) if len(m) > 1 else Point(m[0]) for m in d['medians']]
    cover = unary_union([l.buffer(0.75 * T) for l in L])
    bare = G.difference(cover).area / G.area
    twin = []
    for k, l in enumerate(L):
        if l.length < 1: continue
        others = unary_union([L[j].buffer(0.3 * T) for j in range(len(L)) if j != k]) if len(L) > 1 else None
        if others is not None and l.intersection(others).length > 0.6 * l.length: twin.append(k)
    off = [k for k, l in enumerate(L) if l.length > 1 and l.difference(G.buffer(0.15 * T)).length > 0.15 * l.length]
    return ch, round(bare, 4), twin, off

if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '../../hangul'
    only = sys.argv[2] if len(sys.argv) > 2 else None
    todo = [(os.path.join(root, fn), chr(int(fn[:-5], 16))) for fn in sorted(os.listdir(root)) if fn.endswith('.json')]
    if only: todo = [t for t in todo if t[1] in only]
    with Pool(7) as p: res = p.map(audit, todo, chunksize=16)
    json.dump({ch: [b, t, o] for ch, b, t, o in res}, open('audit.json', 'w', encoding='utf-8'), ensure_ascii=False)
    for th in (.01, .02, .04, .08): print('bare >', th, sum(1 for r in res if r[1] > th))
    print('twin', sum(1 for r in res if r[2]), 'off', sum(1 for r in res if r[3]))
    print('any (bare>.02 or twin or off)', sum(1 for r in res if r[1] > .02 or r[2] or r[3]), 'of', len(res))
