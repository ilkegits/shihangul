"""Build ShiHangul's word files in dict/ from open sources kept outside the repo.

  python -X utf8 tools/krdict_parse.py C:/Users/ilkem/.shicards/korean-src     (once: the XML dump -> krdict.json)
  python -X utf8 tools/build_data.py  C:/Users/ilkem/.shicards/korean-src

Sources (see tools/README-data.md):
  krdict.json    한국어기초사전, the Korean learner's dictionary of the National Institute of Korean Language (NIKL), CC BY-SA 2.0 KR
  wikt5800.txt   NIKL's 2003 list of Korean words for learners in order of frequency, as mirrored on Wiktionary
  ko_full.txt    word counts from film subtitles (OpenSubtitles 2018 via hermitdave/FrequencyWords, CC BY-SA 4.0)
  tatoeba/       Korean sentences with English translations (tatoeba.org, CC BY 2.0 FR)

Writes:
  dict/ko-en.tsv     the dictionary: word, pronunciation (when it differs from the spelling), meanings, kind, level
  dict/more/N.tsv    1,000 lines each, line for line with ko-en.tsv: each sense's full explanation and a few example phrases
  dict/topik.tsv     the level lists TOPIK 1 to 6
  dict/sentences.tsv example sentences with English for the level words
"""
import sys, os, json, re, bz2, collections

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dict')
os.makedirs(OUT, exist_ok=True)

# ---------- Hangul ----------
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG = [''] + list('ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ')
def is_syl(c): return '가' <= c <= '힣'
def dec(c):
    n = ord(c) - 0xAC00
    return CHO[n // 588], JUNG[n % 588 // 28], JONG[n % 28]
def com(c, v, j=''): return chr(0xAC00 + CHO.index(c) * 588 + JUNG.index(v) * 28 + JONG.index(j))
def add_jong(s, j):
    if not s or not is_syl(s[-1]): return None
    c, v, old = dec(s[-1])
    return None if old else s[:-1] + com(c, v, j)
HANGUL_WORD = re.compile(r'^[가-힣]+(?: [가-힣]+)*$')

# ---------- the dictionary ----------
D = json.load(open(os.path.join(SRC, 'krdict.json'), encoding='utf8'))
POS = {'명사': 'n', '동사': 'v', '형용사': 'adj', '부사': 'adv', '관형사': 'det', '접사': 'affix', '어미': 'ending', '의존 명사': 'n', '감탄사': 'interj', '조사': 'particle',
       '대명사': 'pron', '수사': 'num', '보조 동사': 'v', '보조 형용사': 'adj', '품사 없음': '', '': ''}
UNIT = {'관용구': 'idiom', '구': 'phrase', '문법‧표현': 'grammar', '속담': 'proverb'}
BAND = {'초급': 1, '중급': 2, '고급': 3}

RR_C = dict(zip(CHO, 'g kk n d tt r m b pp s ss - j jj ch k t p h'.split()))
RR_V = dict(zip(JUNG, 'a ae ya yae eo e yeo ye o wa wae oe yo u wo we wi yu eu ui i'.split()))
RR_J = {'': '', 'ㄱ': 'k', 'ㄲ': 'k', 'ㄳ': 'k', 'ㄴ': 'n', 'ㄵ': 'n', 'ㄶ': 'n', 'ㄷ': 't', 'ㄹ': 'l', 'ㄺ': 'k', 'ㄻ': 'm', 'ㄼ': 'l', 'ㄽ': 'l', 'ㄾ': 'l', 'ㄿ': 'p', 'ㅀ': 'l', 'ㅁ': 'm', 'ㅂ': 'p', 'ㅄ': 'p',
        'ㅅ': 't', 'ㅆ': 't', 'ㅇ': 'ng', 'ㅈ': 't', 'ㅊ': 't', 'ㅋ': 'k', 'ㅌ': 't', 'ㅍ': 'p', 'ㅎ': 't'}
def naive_rr(w):   # letter for letter, only to spot a romanised word standing in for a meaning
    return ''.join((RR_C[dec(c)[0]].replace('-', '') + RR_V[dec(c)[1]] + RR_J[dec(c)[2]]) if is_syl(c) else '' for c in w)
def clean_en(s):
    return re.sub(r'\s+', ' ', s or '').strip().strip(';,').strip()
def sense_gloss(e, s):
    """one sense as a short English gloss: KRDict's equivalents 'go; travel' become 'go, travel' (the app splits senses on '; ')"""
    en = s['en']
    lem = clean_en(en[0]) if en else ''
    dfn = clean_en(en[1]) if en else ''
    lem = re.sub(r'\(?no equivalent expression\)?', '', lem, flags=re.I).strip(' ;,')
    kind = POS.get(e['pos'], '')
    if kind in ('particle', 'ending', 'affix') or e['unit'] == '문법‧표현' or e['pos'] in ('의존 명사', '보조 동사', '보조 형용사'):
        lem = ''   # KRDict gives the romanised form here ("eun"); the explanation is the meaning
    parts = [p.strip() for p in re.split(r'\s*;\s*', lem) if p.strip()]
    seen, keep = set(), []
    rr = naive_rr(e['w'])
    for p in parts:
        k = p.lower()
        if re.sub(r'[\s\-]', '', k) == rr and kind != 'n': continue   # the word itself in Latin letters, KRDict's stand-in where English has no word
        if kind in ('v', 'adj') and re.fullmatch(r'[a-z\-]+da', k) and len(e['w']) <= 3 and not k.endswith('nda'): continue
        if k not in seen: seen.add(k); keep.append(p)
    g = ', '.join(keep[:4])
    if kind == 'v' and g and e['unit'] == '단어' and not g.startswith('to '): g = 'to ' + g
    explained = False
    if not g:
        g = dfn.rstrip('.'); explained = True
        if len(g) > 110: g = g[:107].rsplit(' ', 1)[0] + '…'
    return g.replace('\t', ' '), dfn.replace('\t', ' '), explained

entries = []
for e in D:
    w = e['w'].strip()
    if not w or not e['senses']: continue
    gl, more, soft = [], [], []
    for s in e['senses']:
        g, dfn, explained = sense_gloss(e, s)
        if not g: continue
        soft.append(explained)
        phr = [x[1][0].rstrip('.') for x in s['ex'] if x[0] == '구' and x[1]][:3]
        sen = [x[1][0] for x in s['ex'] if x[0] == '문장' and x[1]][:1]
        gl.append(g); more.append((dfn, phr, sen))
    if not gl: continue
    pron = re.sub('[ːˑ]', '', (e['pron'][0] if e['pron'] else '')).strip()
    if pron == w or not re.match(r'^[가-힣 ]+$', pron): pron = ''
    kind = UNIT.get(e['unit']) or POS.get(e['pos'], '')
    entries.append({'w': w, 'p': pron, 'gl': gl, 'soft': soft, 'more': more, 'kind': kind, 'band': BAND.get(e['lv'], 0), 'unit': e['unit'], 'pos': e['pos'], 'forms': [f[0] for f in e['forms'] if f[0]], 'id': e['id']})
print('dictionary entries', len(entries))

# ---------- how common a word is ----------
rank5800 = {}
for m in re.finditer(r'^: \[\[([^\]|]+)', open(os.path.join(SRC, 'wikt5800.txt'), encoding='utf8').read(), re.M):
    w = m.group(1).strip()
    if w not in rank5800: rank5800[w] = len(rank5800) + 1
print('learner frequency list', len(rank5800))
cnt = {}
for l in open(os.path.join(SRC, 'ko_full.txt'), encoding='utf8'):
    a = l.split()
    if len(a) == 2: cnt[a[0]] = int(a[1])

PART = ['', '이', '가', '을', '를', '은', '는', '에', '의', '도', '와', '과', '로', '으로', '에서', '만', '까지', '부터', '한테', '에게', '이랑', '랑', '하고', '처럼', '보다', '이나', '나',
        '야', '이야', '이에요', '예요', '입니다', '이다', '인', '이라', '라', '이라고', '라고', '들', '들이', '들은', '들을', '들도', '께', '께서', '에는', '에도', '에서는', '에서도', '으로는', '요', '이요',
        '이죠', '죠', '이지', '지', '인데', '이니까', '니까', '였어', '이었어', '였다', '이었다', '이네', '네', '이네요', '네요', '이고', '고', '입니까', '인가', '일', '이면', '면', '이라도', '라도', '에게서', '한테서', '마다', '밖에', '씩', '뿐', '조차', '마저']
STEM_END = ['고', '지', '게', '기', '다', '자', '는', '네', '던', '거나', '고요', '지만', '는데', '죠', '지요', '겠어', '겠다', '겠어요', '겠습니다', '기가', '기를', '기도', '기는', '기에', '고는', '도록', '든지', '나', '네요', '잖아', '잖아요', '는다', '습니다', '습니까', '더라', '다가', '자마자', '긴']
A_END = ['', '요', '서', '도', '야', '라', '야지', '야죠', '서요', '봐', '줘', '주세요', '보세요']
PAST_END = ['다', '어', '어요', '습니다', '지', '지만', '는데', '으면', '던', '을', '고', '네', '니', '죠', '잖아', '으니까', '어야', '거든', '나', '네요', '습니까', '겠다', '을까']
N_END = ['면', '니까', '러', '려고', '세요', '시', '십시오', '며', '면서', '니', '시고', '세', '셔', '셨어', '셨다', '려면', '므로', '나']
L_END = ['', '게', '게요', '까', '까요', '래', '래요', '수', '거야', '때', '지', '걸', '줄', '거예요', '겁니다', '수록', '테니까', '뿐']
NN_END = ['', '데', '다', '지', '가', '다고', '다면', '데요', '답니다']

def a_form(stem, forms):
    """the 아/어 form of a verb or adjective: KRDict's own when it lists one, else by the regular rule"""
    for f in forms:
        if f.endswith('니') or f.endswith('니다') or f.endswith('는') or f == stem: continue
        if f[:-1] == stem and f[-1] in '은': continue
        if add_jong(stem, 'ㄴ') == f: continue
        if is_syl(f[-1]) and dec(f[-1])[2] == '': return f
    if not stem or not is_syl(stem[-1]): return None
    c, v, j = dec(stem[-1])
    if stem.endswith('하'): return stem[:-1] + '해'
    if j: return stem + ('아' if v in 'ㅏㅗ' else '어')
    if v in 'ㅏㅓㅐㅔ': return stem
    if v == 'ㅗ': return stem[:-1] + com(c, 'ㅘ')
    if v == 'ㅜ': return stem[:-1] + com(c, 'ㅝ')
    if v == 'ㅣ': return stem[:-1] + com(c, 'ㅕ')
    if v == 'ㅡ':
        pv = dec(stem[-2])[1] if len(stem) > 1 and is_syl(stem[-2]) else 'ㅓ'
        return stem[:-1] + com(c, 'ㅏ' if pv in 'ㅏㅗ' else 'ㅓ')
    return stem + '어'
def n_base(stem, forms):
    for f in forms:
        if f.endswith('니') and not f.endswith('습니') and len(f) > 1: return f[:-1]
    if not stem or not is_syl(stem[-1]): return None
    c, v, j = dec(stem[-1])
    return stem + '으' if j not in ('', 'ㄹ') else (stem if j == '' else stem[:-1] + com(c, v))
def surfaces(e):
    """the ways a word shows up in running text: a noun with its particles, a verb or adjective conjugated"""
    w = e['w']
    if ' ' in w: return [w]
    if e['kind'] in ('v', 'adj') and w.endswith('다') and len(w) > 1:
        stem, out = w[:-1], set()
        for x in STEM_END: out.add(stem + x)
        A = a_form(stem, e['forms'])
        if A:
            for x in A_END: out.add(A + x)
            P = add_jong(A, 'ㅆ')
            if P:
                for x in PAST_END: out.add(P + x)
        N = n_base(stem, e['forms'])
        if N and is_syl(N[-1]):
            for x in N_END: out.add(N + x)
            if dec(N[-1])[2] == '':
                for j, ends in (('ㄹ', L_END), ('ㄴ', NN_END)):
                    B = add_jong(N, j)
                    for x in ends: out.add(B + x)
                B = add_jong(N, 'ㅂ')
                out.update([B + '니다', B + '니까', B + '시다'])
        for f in e['forms']: out.add(f)
        out.add(w)
        return list(out)
    return [w + p for p in PART]
def count_surfaces(e):
    w = e['w']
    if e['kind'] in ('v', 'adj') and w.endswith('다') and len(w) > 1 and is_syl(w[-2]) and dec(w[-2])[2] == 'ㄹ':
        return [s for s in e['surf'] if s.startswith(w[:-1]) and len(s) > len(w) - 1]   # not the bare stem either: 날 is also 'me', 줄 'line'
    return e['surf']

for e in entries:
    e['surf'] = surfaces(e)
    e['freq'] = sum(cnt.get(s, 0) for s in count_surfaces(e))
    e['rank'] = rank5800.get(e['w'], 0)

# ---------- TOPIK levels ----------
# KRDict grades about 12,000 entries beginner (초급) or intermediate (중급), the two bands TOPIK I (levels 1-2) and the first
# half of TOPIK II (levels 3-4) test, and calls the rest advanced (고급). There is no official word list per TOPIK level, so
# each band is split in two by how common a word is: NIKL's own learner frequency list first, film subtitles after it.
def order_key(e): return (0, e['rank']) if e['rank'] else (1, -e['freq'])
by_word = collections.defaultdict(list)
for e in entries:
    if e['unit'] in ('단어', '구') and HANGUL_WORD.match(e['w']) and e['kind'] not in ('affix', 'ending', 'particle'): by_word[e['w']].append(e)
words = []
for w, es in by_word.items():
    graded = [e for e in es if e['band']]
    if not graded: continue
    band = min(e['band'] for e in graded)
    es.sort(key=lambda e: (e['band'] or 9, order_key(e)))
    words.append({'w': w, 'band': band, 'es': es, 'rank': min([e['rank'] for e in es if e['rank']] or [0]), 'freq': max(e['freq'] for e in es)})
EXTRA1 = ['한국어', '한국', '서울', '한글', '김치', '영어', '미국', '중국', '일본']   # everyday names KRDict leaves ungraded
for w in EXTRA1:
    if w in by_word and not any(x['w'] == w for x in words):
        words.append({'w': w, 'band': 1, 'es': by_word[w], 'rank': 1, 'freq': 10 ** 9})
def rank_in(ws):
    """a word's place in its band: the better of its place by NIKL's learner list and its place by subtitle count"""
    a = {x['w']: i for i, x in enumerate(sorted(ws, key=lambda x: (0, x['rank']) if x['rank'] else (1, 0)))}
    na = sum(1 for x in ws if x['rank'])
    b = {x['w']: i for i, x in enumerate(sorted(ws, key=lambda x: -x['freq']))}
    for x in ws:
        pa = a[x['w']] if x['rank'] else 10 ** 9
        pb = b[x['w']] if x['freq'] else 10 ** 9
        x['pos'] = (min(pa, pb), pa + pb if pa < 10 ** 9 and pb < 10 ** 9 else 10 ** 9 + min(pa, pb), x['w'])
    return sorted(ws, key=lambda x: x['pos'])
SIZES = {1: [800, None], 2: [3500, None], 3: [4500, 4500]}   # band -> size of its first level, size of its second (None = the rest)
levels = {}
for band in (1, 2, 3):
    ws = [x for x in words if x['band'] == band]
    if band == 3: ws = [x for x in ws if x['rank'] or x['freq'] >= 3]
    ws = rank_in(ws)
    a, b = SIZES[band]
    levels[band * 2 - 1] = ws[:a]
    levels[band * 2] = ws[a:] if b is None else ws[a:a + b]
level_of = {}
for lv, ws in levels.items():
    for x in ws: level_of[x['w']] = lv
print('levels', {lv: len(ws) for lv, ws in levels.items()})

def card_meaning(x):
    """the meanings on a level word's line: the main entry's senses, then the first sense of each other word spelled the same"""
    out, seen = [], set()
    def add(g):
        k = g.lower()
        if k not in seen and g: seen.add(k); out.append(g)
    if x['w'] in GLOSS: return GLOSS[x['w']]
    main = x['es'][0]
    real = [g for g, soft in zip(main['gl'], main['soft']) if not soft]
    for g in (real or main['gl'][:1])[:3]: add(g)
    for e in x['es'][1:4]:
        if e['band'] == x['band'] and not e['soft'][0]: add(e['gl'][0])   # only the words of the same grade: 눈 "eye; snow", not 눈 "bud" (advanced)
    return '; '.join(out)
# counters and other small words whose dictionary line is an explanation, not a word: written by hand, like a textbook's word list
GLOSS = {'년': 'year', '월': 'month', '일': 'day; work; one', '시': "o'clock", '분': 'minute; person (polite)', '초': 'second', '명': 'people (counter)', '개': 'things (counter); dog',
         '번': 'time, number (counter)', '살': 'years old', '원': 'won (Korean money)', '권': 'books (counter)', '잔': 'cup, glass', '층': 'floor, storey', '마리': 'animals (counter)',
         '장': 'sheets (counter)', '대': 'machines, cars (counter)', '병': 'bottle; illness', '수': 'way, possibility', '줄': 'line, row; how to', '데': 'place, point', '씨': 'Mr., Ms.; seed',
         '때문': 'because of', '중': 'middle; during', '등': 'back; and so on', '쪽': 'side, direction; page', '번째': '-th (first, second …)', '개월': 'months', '주': 'week', '달': 'month; moon',
         '해': 'year; sun', '것': 'thing', '거': 'thing (spoken form of 것)', '때': 'time, when', '분': 'minute; person (polite)', '적': 'time, experience', '곳': 'place', '뿐': 'only, just',
         '만': 'ten thousand', '백': 'hundred', '천': 'thousand', '억': 'hundred million', '네': 'yes; four; your', '내': 'my; inside', '제': 'my (polite)', '저': 'I (polite); that', '이': 'this; tooth; two',
         '그': 'that; he', '안': 'inside; not', '못': 'cannot; nail', '수': 'way, possibility', '아니': 'no; not', '시간': 'time; hour', '호': 'number (room, house)', '회': 'time, round; raw fish',
         '도': 'degree; province', '세': 'three; years old', '한': 'one', '두': 'two', '말': 'words, speech; horse', '눈': 'eye; snow', '배': 'stomach; boat; pear', '밤': 'night; chestnut',
         '차': 'car; tea', '사': 'four', '오': 'five', '육': 'six', '칠': 'seven', '팔': 'eight; arm', '구': 'nine', '십': 'ten', '삼': 'three', '영': 'zero'}
with open(os.path.join(OUT, 'topik.tsv'), 'w', encoding='utf8', newline='\n') as f:
    f.write('# TOPIK 1-6 word lists for ShiHangul. Words, meanings and grades: 한국어기초사전 (KRDict), National Institute of Korean Language, CC BY-SA 2.0 KR. '
            'KRDict grades words beginner / intermediate / advanced (TOPIK 1-2 / 3-4 / 5-6); each band is split in two by how common a word is '
            '(NIKL learner frequency list, then film subtitles). There is no official word list per TOPIK level. Built by tools/build_data.py\n')
    for lv in range(1, 7):
        for x in levels[lv]:
            f.write(f"{lv}\t{x['w']}\t{x['es'][0]['p']}\t{card_meaning(x)}\t{x['es'][0]['kind']}\n")

# ---------- the dictionary file ----------
def dkey(e):
    lv = level_of.get(e['w'], 9)
    # words spelled the same stay together, the everyday one first: 먹다 "to eat" (beginner, 25 senses) before 먹다 "to be deaf" (advanced, 1 sense)
    return (lv, 0 if e['band'] else 1, order_key(e), e['w'], e['band'] or 9, -len(e['gl'])) if lv < 9 else (9, 0 if e['unit'] == '단어' else 1, (1, -e['freq']), e['w'], e['band'] or 9, -len(e['gl']))
entries.sort(key=dkey)
def row_level(e):
    """a line's own level: the word's level for its everyday meaning; a rarer word spelled the same (먹다 "to be deaf", advanced)
    gets the first level of its own band"""
    lv = level_of.get(e['w'])
    if not lv: return ''
    if e['w'] in EXTRA1 and not e['band']: return lv
    if not e['band']: return ''
    return lv if e['band'] <= (lv + 1) // 2 else e['band'] * 2 - 1
MORE = os.path.join(OUT, 'more'); os.makedirs(MORE, exist_ok=True)
more_lines = []
with open(os.path.join(OUT, 'ko-en.tsv'), 'w', encoding='utf8', newline='\n') as f:
    f.write('# 한국어기초사전 (KRDict), National Institute of Korean Language, CC BY-SA 2.0 KR (krdict.korean.go.kr). TOPIK words first (levels 1 to 6), then the rest, common words first. '
            'word, pronunciation when it differs from the spelling, meanings (one sense between each "; "), kind, level. Built by tools/build_data.py\n')
    for e in entries:
        f.write(f"{e['w']}\t{e['p']}\t{'; '.join(x.replace('; ', ', ') for x in e['gl'])}\t{e['kind']}\t{row_level(e)}\n")
        more_lines.append(' || '.join(f"{d} | {' ; '.join(ph)} | {' ; '.join(se)}" for d, ph, se in e['more']).replace('\t', ' ').replace('\n', ' ').replace('colorless, orderless,', 'colorless, odorless,'))   # KRDict's own typo, in the water entry
# dict/more/N.tsv: lines N*1000 .. N*1000+999 of ko-en.tsv (not counting its first comment line). For each sense: KRDict's English
# explanation | example phrases split by " ; " | one example sentence; senses split by " || "
for i in range(0, len(more_lines), 1000):
    open(os.path.join(MORE, f'{i // 1000}.tsv'), 'w', encoding='utf8', newline='\n').write('\n'.join(more_lines[i:i + 1000]) + '\n')

# ---------- example sentences ----------
kor = {}
for l in bz2.open(os.path.join(SRC, 'tatoeba', 'kor_sentences.tsv.bz2'), 'rt', encoding='utf8'):
    a = l.rstrip('\n').split('\t')
    if len(a) >= 3: kor[a[0]] = a[2]
links = collections.defaultdict(list)
need = set()
for l in bz2.open(os.path.join(SRC, 'tatoeba', 'kor-eng_links.tsv.bz2'), 'rt', encoding='utf8'):
    a = l.split()
    if len(a) == 2 and a[0] in kor: links[a[0]].append(a[1]); need.add(a[1])
eng = {}
for l in bz2.open(os.path.join(SRC, 'tatoeba', 'eng_sentences.tsv.bz2'), 'rt', encoding='utf8'):
    a = l.rstrip('\n').split('\t')
    if len(a) >= 3 and a[0] in need: eng[a[0]] = a[2]
surf2w = collections.defaultdict(set)
for lv in range(1, 7):
    for x in levels[lv]:
        for e in x['es']:
            for s in e['surf']: surf2w[s].add(x['w'])
tok = re.compile(r'[가-힣]+')
per = collections.defaultdict(list)
for kid, ks in kor.items():
    ens = [eng[i] for i in links.get(kid, []) if i in eng]
    if not ens or not (6 <= len(ks) <= 34) or re.search(r'[A-Za-z0-9]', ks): continue
    toks = tok.findall(ks)
    if not toks or len(toks) > 7: continue
    found = [surf2w.get(t) for t in toks]
    if any(not x for x in found): continue   # every word of the sentence is one a learner can look up
    hard = max(min(level_of[w] for w in ws) for ws in found)
    en = min(ens, key=len)
    for ws in found:
        for w in ws:
            if len(w) == 1 and len(ws) > 1: continue
            per[w].append((hard, len(ks), ks, en, kid))
n = 0
with open(os.path.join(OUT, 'sentences.tsv'), 'w', encoding='utf8', newline='\n') as f:
    f.write('# Example sentences from Tatoeba (tatoeba.org, CC BY 2.0 FR), matched to the TOPIK words they use; easiest first. word, Korean, English, Tatoeba id. Built by tools/build_data.py\n')
    for w in sorted(per, key=lambda w: (level_of[w], w)):
        seen = set()
        for hard, ln, ks, en, kid in sorted(per[w])[:4]:
            if ks in seen: continue
            seen.add(ks); f.write(f'{w}\t{ks}\t{en}\t{kid}\n'); n += 1
print('sentences', n, 'for', len(per), 'words')

# ---------- a look at the result ----------
for lv in range(1, 7):
    ws = levels[lv]
    print(f'TOPIK {lv}: {len(ws)}  first: {" ".join(x["w"] for x in ws[:28])}')
    print(f'          last: {" ".join(x["w"] for x in ws[-18:])}')
json.dump({str(lv): len(ws) for lv, ws in levels.items()}, open(os.path.join(OUT, 'counts.json'), 'w'))
