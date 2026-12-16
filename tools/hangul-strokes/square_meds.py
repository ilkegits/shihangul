# 0.1.53: stroke lines with right-angle corners (ilkem: the ㄹ arrow "doesn't go straight down as it should").
#
# The centre line of a rounded font bends round every corner, so a walked median cuts ㄹ's, ㄴ's, ㅁ's corners at a slant,
# and a short leg (the bottom ㄹ's upright) became one slanted line. Where the stroke's template is level and upright legs
# only (ㄱ ㄴ ㄷ ㄹ ㅁ ㅂ ㅋ ㅌ ㅍ, the vowels' bars), each leg is put on the middle of its own bar of ink (measured across
# the bar halfway along it) and the legs meet in sharp corners. Only medians change; the outlines stay as they are.
#
#   python square_meds.py gen.json hangul_dir [chars]
import json, os, sys
import numpy as np
from shapely.geometry import LineString
import straight as ST

def legs_of(T):   # template points (100-box, y down) -> ['H'|'V', ...] or None when any part is a curve or slant
    V = [T[0]]
    for p in T[1:]:
        if np.hypot(p[0] - V[-1][0], p[1] - V[-1][1]) > 1e-6: V.append(p)
    out = []
    for a, b in zip(V[:-1], V[1:]):
        if abs(a[1] - b[1]) < 1e-6: k = 'H'
        elif abs(a[0] - b[0]) < 1e-6: k = 'V'
        else: return None
        if out and out[-1] == k: continue
        out.append(k)
    return out or None

def across(G, k, along, c, r):   # middle of the bar of ink crossing the line at `along`, nearest to c; None if not bar-wide
    L = 2000
    if k == 'H': seg = LineString([(along, c - 6 * r), (along, c + 6 * r)])   # level leg: a vertical cut gives its y
    else: seg = LineString([(c - 6 * r, along), (c + 6 * r, along)])           # upright leg: a level cut gives its x
    X = seg.intersection(G)
    parts = [X] if X.geom_type == 'LineString' else list(getattr(X, 'geoms', []))
    best = None
    for p in parts:
        if p.is_empty or p.geom_type != 'LineString': continue
        cs = np.array(p.coords); v = cs[:, 1] if k == 'H' else cs[:, 0]; lo, hi = v.min(), v.max()
        if lo - 2 <= c <= hi + 2 or best is None or min(abs(lo - c), abs(hi - c)) < best[0]:
            d = 0 if lo - 2 <= c <= hi + 2 else min(abs(lo - c), abs(hi - c))
            if best is None or d < best[0]: best = (d, lo, hi)
    if best is None or best[0] > r: return None
    _, lo, hi = best
    if abs((hi - lo) - 2 * r) > .3 * 2 * r: return None   # cut through a joint or a round end: not a clean bar here
    return (lo + hi) / 2

def square(M, legs, G, r):
    M = np.array(M, float)
    if len(M) < 2: return None
    n = len(legs)
    # first guess of each leg's fixed coordinate: the first leg from the start, the last from the end, middle ones from the vertices
    coord = [None] * n
    fix = lambda k, p: p[1] if k == 'H' else p[0]
    alo = lambda k, p: p[0] if k == 'H' else p[1]
    coord[0] = fix(legs[0], M[0]); coord[-1] = fix(legs[-1], M[-1])
    for i in range(1, n - 1): coord[i] = float(np.median([fix(legs[i], p) for p in M[1:-1]])) if len(M) > 2 else coord[0]
    for _ in range(2):
        # corners from the current guess
        def corners():
            C = []
            for i in range(n - 1):
                if legs[i] == legs[i + 1]: return None
                C.append((coord[i + 1], coord[i]) if legs[i] == 'H' else (coord[i], coord[i + 1]))
            return C
        C = corners()
        if C is None: return None
        pts = [M[0]] + [np.array(c) for c in C] + [M[-1]]
        for i in range(n):
            a, b = alo(legs[i], pts[i]), alo(legs[i], pts[i + 1])
            if abs(b - a) < 1.2 * r: continue   # too short to measure across cleanly
            m = across(G, legs[i], (a + b) / 2, coord[i], r)
            if m is not None: coord[i] = m
    C = corners()
    if C is None: return None
    s = M[0].copy(); e = M[-1].copy()
    if legs[0] == 'H': s[1] = coord[0]
    else: s[0] = coord[0]
    if legs[-1] == 'H': e[1] = coord[-1]
    else: e[0] = coord[-1]
    out = [s] + [np.array(c) for c in C] + [e]
    # a leg must still run the way its template does (a corner guess past the end would fold it back)
    for i in range(n):
        a, b = out[i], out[i + 1]
        if np.hypot(*(b - a)) < 1: return None
    if np.abs(np.array(out) - np.array([M[0]] * len(out))).max() > 1500: return None
    return [[int(round(x)), int(round(y))] for x, y in out]

def run(ch, T, path):
    d = json.load(open(path, encoding='utf-8'))
    if len(d['medians']) != len(T): return 0
    G = None; changed = 0
    for k, (M, Tk) in enumerate(zip(d['medians'], T)):
        legs = legs_of(Tk)
        if not legs: continue
        if G is None:
            G = ST.glyph(ch); Gin = G.buffer(-.45 * 41)   # the middle part of the ink: a line there is well inside its bar
            # the font's line half width, from the ink's area and length (even pen): measured on a known bar below when possible
            r = 41.0
        new = square(M, legs, G, r)
        if new and new != M:
            # keep it only if it stays near the old line (no leg jumped onto another bar)
            # and that runs on the ink all the way (a curved leg, ㄲ's beside a vowel, is not a corner)
            NL = LineString(new)
            if max(LineString(M).distance(NL.interpolate(f, normalized=True)) for f in np.linspace(0, 1, 21)) < 1.6 * r \
                    and all(Gin.contains(NL.interpolate(f, normalized=True)) for f in np.linspace(0, 1, 60)):
                d['medians'][k] = new; changed += 1
    if changed: json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return changed

if __name__ == '__main__':
    gen, root = sys.argv[1:3]; only = sys.argv[3] if len(sys.argv) > 3 else None
    gen = json.load(open(gen, encoding='utf-8')); tot = files = 0
    for f in sorted(os.listdir(root)):
        if not f.endswith('.json'): continue
        ch = chr(int(f[:-5], 16))
        if ch not in gen or (only and ch not in only): continue
        c = run(ch, gen[ch], os.path.join(root, f)); tot += c; files += c > 0
    print(tot, 'lines squared in', files, 'files')
