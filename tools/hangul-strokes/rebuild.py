# 0.1.51: every stroke file rebuilt from the font's centre lines.
#
# split.py fitted the app's stroke template (HG.compose: which strokes, in which order and direction) onto a coarse picture
# of the font, and in about a quarter of the syllables a stroke landed on the wrong ink: ㅎ's bar had no line of its own (its
# line sat on the ring), ㅗ's tick next to ㅎ sat on the ring, ㅂ's second upright was missing while ㅏ's upright got two.
# NanumSquare Round is drawn with one even line width, so the font's own centre lines (the skeleton of the exact outline)
# are clean. Here:
#   1. the outline comes from the font's vectors (straight.glyph), drawn at one pixel per grid unit, and skeletonised;
#   2. the template is laid over it (a box fit, then each letter moved and scaled on its own until it lies on the skeleton);
#   3. each stroke's median is the cheapest walk along the skeleton from its start to its end, where every step costs more
#      the farther it is from the template stroke (rings: two halves, so the walk goes round the right way);
#   4. each stroke's outline is the ink within half a line width of its median, carried on through joints, and where two
#      strokes overlap one keeps the overlap (as straight.py: the stroke running through a joint keeps it; at a corner where
#      both end, the earlier one): every joint is a straight cut. At a corner (two strokes ending at right angles: ㄷ, ㄹ, ㅁ,
#      ㅂ) the lines are carried straight into the corner instead of round the skeleton's bend, and the cut is one straight line
#      at the earlier stroke's inner edge, so it keeps the whole corner;
#   5. checks: every bit of skeleton has one stroke on it, no two medians share a bar, no median strays from its template.
# A syllable that fails a check is listed in rebuild-report.json; straight.py then re-cuts its old file.
#
#   python rebuild.py gen.json groups.json hangul_dir out_dir [chars]
import json, os, sys, math, heapq
import numpy as np, cv2
from multiprocessing import Pool
from skimage.morphology import skeletonize
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import straight as ST

N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

def gen_grid(S):   # builder's 100-box (y down) -> grid (y up)
    return [np.array([[(6 + x * .88) * 10.24, 900 - (6 + y * .88) * 10.24] for x, y in P], float) for P in S]

def raster(G):   # 1 px per grid unit, y down
    m = np.zeros((1024, 1024), np.uint8)
    for p in ST.polys(G):
        rings = [p.exterior] + list(p.interiors)
        cv2.fillPoly(m, [np.round(np.array([(x, 900 - y) for x, y in r.coords]) * 16).astype(np.int32) for r in rings], 1, lineType=cv2.LINE_8, shift=4)
    return m

def seg_dist(px, P):
    d = np.full(len(px), 1e9)
    if len(P) == 1: return np.hypot(*(px - P[0]).T)
    for a, b in zip(P[:-1], P[1:]):
        ab = b - a; L = (ab ** 2).sum()
        t = np.clip(((px - a) @ ab) / L, 0, 1) if L > 0 else np.zeros(len(px))
        d = np.minimum(d, np.hypot(*(px - (a + t[:, None] * ab)).T))
    return d

def skeleton(m, h):
    sk = skeletonize(m > 0)
    on = set(zip(*np.nonzero(sk)))   # (row, col)
    nb = lambda p: [(p[0] + a, p[1] + b) for a, b in N8 if (p[0] + a, p[1] + b) in on]
    for _ in range(3):   # spurs: short branches from an end to a junction
        ends = [p for p in on if len(nb(p)) == 1]; cut = False
        for e in ends:
            path = [e]; prev = None; cur = e
            while True:
                ns = [q for q in nb(cur) if q != prev and q not in path]
                if len(nb(cur)) >= 3 and cur != e: path.pop(); break
                if len(ns) != 1: path = None if not ns else path; break
                prev, cur = cur, ns[0]; path.append(cur)
                if len(path) > 1.1 * h: path = None; break
            if path and len(path) < 1.1 * h and len(path) < len(on) / 3:
                for q in path: on.discard(q)
                cut = True
        if not cut: break
    return on, nb

def dijkstra(on, nb, src, dst, cost):
    best = {src: 0.0}; par = {src: None}; pq = [(0.0, src)]
    while pq:
        c, p = heapq.heappop(pq)
        if p == dst: break
        if c > best.get(p, 1e18): continue
        for q in nb(p):
            w = (1.4142 if q[0] != p[0] and q[1] != p[1] else 1.0) * (cost[q] + cost[p]) / 2
            if c + w < best.get(q, 1e18): best[q] = c + w; par[q] = p; heapq.heappush(pq, (c + w, q))
    if dst not in par: return None
    out = []; p = dst
    while p is not None: out.append(p); p = par[p]
    return out[::-1]

def boxfit(Ps, G_, g, Kg, h, guard=False):
    A = np.concatenate([P for P, gg in zip(Ps, G_) if gg == g]); a0, a1, k0, k1 = A.min(0), A.max(0), Kg.min(0), Kg.max(0)
    # guard: the ink must be about the letter's size (in 에 the only ink all ㅔ's own is its right bar; ㅔ must not shrink onto it)
    if guard and any(a1[ax] - a0[ax] > 2 * h and not .5 <= (k1[ax] - k0[ax]) / (a1[ax] - a0[ax]) <= 2 for ax in (0, 1)): return
    for k in range(len(Ps)):
        if G_[k] != g: continue
        Q = Ps[k].copy()
        for ax in (0, 1):
            if a1[ax] - a0[ax] > 2 * h and k1[ax] - k0[ax] > 2 * h: Q[:, ax] = k0[ax] + (Q[:, ax] - a0[ax]) / (a1[ax] - a0[ax]) * (k1[ax] - k0[ax])
            else: Q[:, ax] = Q[:, ax] - (a0[ax] + a1[ax]) / 2 + (k0[ax] + k1[ax]) / 2
        Ps[k] = Q

def samp(P): return np.concatenate([a + (b - a) * t[:, None] for a, b in zip(P[:-1], P[1:]) for t in [np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / 6)))]]) if len(P) > 1 else P

def fit_axes(A, B, h, lo=.8, hi=1.25):
    sc = np.ones(2); tr = np.zeros(2)
    if len(A) >= 4:
        for ax in (0, 1):
            if np.ptp(A[:, ax]) > 3 * h:
                a_, b_ = np.polyfit(A[:, ax], B[:, ax], 1); sc[ax] = float(np.clip(a_, lo, hi)); tr[ax] = (B[:, ax] - sc[ax] * A[:, ax]).mean()
            else: tr[ax] = (B[:, ax] - A[:, ax]).mean()
    return sc, tr

def register(Ps, G_, K, comp, h, old=None, share=.85):   # template polylines (grid) onto skeleton points K (grid)
    allp = np.concatenate(Ps); lo, hi = allp.min(0), allp.max(0); klo, khi = K.min(0), K.max(0)
    Ps = [klo + (P - lo) / np.maximum(hi - lo, 1) * (khi - klo) for P in Ps]   # 1. the whole template onto the whole skeleton
    groups = sorted(set(G_)); nc = comp.max() + 1
    if old is not None and len(old) == len(Ps):   # 2. each letter onto the old file's lines for it (they sit near the right ink)
        for g in groups: boxfit(Ps, G_, g, np.concatenate([np.array(o, float) for o, gg in zip(old, G_) if gg == g]), h)
    # 3. which pieces of ink belong to which letter: each skeleton point votes for the letter whose template is nearest
    T = {g: np.concatenate([samp(P) for P, gg in zip(Ps, G_) if gg == g]) for g in groups}
    near = np.stack([cKDTree(T[g]).query(K)[0] for g in groups], 1).argmin(1)
    cg = {g: [] for g in groups}; pure = {}
    for c in range(nc):
        v = np.bincount(near[comp == c], minlength=len(groups)) / max(1, (comp == c).sum()); pure[c] = v.max()
        for gi, g in enumerate(groups):
            if v[gi] == v.max() or (v[gi] >= .25 and v.max() < share): cg[g].append(c)   # nearly all of it near one letter: that letter's alone (else shared: in 에 the ㅇ ring is 64% of the ink it shares with ㅓ)
    for g in groups:   # 4. a letter alone on its own ink: its box onto that ink's box
        # (only onto ink that is nearly all its own: in a rounded font ㅁ touches the ㅗ under it, one piece of ink 60% ㅁ, and ㅁ must not stretch over both)
        if cg[g] and all(sum(c in cg[o] for o in groups) == 1 and pure[c] >= .85 for c in cg[g]): boxfit(Ps, G_, g, K[np.isin(comp, cg[g])], h, True)
    def own_pts(g):
        mine = np.isin(comp, cg[g]) if cg[g] else np.ones(len(K), bool); Kg = K[mine]
        others = [o for o in groups if o != g and (set(cg[o]) & set(cg[g]) or not cg[o] or not cg[g])]   # a letter with no ink of its own looks everywhere, so it competes everywhere
        if others and len(Kg):
            T = {o: np.concatenate([samp(P) for P, gg in zip(Ps, G_) if gg == o]) for o in [g] + others}
            dme = cKDTree(T[g]).query(Kg)[0]; doth = np.min([cKDTree(T[o]).query(Kg)[0] for o in others], 0); Kg = Kg[dme <= doth]
        return Kg
    for it in range(25):   # 5. each letter moved and scaled until it lies on its ink
        new = {}
        for g in groups:
            Kg = own_pts(g)
            if len(Kg) < 4: new[g] = (np.ones(2), np.zeros(2)); continue
            src = np.concatenate([samp(P) for P, gg in zip(Ps, G_) if gg == g]); d, j = cKDTree(Kg).query(src); keep = d < 4 * h
            dd, jj = cKDTree(src).query(Kg); k2 = dd < 3 * h
            new[g] = fit_axes(np.concatenate([src[keep], src[jj[k2]]]), np.concatenate([Kg[j[keep]], Kg[k2]]), h)
        moved = 0
        for k, P in enumerate(Ps):
            sc, tr = new[G_[k]]; Q = P * sc + tr; moved = max(moved, np.abs(Q - P).max()); Ps[k] = Q
        if moved < .3: break
    P0 = [P.copy() for P in Ps]
    for it in range(10):   # 6. then each stroke on its own (ㅣ in ㅟ is longer than the template makes it), never far from where it was
        Kall = {g: own_pts(g) for g in groups}; moved = 0
        for g in groups:
            ks = [k for k in range(len(Ps)) if G_[k] == g]; Kg = Kall[g]
            if len(Kg) < 4: continue
            Ss = [samp(Ps[k]) for k in ks]; D = np.stack([cKDTree(S_).query(Kg)[0] for S_ in Ss], 1); own = D.argmin(1)
            for i, k in enumerate(ks):
                Kk = Kg[(own == i) & (D[:, i] < 2.5 * h)]
                if len(Kk) < 4: continue
                src = Ss[i]; d, j = cKDTree(Kk).query(src); keep = d < 2.5 * h; dd, jj = cKDTree(src).query(Kk)
                sc, tr = fit_axes(np.concatenate([src[keep], src[jj]]), np.concatenate([Kk[j[keep]], Kk]), h, .9, 1.12)
                Q = Ps[k] * sc + tr
                if np.abs(Q.mean(0) - P0[k].mean(0)).max() > 2.5 * h: continue
                for ax in (0, 1):
                    w0, w1 = np.ptp(P0[k][:, ax]), np.ptp(Q[:, ax])
                    if w0 > 2 * h and not .6 <= w1 / w0 <= 1.7: Q[:, ax] = Ps[k][:, ax]
                moved = max(moved, np.abs(Q - Ps[k]).max()); Ps[k] = Q
        if moved < .3: break
    return Ps

def rebuild(ch, S, G_, old=None):
    best = None
    for share in (.85, .6):   # ink shared unless 85% one letter's (에, 모); if that fails, 60% (a few like 밴 and 츈 fit better that way)
        for seed in ([None, old] if old is not None else [None]):
            r, err, dev = rebuild1(ch, S, G_, seed, share)
            if r is not None and (best is None or dev < best[2]): best = (r, err, dev)
            if seed is None and share == .85: first_err = err
        if best: break
    return (best[0], None) if best else (None, first_err)

def rebuild1(ch, S, G_, old=None, share=.85):
    G = ST.glyph(ch); m = raster(G)
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    on, nb = skeleton(m, 40)
    if len(on) < 10: return None, 'no skeleton', 9
    pts = np.array(sorted(on)); h = float(np.median(dt[pts[:, 0], pts[:, 1]])) + .5
    on, nb = skeleton(m, h)
    pts = np.array(sorted(on)); K = np.stack([pts[:, 1], 900 - pts[:, 0]], 1).astype(float)
    sk = np.zeros(m.shape, np.uint8); sk[pts[:, 0], pts[:, 1]] = 1
    nlab, lab = cv2.connectedComponents(sk, connectivity=8); comp = lab[pts[:, 0], pts[:, 1]] - 1
    Ps = register(gen_grid(S), G_ or [0] * len(S), K, comp, h, old, share)
    endpix = np.array([i for i, p in enumerate(pts) if len(nb(tuple(p))) == 1], int)
    def snap(P, at_end, cc=None):   # a skeleton end close by wins (lines reach the real end of a bar), else the nearest skeleton point; cc: only on this piece of ink
        q, r = (P[-1], P[-2]) if at_end else (P[0], P[1])
        ok = np.ones(len(K), bool) if cc is None else comp == cc
        ends = endpix[ok[endpix]] if len(endpix) else endpix
        if len(ends):
            L = sum(np.hypot(*(b - a)) for a, b in zip(P[:-1], P[1:])); u = (q - r) / max(1e-6, np.hypot(*(q - r)))
            de = np.hypot(*(K[ends] - q).T); de[(K[ends] - q) @ u < -0.3 * L] = 1e9   # only an end on this end's side of the stroke
            i = de.argmin()
            if de[i] < 1.8 * h: return tuple(pts[ends[i]])
        cand = np.nonzero(ok)[0]; return tuple(pts[cand[np.hypot(*(K[cand] - q).T).argmin()]])
    pix = {tuple(p): i for i, p in enumerate(pts)}
    tree = cKDTree(K)
    meds, used, devs, raw = [], [], [], []
    for k, P in enumerate(Ps):
        closed = len(P) > 2 and np.hypot(*(P[0] - P[-1])) < 1e-6
        parts = [P] if not closed else [P[:len(P) // 2 + 1], P[len(P) // 2:]]
        path = []
        for Q in parts:
            d = seg_dist(K, Q); cost = {tuple(p): 1 + 6 * (d[i] / h) ** 2 for i, p in enumerate(pts)}
            a = (snap(P, False) if not closed else tuple(pts[tree.query(Q[0])[1]])) if Q is parts[0] else path[-1]; b = snap(P, True, comp[pix[a]]) if not closed else (snap(Q, True, comp[pix[a]]) if Q is not parts[-1] else path[0])
            if a == b: seg = [a]
            else:
                seg = dijkstra(on, nb, a, b, cost)
                if seg is None: return None, f'stroke {k + 1}: no walk', 9
            path += seg if not path else seg[1:]
        if len(path) < 2: return None, f'stroke {k + 1}: too short', 9
        g = np.array([[c, 900 - r] for r, c in path], float)
        dev = float(np.mean(seg_dist(g, P)) / h); devs.append(dev)
        if dev > 1.3: return None, f'stroke {k + 1}: strays from its template ({dev:.1f})', 9
        raw.append((path, closed))
    # each line carries on along the centre line to the real end of its bar while the line bends gently (ㄱ's curved leg before
    # ㅏ), never onto a bar another line already walks, and stops at a sharp turn (ㄷ's corner, where the next stroke takes over)
    taken = set().union(*[set(p) for p, _ in raw])
    def carry(path):
        out = list(path); seen = set(path)
        while True:
            cur = out[-1]; nxt = [q for q in nb(cur) if q not in seen and q not in taken]
            if len(nxt) != 1 or len(nb(cur)) > 2: break
            q = nxt[0]
            if len(out) > 12:
                a, b = np.array(out[-12], float), np.array(out[-1], float); v1 = b - a
                w = [q]; c = q; ws = set(w)
                while len(w) < 10:   # look ahead a few pixels
                    nn = [x for x in nb(c) if x not in seen and x not in ws and x not in taken]
                    if len(nn) != 1: break
                    c = nn[0]; w.append(c); ws.add(c)
                v2 = np.array(w[-1], float) - b
                if np.hypot(*v2) > 3 and np.dot(v1, v2) / (np.hypot(*v1) * np.hypot(*v2) + 1e-9) < .8: break
            out.append(q); seen.add(q)
        return out
    for i, (path, closed) in enumerate(raw):
        if not closed:
            path = carry(path); path = carry(path[::-1])[::-1]; taken |= set(path); raw[i] = (path, closed)
    for path, closed in raw:
        g = np.array([[c, 900 - r] for r, c in path], float)
        used.append(set(path))
        simp = cv2.approxPolyDP(g.astype(np.float32)[:, None, :], 2.2, closed)[:, 0, :].astype(float)
        if closed: simp = np.concatenate([simp, simp[:1]])
        if len(simp) < 2: simp = g[[0, -1]]
        ends = []
        for e in (path[0], path[-1]): ends.append(len(nb(e)) == 1)   # a free end (the ink ends here) or a joint
        meds.append((simp, closed, ends))
    allused = set().union(*used)
    bare = {p for p in on if p not in allused and not any((p[0] + a, p[1] + b) in allused for a in range(-3, 4) for b in range(-3, 4))}
    seen = set()
    for p in bare:   # a bare chain is fine if it hangs off a stroke and is short (print ㅈ: the bar's right half beyond the stem)
        if p in seen: continue
        ch_ = [p]; seen.add(p); i = 0
        while i < len(ch_):
            for q in nb(ch_[i]):
                if q in bare and q not in seen: seen.add(q); ch_.append(q)
            i += 1
        hang = any((q[0] + a, q[1] + b) in allused for q in ch_ for a in range(-5, 6) for b in range(-5, 6))
        if len(ch_) > 0.8 * h and not (hang and len(ch_) < 9 * h): return None, f'{len(ch_)} px of skeleton with no stroke', 9
    for i in range(len(used)):
        for j in range(i + 1, len(used)):
            sh = len(used[i] & used[j])
            if sh > 0.6 * min(len(used[i]), len(used[j])) and sh > 1.2 * h: return None, f'strokes {i + 1} and {j + 1} share a bar', 9
    return outlines(G, meds, h), None, float(np.mean(devs))

def outlines(G, meds, h):
    import shapely
    try: return outlines1(shapely.set_precision(G, 0.01), meds, h)
    except shapely.errors.GEOSException: return outlines1(shapely.set_precision(G, 0.1), meds, h)   # 았, 젊: a rounding clash in GEOS; a coarser grid clears it

def end_dir(P, h):   # the way a line runs into its last point, clear of the bend the skeleton makes round a rounded corner;
    # level or upright when close. A short side (ㅁ) uses its whole middle part; a bent line (ㄹ's first stroke) only its last leg
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); D = 2.0 * h
    if len(P) < 2 or L[-1] < 2.5 * D: return None, None, None
    def at(t): i = min(int(np.searchsorted(L, t)), len(P) - 1); i = max(i, 1); f = (t - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); return P[i - 1] + (P[i] - P[i - 1]) * f
    Q = at(L[-1] - D)
    def unit(v): l = np.hypot(*v); return v / l if l > 1e-6 else None
    def snap(u, tol):
        for ax in ((1, 0), (0, 1)):
            if u is not None and abs(np.dot(u, ax)) > np.cos(np.radians(tol)): return np.array(ax, float) * np.sign(np.dot(u, ax))
    u1, u2 = unit(Q - at(L[-1] - 2 * D)), unit(Q - at(max(D, L[-1] - 4 * D)))
    if u1 is None: return None, None, None
    a2 = snap(u2, 20)
    if a2 is not None and np.dot(u1, a2) > np.cos(np.radians(35)): u = a2
    else: u = snap(u1, 20); u = u1 if u is None else u
    return Q, u, L

def square(P, h):   # a line's end at a joint: carry its own direction to the corner, so the cut between two strokes is straight (ilkem: "no cut-offs")
    Q, u, L = end_dir(P, h)
    if Q is None: return P
    E = Q + u * max(0, np.dot(P[-1] - Q, u))
    keep = P[L < L[-1] - 2.0 * h]
    return np.concatenate([keep, [Q, E]]) if np.hypot(*(E - Q)) > 1 else np.concatenate([keep, [Q]])

def outlines1(G, meds, h):
    import shapely
    sq = []; raw_meds = meds
    for P, closed, (fs, fe) in meds:
        if not closed:
            if not fe: P = square(P, h)
            if not fs: P = square(P[::-1], h)[::-1]
            # a bar's centre line dips a few units toward a stroke that joins it (the skeleton of a T); left in, the dip
            # cuts a V into the joining stroke (ㅜ's upright under its bar): small bumps out
            if len(P) > 2: P = cv2.approxPolyDP(np.asarray(P, np.float32)[:, None, :], 0.25 * h, False)[:, 0, :].astype(float)
        sq.append((P, closed, (fs, fe)))
    meds = sq
    n = len(meds); bands = []
    for P, closed, (fs, fe) in meds:
        if closed: line = LineString(P)
        else:
            P = P.copy()
            def ext(a, b, L): v = a - b; l = np.hypot(*v) or 1; return a + v / l * L
            P[0] = ext(P[0], P[1], 1.7 * h if fs else 1.6 * h) if len(P) > 1 else P[0]   # 1.6h at a joint: past the far edge of a rounded corner (clipped by the ink)
            P[-1] = ext(P[-1], P[-2], 1.7 * h if fe else 1.6 * h) if len(P) > 1 else P[-1]
            line = LineString(P)
        core = line.buffer(1.06 * h, cap_style='flat', join_style='mitre', mitre_limit=3)
        b = ST.area_only(core.intersection(G))
        seed = LineString(meds[len(bands)][0]) if len(meds[len(bands)][0]) > 1 else Point(meds[len(bands)][0][0])
        keep = [p for p in ST.polys(b) if p.distance(seed) < 1]
        bands.append(shapely.set_precision(unary_union(keep) if keep else b, 0.01))
    ends = [(m[0][0], m[0][-1]) for m in meds]
    def near_end(O, k): return (not meds[k][1]) and min(O.distance(Point(*ends[k][0])), O.distance(Point(*ends[k][1]))) < 0.6 * h
    fin = []
    for k in range(n):
        f = bands[k]
        for j in range(n):
            if j == k or bands[j].is_empty: continue
            O = bands[k].intersection(bands[j])
            if O.area < 1: continue
            a, b = min(j, k), max(j, k)
            ea, eb = near_end(O, a), near_end(O, b)
            owner = b if (ea and not eb) else a
            if owner == j: f = f.difference(bands[j])
        fin.append(ST.area_only(f))
    for k in range(n):   # crumbs back
        ps = ST.polys(fin[k]); big = [p for p in ps if p.area >= h * h / 8 and 2 * p.area / max(1, p.length) >= .25 * h] or ([max(ps, key=lambda p: p.area)] if ps else [])
        fin[k] = unary_union(big) if big else Polygon()
    left = ST.area_only(G.difference(unary_union([f for f in fin if not f.is_empty])))
    for p in ST.polys(left):
        if p.area < .05: continue
        r = p.minimum_rotated_rectangle; cs = list(r.exterior.coords) if hasattr(r, 'exterior') else [(0, 0), (1, 0), (1, 0)]
        e1 = np.subtract(cs[1], cs[0]); e2 = np.subtract(cs[2], cs[1]); ax = e1 if np.hypot(*e1) >= np.hypot(*e2) else e2; ax = ax / max(1e-6, np.hypot(*ax))
        def score(k):   # how much it touches the stroke, and whether it carries on that stroke's direction (print ㅈ's bar beyond the stem goes with the bar)
            if fin[k].is_empty: return -1
            touch = p.buffer(.15 * h).intersection(fin[k]).area
            if touch <= 0: return -p.distance(fin[k]) * 1e-6
            M = meds[k][0]; c = np.array(p.centroid.coords[0])
            if len(M) < 2: return touch * .2
            i = int(np.argmin([LineString([M[j], M[j + 1]]).distance(Point(c)) for j in range(len(M) - 1)])); v = M[i + 1] - M[i]
            return touch * (.2 + abs(float(np.dot(ax, v / max(1e-6, np.hypot(*v))))))
        k = max(range(n), key=score)
        fin[k] = unary_union([fin[k], p])
    # corners: where two strokes both end at right angles (ㄷ's top left, both corners of ㄹ, ㅁ's corners), one straight cut at the earlier
    # stroke's inner edge; the earlier keeps the whole corner (ㄹ "goes down fully")
    info = []
    for k in range(n):
        (P, closed, (fs, fe)), R = meds[k], raw_meds[k][0]; e = []
        if not closed and len(P) > 1 and len(R) > 1:
            for side, free in ((1, fe), (0, fs)):
                if free: continue
                PP, RR = (P, R) if side else (P[::-1], R[::-1]); Q, u, _ = end_dir(RR, h)
                L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(RR, axis=0).T))]); i = max(0, int(np.searchsorted(L, L[-1] - 3 * h)) - 1)
                v = RR[-1] - RR[i]; rough = v / max(1e-6, np.hypot(*v))   # rough way in, for a short leg (a bottom ㄹ's first stroke)
                axis = u is not None and abs(u[0]) + abs(u[1]) == 1
                e.append((RR[-1], PP[-1], u if axis else None, rough))   # the end as walked, as squared, its way in (if level or upright)
        info.append(e)
    for a in range(n):
        for b in range(a + 1, n):
            for Ra, Sa, ua, ra in info[a]:
                for Rb, Sb, ub, rb in info[b]:
                    if ub is None or np.hypot(*(Ra - Rb)) > 1.5 * h or abs(np.dot(ra, ub)) > .8 or fin[a].is_empty or fin[b].is_empty: continue
                    away = -ub; J = (Ra + Rb) / 2
                    Ea = Sa if (ua is not None and abs(np.dot(ua, ub)) < .1) else Ra   # on the earlier stroke's own line when that is known
                    c0 = float(np.dot(Ea, away)) + h   # the earlier stroke's inner edge, across the later one's way
                    o = np.array([-away[1], away[0]]); far = 1e4; base = away * (c0 - 3e3); m0 = float(np.dot(Rb, o))
                    sb = [away * t + o * (m0 + w) for t, w in ((-far, -1.4 * h), (far, -1.4 * h), (far, 1.4 * h), (-far, 1.4 * h))]
                    disk = Point(*J).buffer(3 * h).intersection(Polygon(sb))   # only across the later stroke's own width (not the earlier one's other bar)
                    half = Polygon([base + o * far, base - o * far, away * c0 - o * far, away * c0 + o * far])
                    Z = disk.intersection(half); U = unary_union([fin[a], fin[b]])
                    fin[a] = ST.area_only(unary_union([fin[a].difference(disk), U.intersection(Z)]))
                    fin[b] = ST.area_only(unary_union([fin[b].difference(disk), U.intersection(disk).difference(Z)]))
    # 0.1.53, branches (ilkem: ㅅ's first stroke "kinda merges into the second ... I want it to be clearer to be part of the
    # first stroke"): where a stroke starts or ends on another stroke's body (ㅅ's right leg on its left one, ㅈ's legs under the
    # bar, ㅏ's tick), the stroke running through keeps its whole pen shape (the font's even line round its centre line) and the
    # branch starts at its edge. The fillet in the crotch goes with the branch.
    for b in range(n):
        Pb, cb, (fsb, feb) = raw_meds[b]
        if cb or len(Pb) < 2: continue
        for side, (E, free) in enumerate(((Pb[0], fsb), (Pb[-1], feb))):
            if free or fin[b].is_empty: continue
            Ept = Point(*E); best = None
            for a in range(n):
                if a == b or fin[a].is_empty: continue
                Pa, ca, _ = raw_meds[a]
                if len(Pa) < 2: continue
                la = LineString(Pa)
                if la.distance(Ept) > 0.6 * h: continue
                if not ca and min(np.hypot(*(np.asarray(Pa[0]) - E)), np.hypot(*(np.asarray(Pa[-1]) - E))) < 1.2 * h: continue   # at a's end: a corner, not a branch
                d = la.distance(Ept)
                if best is None or d < best[0]: best = (d, a)
            if best is None: continue
            a = best[1]; la = LineString(meds[a][0])   # the smoothed line: the raw one dips toward a T-joint
            R = float(np.percentile([G.boundary.distance(la.interpolate(f, normalized=True)) for f in np.linspace(.05, .95, 19)], 30))   # the pen's half width (h is a little wide)
            pen = la.buffer(R + .8)
            # one straight cut across the branch, where both its edges are clear of a's pen (ilkem, 0.1.52: "It should just be a straight
            # line"). Near the joint the branch keeps only its own leg past the cut; the joint and the font's rounded fill on either
            # side of it are a's, so a looks like one whole stroke of the pen
            Q = np.asarray(meds[b][0], float); Q = Q if side == 0 else Q[::-1]; Lq = LineString(Q); inner = la.buffer(R + .9); cutp = None
            for t in np.arange(0, min(Lq.length, 5 * h), 2.0):
                c0 = np.array(Lq.interpolate(t).coords[0]); dv = np.array(Lq.interpolate(min(Lq.length, t + 6)).coords[0]) - np.array(Lq.interpolate(max(0., t - 6)).coords[0])
                dv = dv / max(1e-6, np.hypot(*dv)); nv = np.array([-dv[1], dv[0]])
                if not LineString([c0 - nv * (R + 1), c0 + nv * (R + 1)]).intersects(inner): cutp = (c0, dv, nv); break
            if cutp is None: continue
            c0, dv, nv = cutp
            # a branch at about a right angle (ㅈ's legs under the bar, ㅏ's tick): the cut runs along a's edge instead, so it is level with it
            sE = la.project(Ept); ta = np.array(la.interpolate(min(la.length, sE + 6)).coords[0]) - np.array(la.interpolate(max(0., sE - 6)).coords[0])
            u0 = np.array(Lq.interpolate(min(Lq.length, 1.5 * h)).coords[0]) - E
            if np.hypot(*ta) > 1 and np.hypot(*u0) > 1:
                ta = ta / np.hypot(*ta); u0 = u0 / np.hypot(*u0)
                if abs(np.dot(ta, u0)) < np.cos(np.radians(60)):
                    na = np.array([-ta[1], ta[0]]); na = na if np.dot(na, u0) > 0 else -na
                    c0 = np.array(la.interpolate(sE).coords[0]) + na * (R + .8); dv, nv = na, ta
            D = ST.area_only(unary_union([fin[a], fin[b]]).intersection(Ept.buffer(np.hypot(*(c0 - E)) + 3 * h)))
            beyond = Polygon([c0 + nv * 1e4, c0 - nv * 1e4, c0 + dv * 1e4 - nv * 1e4, c0 + dv * 1e4 + nv * 1e4])
            bl = ST.area_only(D.intersection(beyond).difference(pen))
            bl = min(ST.polys(bl), key=lambda q: q.distance(Point(*c0)) - q.area * 1e-9) if not bl.is_empty else bl   # the piece at the cut: the branch's leg
            al = ST.area_only(D.difference(bl))
            fin[b] = ST.area_only(unary_union([fin[b].difference(D), bl])); fin[a] = ST.area_only(unary_union([fin[a].difference(D), al]))
            ps = sorted(ST.polys(fin[b]), key=lambda q: -q.area); fin[b] = ps[0] if ps else Polygon()
            for c in ps[1:]: fin[a] = ST.area_only(unary_union([fin[a], c]))
    strokes = []
    for k in range(n):
        if fin[k].is_empty: return None
        f = ST.area_only(fin[k].buffer(ST.HAIR, join_style=2).intersection(G)).simplify(0.12, preserve_topology=True)
        strokes.append(ST.path(f))
    return {'strokes': strokes, 'medians': [[[int(round(x)), int(round(y))] for x, y in m[0]] for m in meds]}

def job(a):
    ch, S, G_, root, out = a
    try: old = json.load(open(os.path.join(root, f'{ord(ch):x}.json'), encoding='utf-8'))['medians']
    except Exception: old = None
    try: r, err = rebuild(ch, S, G_, old)
    except Exception as e: r, err = None, repr(e)
    if r is None and not err: err = 'empty stroke'
    if r is not None:
        miss = G_area_miss(ch, r)
        if miss > .004: r, err = None, f'ink left out {miss:.2%}'
    if r is not None: json.dump(r, open(os.path.join(out, f'{ord(ch):x}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return ch, err

def G_area_miss(ch, r):
    G = ST.glyph(ch); cover = unary_union([ST.parse(s) for s in r['strokes']])
    return G.difference(cover).area / G.area

if __name__ == '__main__':
    gen, grp, root, out = sys.argv[1:5]; only = sys.argv[5] if len(sys.argv) > 5 else None
    gen = json.load(open(gen, encoding='utf-8')); grp = json.load(open(grp, encoding='utf-8'))
    have = {chr(int(f[:-5], 16)) for f in os.listdir(root) if f.endswith('.json')}
    todo = [(ch, S, grp.get(ch), root, out) for ch, S in gen.items() if ch in have and (not only or ch in only)]
    os.makedirs(out, exist_ok=True); bad = {}
    with Pool(8) as p:
        for ch, err in p.imap_unordered(job, todo, chunksize=4):
            if err: bad[ch] = err
    json.dump(bad, open(os.path.join(out, '..', 'rebuild-report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(todo) - len(bad), 'rebuilt,', len(bad), 'failed a check')
