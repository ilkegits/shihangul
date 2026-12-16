# 0.1.49 (ilkem: "I don't want to see any cut-offs of the strokes ... It should just be a straight line", and "I can see the font
# being pixely"): re-cuts every stroke file in hangul/ from the font's own vector outlines, with straight joints.
#
# split.py traced a 512 px picture of each syllable (half a pixel per grid unit), so edges stepped, and it gave every ink
# pixel to the nearest stroke line, so where two strokes meet the cut ran diagonally (a mitre). Here:
#   - the syllable's outline comes straight from the font (curves flattened finely), so edges are smooth;
#   - each stroke's old piece only says which stroke owns which ink; every stroke is then grown to its full natural
#     shape (dents where another stroke cut in are closed, ends are carried on through a joint as a straight bar);
#   - where two full shapes overlap, one stroke owns the overlap: a stroke that runs through the joint (the upright of
#     ㅏ, ㅓ, the top bar of ㅈ, the first leg of ㅅ) keeps it whole; at a corner where both strokes end (ㄷ, ㄹ, ㅁ) the
#     earlier stroke keeps it. The other stroke then stops flat against the owner's edge: a straight cut.
# Medians stay as they are (they are what the writing is judged on).
#
#   python straight.py [hangul_dir] [chars]     e.g. python straight.py ../../hangul 사람
import json, os, re, sys, math
from multiprocessing import Pool
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.validation import make_valid
from shapely import affinity

FONT = 'C:/Users/ilkem/.shicards/nanum-sq-round/NanumSquareRoundB.ttf'
K, CX, CY = 0.965, 461, 317          # as split.py: font units -> grid (x 512 + (fx-CX)K, y 388 + (fy-CY)K)
HAIR = 1.2                           # each stroke reaches this far (grid units) under its neighbours: no seam between them

_font = None
def font():
    global _font
    if _font is None:
        f = TTFont(FONT); _font = (f.getGlyphSet(), f.getBestCmap())
    return _font

class Flat(BasePen):   # the glyph's contours as fine polylines in grid units
    def __init__(self, gs):
        super().__init__(gs); self.cs = []; self.cur = None
    def tr(self, p): return (512 + (p[0] - CX) * K, 388 + (p[1] - CY) * K)
    def _moveTo(self, p): self.cur = [self.tr(p)]; self.last = p
    def _lineTo(self, p): self.cur.append(self.tr(p)); self.last = p
    def _qCurveToOne(self, c, p):
        a = self.last; n = max(2, int(math.dist(a, c) + math.dist(c, p)) // 3)
        for i in range(1, n + 1):
            t = i / n; u = 1 - t
            self.cur.append(self.tr((u * u * a[0] + 2 * u * t * c[0] + t * t * p[0], u * u * a[1] + 2 * u * t * c[1] + t * t * p[1])))
        self.last = p
    def _curveToOne(self, c1, c2, p):
        a = self.last; n = max(2, int(math.dist(a, c1) + math.dist(c1, c2) + math.dist(c2, p)) // 3)
        for i in range(1, n + 1):
            t = i / n; u = 1 - t
            self.cur.append(self.tr(tuple(u**3 * a[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t**3 * p[k] for k in (0, 1))))
        self.last = p
    def _closePath(self):
        if self.cur and len(self.cur) > 2: self.cs.append(self.cur)
        self.cur = None
    _endPath = _closePath

def glyph(ch):
    gs, cmap = font(); pen = Flat(gs); gs[cmap[ord(ch)]].draw(pen)
    outer, holes = [], []
    for c in pen.cs:
        p = make_valid(Polygon(c))
        if p.is_empty: continue
        a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]))
        (holes if a > 0 else outer).append(p)   # TrueType: outer contours run clockwise (y up)
    g = unary_union(outer)
    if holes: g = g.difference(unary_union(holes))
    return g.buffer(0)

def parse(d):   # an old stroke path (M..L..Z, polylines) -> shape, even-odd
    shp = None
    for sub in re.findall(r'M[^M]*', d):
        nums = list(map(float, re.findall(r'-?\d+(?:\.\d+)?', sub)))
        pts = list(zip(nums[0::2], nums[1::2]))
        if len(pts) < 3: continue
        p = make_valid(Polygon(pts)).buffer(0)
        shp = p if shp is None else shp.symmetric_difference(p)
    return shp if shp is not None else Polygon()

def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    return [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon) and not p.is_empty] + \
           [q for p in getattr(g, 'geoms', []) if not isinstance(p, Polygon) for q in polys(p)]

def area_only(g): return unary_union(polys(g)) if not g.is_empty else Polygon()

def walk_back(m, b):   # the point b units back from the median's end, and the direction there (pointing out of the end)
    acc = 0
    for i in range(len(m) - 1, 0, -1):
        (x1, y1), (x0, y0) = m[i], m[i - 1]; L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6: continue
        u = ((x1 - x0) / L, (y1 - y0) / L)
        if acc + L >= b: t = b - acc; return (x1 - u[0] * t, y1 - u[1] * t), u
        acc += L
    (x1, y1), (x0, y0) = m[-1], m[0]; L = math.hypot(x1 - x0, y1 - y0) or 1
    return (x0, y0), ((x1 - x0) / L, (y1 - y0) / L)

def mlen(m): return sum(math.dist(a, b) for a, b in zip(m, m[1:]))

def extend(piece, m, T, allow):   # the stroke carried on straight through the joint at the median's end m[-1]
    if len(m) < 2 or mlen(m) < 4: return Polygon()
    b = min(T, 0.45 * mlen(m))
    c, u = walk_back(m, b); v = (-u[1], u[0])
    slab = Polygon([(c[0] + v[0] * s + u[0] * t, c[1] + v[1] * s + u[1] * t) for s, t in ((-2 * T, -3), (2 * T, -3), (2 * T, 3), (-2 * T, 3))])
    cut = [p for p in polys(piece.intersection(slab))]
    if not cut: return Polygon()
    cut = min(cut, key=lambda p: p.distance(Point(c)))
    ws = [(x - c[0]) * v[0] + (y - c[1]) * v[1] for x, y in cut.exterior.coords]
    w0, w1 = min(ws), max(ws)
    if w1 - w0 < 4: return Polygon()
    L = b + 1.6 * T
    rect = Polygon([(c[0] + v[0] * w + u[0] * s, c[1] + v[1] * w + u[1] * s) for w, s in ((w0, 0), (w1, 0), (w1, L), (w0, L))])
    e = rect.intersection(allow)
    keep = [p for p in polys(e) if p.distance(piece) < 1]
    return unary_union(keep) if keep else Polygon()

def near_end(O, m, T):
    return min(O.distance(Point(m[0])), O.distance(Point(m[-1]))) < 0.5 * T

def path(g):
    out = ''
    for p in polys(g):
        p = orient(p, 1.0)
        for ring in [p.exterior] + list(p.interiors):
            cs = list(ring.coords)[:-1]
            if len(cs) < 3: continue
            out += 'M' + 'L'.join(f'{round(x, 1):g} {round(y, 1):g}' for x, y in cs) + 'Z'
    return out

def straighten(ch, data):
    G = glyph(ch)
    meds = data['medians']; n = len(meds)
    P = [area_only(make_valid(parse(d)).buffer(2.5, join_style=2).intersection(G)) if d else Polygon() for d in data['strokes']]
    T = max(40.0, min(120.0, 2 * G.area / max(1, G.length)))
    touch = [[j for j in range(n) if j != k and not P[j].is_empty and not P[k].is_empty and P[j].distance(P[k]) < 2] for k in range(n)]
    full = []
    for k in range(n):
        if P[k].is_empty: full.append(P[k]); continue
        allow = unary_union([P[k]] + [P[j] for j in touch[k]])
        r = 0.7 * T
        closed = P[k].buffer(r, quad_segs=16).buffer(-r, quad_segs=16).intersection(allow)
        ext = [extend(P[k], meds[k], T, allow), extend(P[k], meds[k][::-1], T, allow)]
        full.append(area_only(unary_union([P[k], closed] + ext).intersection(G)))
    own = {}   # (j,k) j<k -> the stroke that keeps the overlap
    for k in range(n):
        for j in touch[k]:
            if j > k or (j, k) in own: continue
            a, b = (j, k) if j < k else (k, j)
            O = full[a].intersection(full[b])
            if O.area < 1: own[(a, b)] = a; continue
            ea, eb = near_end(O, meds[a], T), near_end(O, meds[b], T)
            own[(a, b)] = b if (ea and not eb) else a   # a ends against b's side: b runs through and keeps it
    fin = []
    for k in range(n):
        f = full[k]
        for j in touch[k]:
            o = own[(min(j, k), max(j, k))]
            if o == j: f = f.difference(full[j])
        fin.append(area_only(f))
    # crumbs (under a stroke's width squared / 40) go back to whoever had them, and any ink left over goes to its old owner
    for k in range(n):
        ps = polys(fin[k]); big = [p for p in ps if p.area >= T * T / 40]
        if not big and ps: big = [max(ps, key=lambda p: p.area)]
        fin[k] = unary_union(big) if big else Polygon()
    left = area_only(G.difference(unary_union([f for f in fin if not f.is_empty])))
    for p in polys(left):
        if p.area < 0.05: continue
        k = max(range(n), key=lambda k: (p.buffer(1.5).intersection(fin[k]).length if not fin[k].is_empty else 0, p.intersection(P[k]).area))
        fin[k] = unary_union([fin[k], p])
    strokes = []
    for k in range(n):
        f = fin[k]
        if f.is_empty: return None, f'empty stroke {k}'
        f = area_only(f.buffer(HAIR, join_style=2).intersection(G)).simplify(0.12, preserve_topology=True)
        strokes.append(path(f))
    cover = unary_union([parse(s) for s in strokes])
    miss = G.difference(cover).area / G.area
    if miss > 0.004: return None, f'ink left out {miss:.3%}'
    return {'strokes': strokes, 'medians': meds}, None

def job(a):
    f, ch = a
    data = json.load(open(f, encoding='utf-8'))
    try: out, err = straighten(ch, data)
    except Exception as e: out, err = None, repr(e)
    return f, ch, out, err

if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'hangul')
    only = sys.argv[2] if len(sys.argv) > 2 else None
    dst = sys.argv[3] if len(sys.argv) > 3 else root
    todo = []
    for fn in sorted(os.listdir(root)):
        if not fn.endswith('.json'): continue
        ch = chr(int(fn[:-5], 16))
        if only and ch not in only: continue
        todo.append((os.path.join(root, fn), ch))
    bad = {}
    with Pool(7) as pool:
        for f, ch, out, err in pool.imap_unordered(job, todo, chunksize=8):
            if err: bad[ch] = err; continue
            json.dump(out, open(os.path.join(dst, os.path.basename(f)), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(todo) - len(bad), 'done,', len(bad), 'kept as they were')
    if bad: print(json.dumps(bad, ensure_ascii=False, indent=0))
