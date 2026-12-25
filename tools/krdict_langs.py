"""Spanish and French for the dictionary, from KRDict itself: the Korean Learner's Dictionary (NIKL, CC BY-SA 2.0 KR) gives every
   sense a Spanish and a French word and explanation. Writes ko-langs.json next to the source, line for line with dict/ko-en.tsv:
   [word, {"es": [[gloss, explanation], ...], "fr": [...]}].
   python -X utf8 tools/krdict_langs.py C:/Users/ilkem/.shicards/korean-src"""
import sys, os, re, json, glob, html, tempfile, multiprocessing
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
TAG = re.compile(r'^\s*<(/?)(\w+)((?:\s+\w+="[^"]*")*)\s*(/?)>\s*$'); ATT = re.compile(r'(\w+)="([^"]*)"')
un = lambda s: re.sub(r'\s+', ' ', html.unescape(html.unescape(s))).strip()
LANG = {'스페인어': 'es', '프랑스어': 'fr'}
def read(fn):
    """one source file: a list per entry of {lang: [lemma, definition]} per sense, in the order krdict.json has them"""
    order, senses, sense, eq = [], None, None, None
    for line in open(fn, encoding='utf8', errors='replace'):
        m = TAG.match(line)
        if not m: continue
        close, tag, atts, selfc = m.groups()
        if tag == 'LexicalEntry':
            if close: order.append(senses); senses = None
            else: senses = []
        elif tag == 'Sense' and senses is not None:
            if close: senses.append(sense); sense = None
            else: sense = {}
        elif tag == 'Equivalent' and sense is not None:
            if close:
                l = LANG.get(eq.get('language'))
                if l: sense[l] = [eq.get('lemma', ''), eq.get('definition', '')]
                eq = None
            else: eq = {}
        elif tag == 'feat' and eq is not None:
            a = dict(ATT.findall(atts)); eq.setdefault(a.get('att'), un(a.get('val', '')))
    return order
def main():
    with multiprocessing.Pool(3) as pool: order = [x for part in pool.map(read, sorted(glob.glob(os.path.join(SRC, 'krdict', '*.xml'))), 1) for x in part]
    # build_data.py up to the place where it writes the dictionary: the same entries, in the same order
    code = open(os.path.join(HERE, 'build_data.py'), encoding='utf8').read().split('MORE = os.path.join')[0]
    code = re.sub(r'^OUT = .*$', lambda m: 'OUT = ' + repr(tempfile.mkdtemp()), code, flags=re.M).replace('os.path.abspath(__file__)', repr(HERE))
    code = code.replace("    gl, more, soft = [], [], []\n", "    gl, more, soft = [], [], []; at = []\n").replace("        if not g: continue\n", "        if not g: continue\n        at.append(s)\n").replace("entries.append({'w': w,", "entries.append({'at': at, 'D': e, 'w': w,")
    G = {'__name__': 'x', '__file__': os.path.join(HERE, 'build_data.py')}
    exec(compile(code, 'build_data', 'exec'), G)
    D, entries, POS = G['D'], G['entries'], G['POS']
    assert len(D) == len(order), (len(D), len(order))
    for e, ss in zip(D, order):
        assert len(e['senses']) == len(ss); e['tr'] = ss
    def gloss(e, x):
        lem, dfn = x
        lem = re.sub(r"\((No hay expresión equivalente|Pas d.expression équivalente)\)", '', lem, flags=re.I).strip(' ;,.')
        if POS.get(e['pos'], '') in ('particle', 'ending', 'affix') or e['unit'] == '문법‧표현' or e['pos'] in ('의존 명사', '보조 동사', '보조 형용사'): lem = ''
        seen, keep = set(), []
        for p in re.split(r'\s*[;,]\s*(?![^()]*\))', lem):
            p = re.sub(r'^\((?:n|adj|adv|v)\.\)\s*', '', p).strip()
            if p and p.lower() not in seen: seen.add(p.lower()); keep.append(p)
        g = ', '.join(keep[:4])
        if not g:
            g = dfn.rstrip('.')
            if len(g) > 110: g = g[:107].rsplit(' ', 1)[0] + '…'
        return [g.replace('\t', ' ').replace('; ', ', '), dfn.replace('\t', ' ')]
    out = []
    for e in entries:
        ids = {id(s): i for i, s in enumerate(e['D']['senses'])}
        row = {}
        for l in ('es', 'fr'):
            L = [gloss(e['D'], e['D']['tr'][ids[id(s)]].get(l, ['', ''])) for s in e['at']]
            if all(x[0] for x in L): row[l] = L
        out.append([e['w'], row])
    base = [l.rstrip('\r\n').split('\t') for l in open(os.path.join(HERE, '..', 'dict', 'ko-en.tsv'), encoding='utf8') if l[0] != '#']
    bad = sum(1 for a, b, e in zip(base, out, entries) if a[0] != b[0] or a[2] != '; '.join(x.replace('; ', ', ') for x in e['gl']))
    print('lines', len(base), len(out), 'not matching', bad, 'with es', sum('es' in x[1] for x in out), 'fr', sum('fr' in x[1] for x in out))
    assert len(base) == len(out) and not bad
    json.dump(out, open(os.path.join(SRC, 'ko-langs.json'), 'w', encoding='utf8'), ensure_ascii=False)
if __name__ == '__main__': main()
