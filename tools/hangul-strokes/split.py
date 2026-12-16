# Noto Sans KR syllables split into strokes for HanziWriter: { strokes: [outline path per stroke], medians: [[x,y]...] }
# Grid: 1024 wide, y up, 900 at the top (HanziWriter's). Stroke order and direction come from the app's builder (HG.compose).
import json, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from skimage.morphology import skeletonize
from collections import deque

FONT = 'C:/Users/ilkem/.shicards/nanum-sq-round/NanumSquareRoundB.ttf'
R = 0.5                      # pixels per grid unit
N = int(1024 * R)
K = 0.965                    # font units -> grid units
CX, CY = 461, 317            # the font's Hangul centre (font units) -> grid centre (512, 388)
font = ImageFont.truetype(FONT, size=1000 * R * K)

def ink(ch):
    im = Image.new('L', (N, N), 0)
    ImageDraw.Draw(im).text((R * (512 - CX * K), R * (512 + CY * K)), ch, font=font, fill=255, anchor='ls')
    return np.array(im) >= 128

def gen_grid(S):   # builder's 100-box -> grid (y up)
    return [np.array([[(6 + x * .88) * 10.24, 900 - (6 + y * .88) * 10.24] for x, y in P], float) for P in S]

def to_px(P): return np.stack([P[:, 0] * R, (900 - P[:, 1]) * R], 1)

def seg_dist(px, P):   # distance from pixels (n,2) to polyline P (m,2), in pixels
    d = np.full(len(px), 1e9)
    if len(P) == 1: return np.hypot(*(px - P[0]).T)
    for a, b in zip(P[:-1], P[1:]):
        ab = b - a; L = (ab ** 2).sum()
        t = np.clip(((px - a) @ ab) / L, 0, 1) if L > 0 else np.zeros(len(px))
        q = a + t[:, None] * ab
        d = np.minimum(d, np.hypot(*(px - q).T))
    return d

def fit_box(P, box, h):   # stretch polyline P (px) onto the region box, inset by half the stroke width on axes it spans
    lo, hi = P.min(0), P.max(0); out = P.copy()
    for ax in (0, 1):
        a, b = box[0][ax], box[1][ax]
        if hi[ax] - lo[ax] < 1.5 * h:   # a straight line across this axis: sit in the middle of the region
            out[:, ax] = P[:, ax] - (lo[ax] + hi[ax]) / 2 + (a + b) / 2
        else:
            a2, b2 = a + h, b - h
            if b2 - a2 < 1: a2 = b2 = (a + b) / 2
            out[:, ax] = a2 + (P[:, ax] - lo[ax]) / (hi[ax] - lo[ax]) * (b2 - a2)
    return out

def main_piece(q):   # the largest connected piece of a region's pixels (stray bits of other strokes left out)
    lo = q.min(0).astype(int); hi = q.max(0).astype(int)
    reg = np.zeros((hi[1] - lo[1] + 3, hi[0] - lo[0] + 3), np.uint8)
    reg[(q[:, 1] - lo[1] + 1).astype(int), (q[:, 0] - lo[0] + 1).astype(int)] = 1
    n, cc, st, _ = cv2.connectedComponentsWithStats(reg, connectivity=8)
    if n <= 2: return q
    keep = cc[(q[:, 1] - lo[1] + 1).astype(int), (q[:, 0] - lo[0] + 1).astype(int)] == 1 + st[1:, cv2.CC_STAT_AREA].argmax()
    return q[keep]

def rbox(q):   # the region's box, ignoring a few stray pixels
    return (np.percentile(q, 1.5, 0), np.percentile(q, 98.5, 0) + 1)

def skel_path(q, P, h, shape):   # the region's centre line from the end nearest P's start to the end nearest P's end
    o = q.min(0).astype(int) - 2; q = q - o; P = P - o
    sz = q.max(0).astype(int) + 3
    reg = np.zeros((sz[1], sz[0]), np.uint8); reg[q[:, 1].astype(int), q[:, 0].astype(int)] = 1
    reg = cv2.morphologyEx(reg, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, cc, st, _ = cv2.connectedComponentsWithStats(reg, connectivity=8)
    if n > 2: reg = (cc == 1 + st[1:, cv2.CC_STAT_AREA].argmax()).astype(np.uint8)   # the main piece only
    sk = skeletonize(reg > 0); ys, xs = np.nonzero(sk)
    if len(xs) < 3: return None
    pts = np.stack([xs, ys], 1)
    a = tuple(pts[np.hypot(*(pts - P[0]).T).argmin()]); b = tuple(pts[np.hypot(*(pts - P[-1]).T).argmin()])
    on = set(map(tuple, pts)); par = {a: None}; dq = deque([a])
    while dq:
        c = dq.popleft()
        if c == b: break
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                n = (c[0] + dx, c[1] + dy)
                if n in on and n not in par: par[n] = c; dq.append(n)
    if b not in par: return None
    path = []; c = b
    while c is not None: path.append(c); c = par[c]
    path = np.array(path[::-1], float)
    if len(path) < 2: return None
    path = cv2.approxPolyDP(path.astype(np.float32)[:, None, :], 1.6, False)[:, 0, :].astype(float)
    if len(path) < 2: return None
    for i, j in ((0, 1), (-1, -2)):   # reach a little further towards the stroke's ends
        v = path[i] - path[j]; n = np.hypot(*v)
        if n > 0: path[i] = path[i] + v / n * .6 * h
    return path + o

def inside(m, p):
    x, y = int(round(p[0])), int(round(p[1]))
    return 0 <= x < m.shape[1] and 0 <= y < m.shape[0] and m[y, x]

def snap_line(m, a, b, h):   # move the line a-b sideways onto the middle of the ink band it runs along
    u = (b - a) / max(1e-6, np.hypot(*(b - a))); n = np.array([-u[1], u[0]]); offs = []
    for t in (.3, .5, .7):
        c = a + (b - a) * t; R = int(5 * h) + 2; ds = np.arange(-R, R + 1)
        on = np.array([inside(m, c + n * d) for d in ds])
        runs, i = [], 0
        while i < len(ds):
            if on[i]:
                j = i
                while j + 1 < len(ds) and on[j + 1]: j += 1
                runs.append((ds[i], ds[j])); i = j + 1
            else: i += 1
        good = [(lo + hi) / 2 for lo, hi in runs if .8 * h <= hi - lo + 1 <= 3.2 * h]
        if good: offs.append(min(good, key=abs))
    if not offs: return None
    o = float(np.median(offs)); return a + n * o, b + n * o

def walk(m, c, u, h, zb=None):   # from c along u until the ink ends (or the letter's area does); the end, pulled back half a stroke width
    p = c.copy(); miss = 0; last = c.copy()
    for _ in range(2000):
        p = p + u
        if zb is not None and (np.any(p < zb[0]) or np.any(p > zb[1])): break
        if inside(m, p): last = p.copy(); miss = 0
        else:
            miss += 1
            if miss > 1: break
    return last - u * h

def trace_poly(m, P, h, zb=None):   # a stroke of straight pieces (H and V): each piece snapped onto its ink, corners where the pieces meet
    lines = []
    for a, b in zip(P[:-1], P[1:]):
        r = snap_line(m, a, b, h)
        if r is None: return None
        lines.append(r)
    pts = []
    def meet(l1, l2):
        (a1, b1), (a2, b2) = l1, l2; d1, d2 = b1 - a1, b2 - a2
        M = np.array([d1, -d2]).T
        if abs(np.linalg.det(M)) < 1e-6: return (b1 + a2) / 2
        t = np.linalg.solve(M, a2 - a1)[0]; return a1 + d1 * t
    a, b = lines[0]; u = (b - a) / np.hypot(*(b - a))
    mid = (a + b) / 2 if len(lines) == 1 else a + (b - a) * .35
    if not inside(m, mid): return None
    pts.append(walk(m, mid, -u, h, zb))
    for l1, l2 in zip(lines[:-1], lines[1:]): pts.append(meet(l1, l2))
    a, b = lines[-1]; u = (b - a) / np.hypot(*(b - a))
    mid = (a + b) / 2 if len(lines) == 1 else a + (b - a) * .65
    if not inside(m, mid): return None
    pts.append(walk(m, mid, u, h, zb))
    Q = np.array(pts)
    # check: the path runs inside the ink all the way, and no piece shrank to nothing or flipped
    for (a0, b0), (a1, b1) in zip(zip(P[:-1], P[1:]), zip(Q[:-1], Q[1:])):
        if np.dot(b0 - a0, b1 - a1) <= 0 or not .35 * np.hypot(*(b0 - a0)) <= np.hypot(*(b1 - a1)) <= 2.5 * np.hypot(*(b0 - a0)) + 2 * h: return None
    L = sum(np.hypot(*(b1 - a1)) for a1, b1 in zip(Q[:-1], Q[1:]))
    samp = [a1 + (b1 - a1) * t for a1, b1 in zip(Q[:-1], Q[1:]) for t in np.linspace(0, 1, max(2, int(np.hypot(*(b1 - a1)) / 2)))]
    if np.mean([inside(m, q) for q in samp]) < .97: return None
    return Q

def on_ink(m, P):
    pts = np.concatenate([a + (b - a) * t[:, None] for a, b in zip(P[:-1], P[1:]) for t in [np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / 2)))]])
    return float(np.mean([inside(m, p) for p in pts]))

def plen(P): return float(sum(np.hypot(*(b - a)) for a, b in zip(P[:-1], P[1:])))

def split(ch, S, G=None):
    m = ink(ch)
    ys, xs = np.nonzero(m)
    if not len(xs): return None, 'no ink'
    px = np.stack([xs, ys], 1).astype(float)
    dt = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    h = float(np.percentile(dt[m], 98))                       # half the stroke width, in px
    Ps = [to_px(P) for P in gen_grid(S)]
    # whole-letter alignment: the builder's strokes (with half a width round them) onto the ink's box
    allp = np.concatenate(Ps); lo, hi = allp.min(0) - h, allp.max(0) + h
    ilo, ihi = px.min(0), px.max(0)
    Ps = [ilo + (P - lo) / (hi - lo) * (ihi - ilo) for P in Ps]
    # each letter's area (first letter, vowel, bottom letter) from the builder's layout, a stroke width round it: strokes stay in it
    G = G or [0] * len(Ps); zone = {}
    for g in set(G):
        A = np.concatenate([P for P, gg in zip(Ps, G) if gg == g]); zone[g] = (A.min(0) - 2.5 * h, A.max(0) + 2.5 * h)
    def in_zone(k, Q): lo_, hi_ = zone[G[k]]; return bool(np.all(Q >= lo_) and np.all(Q <= hi_))
    closed = [np.hypot(*(P[0] - P[-1])) < 1e-6 for P in Ps]
    rect = [all(abs(a[0] - b[0]) < 1e-6 or abs(a[1] - b[1]) < 1e-6 for a, b in zip(P[:-1], P[1:])) for P in S]
    # straight strokes: traced along the ink, then fixed; the rest (curves, rings, and any trace that failed) fitted below
    fixed = [False] * len(Ps); Pin = [P.copy() for P in Ps]
    for k, P in enumerate(Ps):
        if rect[k] and not closed[k]:
            Q = trace_poly(m, P, h, zone[G[k]])
            if Q is not None: Ps[k] = Q; fixed[k] = True
    # second pass: the strokes traced in each letter say where that letter really sits in the font (the font gives the bottom
    # letter more room than the builder, so ㅕ's ticks start too low); the others in that letter move the same way, then try again
    for g in set(G):
        ks = [k for k in range(len(Ps)) if G[k] == g and fixed[k] and len(Ps[k]) == len(Pin[k])]
        if not ks: continue
        src = np.concatenate([Pin[k] for k in ks]); dst = np.concatenate([Ps[k] for k in ks]); sc = np.ones(2); tr = np.zeros(2)
        for ax in (0, 1):
            if np.ptp(src[:, ax]) > 4 * h:
                a_, b_ = np.polyfit(src[:, ax], dst[:, ax], 1); sc[ax] = float(np.clip(a_, .6, 1.6)); tr[ax] = (dst[:, ax] - sc[ax] * src[:, ax]).mean()
            else: tr[ax] = (dst[:, ax] - src[:, ax]).mean()
        for k in range(len(Ps)):
            if G[k] != g or fixed[k]: continue
            Ps[k] = Pin[k] * sc + tr
            if rect[k] and not closed[k]:
                Q = trace_poly(m, Ps[k], h, zone[G[k]])
                if Q is not None: Ps[k] = Q; fixed[k] = True
    st2 = [k for k in range(len(Ps)) if fixed[k] and len(Ps[k]) == 2]
    for i in st2:
        for j in st2:
            if j <= i: continue
            A, B = Ps[i], Ps[j]; u = (A[1] - A[0]) / max(1e-6, np.hypot(*(A[1] - A[0]))); v = (B[1] - B[0]) / max(1e-6, np.hypot(*(B[1] - B[0])))
            if abs(u[0] * v[1] - u[1] * v[0]) > .1 or abs(np.dot(B[0] - A[0], [-u[1], u[0]])) > h: continue
            a0, a1 = sorted([np.dot(A[0], u), np.dot(A[1], u)]); b0, b1 = sorted([np.dot(B[0], u), np.dot(B[1], u)])
            if min(a1, b1) - max(a0, b0) <= h: continue                      # they don't overlap: nothing to cut
            ga = sorted([np.dot(Pin[i][0], u), np.dot(Pin[i][1], u)]); gb = sorted([np.dot(Pin[j][0], u), np.dot(Pin[j][1], u)])
            first, second = (i, j) if sum(ga) < sum(gb) else (j, i)
            g1, g2 = (ga, gb) if first == i else (gb, ga)
            cut = (g1[1] + g2[0]) / 2
            for k, keep in ((first, lambda t: min(t, cut - .5 * h)), (second, lambda t: max(t, cut + .5 * h))):
                P = Ps[k]; ts = [np.dot(q, u) for q in P]; lo_i = int(np.argmin(ts)); hi_i = 1 - lo_i
                idx = hi_i if k == first else lo_i
                P[idx] = P[idx] + u * (keep(ts[idx]) - ts[idx])
    # ㅈ ㅊ's long stroke: a straight bar, then a slanted leg. The bar is traced like the straight strokes; the leg is fitted on
    # its own below, then the two are joined where the leg meets the bar
    heads = {}
    for k, P in enumerate(S):
        if closed[k] or fixed[k] or len(P) < (3 if rect[k] else 4): continue   # also a ㄱ whose leg slants (its trace failed)
        a0, b0 = np.array(P[0]), np.array(P[1])
        if not (abs(a0[0] - b0[0]) < 1e-6 or abs(a0[1] - b0[1]) < 1e-6): continue
        r = snap_line(m, Ps[k][0], Ps[k][1], h)
        if r is None: continue
        a, b = r; u = (b - a) / np.hypot(*(b - a)); mid = (a + b) / 2
        if not inside(m, mid): continue
        heads[k] = (walk(m, mid, -u, h, zone[G[k]]), walk(m, mid, u, h, zone[G[k]]), u)
        Ps[k] = Ps[k][1:]
    sk = skeletonize(m); sy_, sx_ = np.nonzero(sk); T = np.stack([sx_, sy_], 1).astype(float)
    def free_T():   # centre-line pixels no fitted stroke (or traced bar) covers yet
        fx = [Ps[k] for k in range(len(Ps)) if fixed[k]] + [np.array([st, en]) for st, en, u in heads.values()]
        return T[np.min(np.stack([seg_dist(T, P) for P in fx], 1), 1) > 1.6 * h] if fx and len(T) else T
    for k in list(heads):
        # the leg may cross bars of its own letter (ㅋ's middle bar), never strokes of the other letters or its own bar
        st_, en_, _ = heads[k]; zl, zh = zone[G[k]]; Tf = T[np.all(T >= zl, 1) & np.all(T <= zh, 1)]
        avoid = [np.array([st_, en_])] + [Ps[j] for j in range(len(Ps)) if fixed[j] and G[j] != G[k]] + [np.array([a_, b_]) for j, (a_, b_, _) in heads.items() if j != k]
        if len(Tf): Tf = Tf[np.min(np.stack([seg_dist(Tf, P) for P in avoid], 1), 1) > 1.6 * h]
        if len(Tf) < 5: continue
        on = set(map(tuple, Tf.astype(int)))
        s0 = tuple(Tf[np.hypot(*(Tf - Ps[k][0]).T).argmin()].astype(int))
        if np.hypot(*(np.array(s0) - Ps[k][0])) > 4 * h: continue
        comp = {s0}; dq = deque([s0])
        while dq:
            c = dq.popleft()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (c[0] + dx, c[1] + dy)
                    if n in on and n not in comp: comp.add(n); dq.append(n)
        C = np.array(sorted(comp)); top = tuple(C[C[:, 1].argmin()])
        deg = {c: sum((c[0] + dx, c[1] + dy) in comp for dx in (-1, 0, 1) for dy in (-1, 0, 1)) - 1 for c in comp}
        ends = [c for c in comp if deg[c] == 1 and c[1] > top[1] + 2 * h]
        if not ends: continue
        end = max(ends, key=lambda c: c[1] - .5 * c[0])                      # down and to the left: where the leg ends
        par = {top: None}; dq = deque([top])
        while dq:
            c = dq.popleft()
            if c == end: break
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (c[0] + dx, c[1] + dy)
                    if n in comp and n not in par: par[n] = c; dq.append(n)
        if end not in par: continue
        path = []; c = end
        while c is not None: path.append(c); c = par[c]
        path = np.array(path[::-1], float)
        if len(path) < 3: continue
        path = cv2.approxPolyDP(path.astype(np.float32)[:, None, :], 1.6, False)[:, 0, :].astype(float)
        v = path[-1] - path[-2]; path[-1] = path[-1] + v / max(1e-6, np.hypot(*v)) * .6 * h
        Ps[k] = path; fixed[k] = True
    # rings (ㅇ, ㅎ's circle): fitted onto their own piece of ink, which never touches the other strokes
    cs, hier = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    rings = []   # round holes (not ㅁ's square one), grown by a stroke width: the ring round each (it may touch other strokes)
    for i, c in enumerate(cs):
        if hier is None or hier[0][i][3] < 0: continue
        x, y, w, hh = cv2.boundingRect(c)
        if w > 3 and hh > 3 and cv2.contourArea(c) / (w * hh) < .88: rings.append((x - 2 * h, y - 2 * h, w + 4 * h, hh + 4 * h))
    for k, P in enumerate(Ps):
        if not closed[k] or not rings: continue
        c = P.mean(0); x0, y0, w, hh = min(rings, key=lambda r: np.hypot(r[0] + r[2] / 2 - c[0], r[1] + r[3] / 2 - c[1]))
        pw, ph = np.ptp(P[:, 0]), np.ptp(P[:, 1])
        if .45 < w / (pw + 2 * h) < 2.2 and .45 < hh / (ph + 2 * h) < 2.2 and abs(x0 + w / 2 - c[0]) < max(w, pw) and abs(y0 + hh / 2 - c[1]) < max(hh, ph):
            Ps[k] = fit_box(P, (np.array([x0, y0], float), np.array([x0 + w, y0 + hh], float)), h); fixed[k] = True
    # the rest (curves like ㅅ ㅈ ㅊ, and any straight stroke the tracing missed): matched onto the font's centre lines
    # that no traced stroke covers, by stretching and moving each one (iterative closest point, per-axis scale + shift)
    loose = [k for k in range(len(Ps)) if not fixed[k]]
    if loose:
        T = free_T()
        if len(T) >= 5:
            def samp(P): return np.concatenate([a1 + (b1 - a1) * t[:, None] for a1, b1 in zip(P[:-1], P[1:]) for t in [np.linspace(0, 1, max(2, int(np.hypot(*(b1 - a1)) / 2)))]])
            P0 = {k: Ps[k].copy() for k in loose}
            for it in range(14):
                Dl = np.stack([seg_dist(T, Ps[k]) for k in loose], 1); own = Dl.argmin(1)
                for j, k in enumerate(loose):
                    zl, zh = zone[G[k]]
                    Tk = T[(own == j) & (Dl[:, j] < 5 * h) & np.all(T >= zl, 1) & np.all(T <= zh, 1)]   # only centre lines near this stroke, in its letter's area
                    if len(Tk) < 5: continue
                    P = Ps[k]; Sm = samp(P)
                    d = np.hypot(Sm[:, None, 0] - Tk[None, :, 0], Sm[:, None, 1] - Tk[None, :, 1])
                    src = np.concatenate([Sm, Sm[d.argmin(0)]]); dst = np.concatenate([Tk[d.argmin(1)], Tk])
                    Pn = P.copy()
                    if np.ptp(src[:, 0]) > 2 * h and np.ptp(src[:, 1]) > 2 * h:   # spread both ways: a full affine fit (lets ㄱ's leg slant)
                        A = np.concatenate([src, np.ones((len(src), 1))], 1)
                        M = np.linalg.lstsq(A, dst, rcond=None)[0]; det = np.linalg.det(M[:2])
                        if .3 < det < 3: Pn = np.concatenate([P, np.ones((len(P), 1))], 1) @ M
                        else: Pn = P + (dst - src).mean(0)
                    else:
                      for ax in (0, 1):
                          A = np.stack([src[:, ax], np.ones(len(src))], 1)
                          if np.ptp(src[:, ax]) < 2 * h:   # flat along this axis: shift only
                              Pn[:, ax] = P[:, ax] + (dst[:, ax] - src[:, ax]).mean()
                          else:
                              sc, tr = np.linalg.lstsq(A, dst[:, ax], rcond=None)[0]; sc = float(np.clip(sc, .6, 1.6))
                              tr = (dst[:, ax] - sc * src[:, ax]).mean(); Pn[:, ax] = sc * P[:, ax] + tr
                    # never more than twice or half the starting size, and never far from where it started
                    for ax in (0, 1):
                        w0, w1 = np.ptp(P0[k][:, ax]), np.ptp(Pn[:, ax])
                        if w0 > 2 * h and not .67 <= w1 / w0 <= 1.5:
                            c = Pn[:, ax].mean(); Pn[:, ax] = c + (P0[k][:, ax] - P0[k][:, ax].mean()) * np.clip(w1 / w0, .67, 1.5)
                    if np.hypot(*(Pn.mean(0) - P0[k].mean(0))) > 5 * h: continue
                    Ps[k] = Pn
    for k, (st, en, u) in heads.items():
        c = Ps[k]; foot = st + u * np.clip(np.dot(c[0] - st, u), 0, np.dot(en - st, u))
        Ps[k] = np.concatenate([[st], [foot], c[1:]])
    # last: each fitted curve (or leg) follows the font's own centre line between its two ends, where that fits the ink better
    if loose:
        D = np.stack([seg_dist(px, P) for P in Ps], 1); lab = D.argmin(1)
        for k in loose:
            q = px[lab == k]
            if len(q) < 8: continue
            q = main_piece(q); k2 = skel_path(q, Ps[k], h, m.shape)
            if k2 is None or len(k2) < 2: continue
            if on_ink(m, k2) > on_ink(m, Ps[k]) + .02 and .6 < plen(k2) / max(1, plen(Ps[k])) < 1.6 and in_zone(k, k2): Ps[k] = k2
    D = np.stack([seg_dist(px, P) for P in Ps], 1)
    lab = D.argmin(1); dmin = D.min(1)
    L = np.full(m.shape, -1, int); L[ys, xs] = lab
    strokes, bad = [], []
    for s in range(len(Ps)):
        reg = (L == s).astype(np.uint8)
        if reg.sum() < 8: bad.append(s); strokes.append(''); continue
        reg = cv2.dilate(reg, np.ones((3, 3), np.uint8), iterations=1) & m.astype(np.uint8)   # a hair of overlap: no seams between strokes
        cs, _ = cv2.findContours(reg, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        d = ''
        for c in cs:
            if cv2.contourArea(c) < 3: continue
            c = cv2.approxPolyDP(c, 0.6, True)[:, 0, :]
            d += 'M' + 'L'.join(f'{round(x / R)} {round(900 - y / R)}' for x, y in c) + 'Z'
        strokes.append(d)
    meds = []
    for P in Ps:
        g = np.stack([P[:, 0] / R, 900 - P[:, 1] / R], 1)
        step = max(1, round(len(g) / 12)); keep = list(range(0, len(g), step))
        if keep[-1] != len(g) - 1: keep.append(len(g) - 1)
        meds.append([[int(round(x)), int(round(y))] for x, y in g[keep]])
    # how much ink is far from every stroke path (a sign the split went wrong)
    far = float((dmin > 2.2 * h).mean())
    return {'strokes': strokes, 'medians': meds}, (bad, far, fixed.count(False) - sum(closed))

if __name__ == '__main__':
    gen = json.load(open('gen.json', encoding='utf-8')); grp = json.load(open('groups.json', encoding='utf-8'))
    only = sys.argv[1] if len(sys.argv) > 1 else None
    out, report = {}, {}
    from multiprocessing import Pool
    todo = [(ch, S, grp.get(ch)) for ch, S in gen.items() if not only or ch in only]
    with Pool(7) as pool: res = pool.starmap(split, todo, chunksize=8)
    for (ch, S, _), (r, info) in zip(todo, res):
        if r is None: report[ch] = info; continue
        out[ch] = r; bad, far, loose = info
        if bad or far > .03: report[ch] = {'empty': [int(b) for b in bad], 'far': round(far, 3), 'loose': int(loose)}
    json.dump(out, open('split.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(report, open('report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(out), 'done,', len(report), 'flagged')
