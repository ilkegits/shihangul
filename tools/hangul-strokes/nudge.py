# for the last misses: start from a few nudged layouts (vowel and bottom letter moved up or down), keep the best fit
import json, sys
from multiprocessing import Pool
import split as A, split_v1 as B
from ensemble import score
def job(ch, S, G):
    best = (None, -1)
    for dv in (-10, -6, -3, 0, 3):
        for df in (-6, 0, 4):
            S2 = [[[x, y + (dv if g == 1 else df if g == 2 else 0)] for x, y in P] for P, g in zip(S, G)]
            for M in (A, B):
                try: r = M.split(ch, S2, G)[0]
                except Exception: continue
                if r is None: continue
                sc = score(ch, r)
                if sc > best[1]: best = (r, sc)
    return best
if __name__ == '__main__':
    gen = json.load(open('gen.json', encoding='utf-8')); grp = json.load(open('groups.json', encoding='utf-8'))
    out = json.load(open('split.json', encoding='utf-8')); left = json.load(open('left.json', encoding='utf-8'))
    todo = [(ch, gen[ch], grp[ch]) for ch in left]
    with Pool(7) as p: res = p.starmap(job, todo)
    still = {}
    for (ch, _, _), (r, sc) in zip(todo, res):
        if sc > left[ch]: out[ch] = r
        if max(sc, left[ch]) < .9: still[ch] = round(max(sc, left[ch]), 2)
    json.dump(out, open('split.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(still, open('left.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(still), 'still below 0.9:', still)
