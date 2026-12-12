"""Read the KRDict XML dump (한국어기초사전, NIKL, CC BY-SA 2.0 KR) into one compact JSON, krdict.json, next to it.
   The dump is not strict XML (stray control characters in some translations), so it is read line by line.
   python -X utf8 tools/krdict_parse.py C:/Users/ilkem/.shicards/korean-src"""
import sys, json, glob, os, re, html

src = sys.argv[1]
out = []
TAG = re.compile(r'^\s*<(/?)(\w+)((?:\s+\w+="[^"]*")*)\s*(/?)>\s*$')
ATT = re.compile(r'(\w+)="([^"]*)"')
un = lambda s: html.unescape(html.unescape(s)).strip()
for fn in sorted(glob.glob(os.path.join(src, 'krdict', '*.xml'))):
    stack = []   # [tag, feats dict, children list]
    for line in open(fn, encoding='utf8', errors='replace'):
        m = TAG.match(line)
        if not m: continue
        close, tag, atts, selfc = m.groups()
        a = dict(ATT.findall(atts))
        if tag == 'feat':
            if stack: stack[-1][1].setdefault(a.get('att'), []).append(un(a.get('val', '')))
            continue
        if close:
            if not stack or stack[-1][0] != tag: continue
            node = stack.pop()
            if stack: stack[-1][2].append(node)
            if tag == 'LexicalEntry':
                f, kids = node[1], node[2]
                g1 = lambda d, k: (d.get(k) or [''])[0]
                w, pron, forms, senses, rel = '', [], [], [], []
                for k in kids:
                    kt, kf, kk = k[0], k[1], k[2]
                    if kt == 'Lemma': w = g1(kf, 'writtenForm') or w   # a second Lemma holds only other spellings (버스: 버쓰, 뻐쓰); it must not wipe the word
                    elif kt == 'WordForm':
                        t = g1(kf, 'type')
                        if t == '발음': pron += kf.get('pronunciation', [])
                        elif t == '활용': forms.append([g1(kf, 'writtenForm'), g1(kf, 'pronunciation')])
                    elif kt == 'RelatedForm': rel.append([g1(kf, 'type'), g1(kf, 'writtenForm')])
                    elif kt == 'Sense':
                        en, exs = None, []
                        for s in kk:
                            if s[0] == 'Equivalent' and g1(s[1], 'language') == '영어': en = [g1(s[1], 'lemma'), g1(s[1], 'definition')]
                            elif s[0] == 'SenseExample': exs.append([g1(s[1], 'type'), s[1].get('example', [])])
                        senses.append({'def': g1(kf, 'definition'), 'en': en, 'ex': exs, 'note': g1(kf, 'annotation'), 'pat': kf.get('syntacticPattern', [])})
                out.append({'id': node[3], 'w': w, 'hn': g1(f, 'homonym_number'), 'unit': g1(f, 'lexicalUnit'), 'pos': g1(f, 'partOfSpeech'), 'lv': g1(f, 'vocabularyLevel'),
                            'cat': g1(f, 'semanticCategory'), 'origin': g1(f, 'origin'), 'pron': pron, 'forms': forms, 'senses': senses, 'rel': rel})
            continue
        node = [tag, {}, [], a.get('val')]
        if selfc:
            if stack: stack[-1][2].append(node)
        else: stack.append(node)
    print(fn, len(out), flush=True)
json.dump(out, open(os.path.join(src, 'krdict.json'), 'w', encoding='utf8'), ensure_ascii=False)
