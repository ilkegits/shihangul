// Checks (whole stories) tools/stories/rl_ko.js (the Read tab's Korean story frames and gap words) and prints sample stories.
//   node tools/stories/check_rl_ko.mjs            checks, then 3 sample stories (seed 1)
//   node tools/stories/check_rl_ko.mjs 7          the same with seed 7
//   node tools/stories/check_rl_ko.mjs 7 --all    checks, then every frame filled in once (for a full read-through)
// No packages. Exit code 1 when a check fails. Warnings do not fail.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..', '..');
const args = process.argv.slice(2);
const seed = Number(args.find(a => /^\d+$/.test(a)) ?? 1);
const showAll = args.includes('--all');

const src = fs.readFileSync(path.join(here, 'rl_ko.js'), 'utf8');
const fails = [], warns = [];
const fail = (kind, msg) => fails.push(`[${kind}] ${msg}`);
const warn = (kind, msg) => warns.push(`[${kind}] ${msg}`);

// ---- load: the file must be one statement, const RL = (() => { ... })();
if (!/^const RL = \(\(\) => \{/.test(src.trim()) || !/\}\)\(\);$/.test(src.trim())) fail('shape', 'rl_ko.js must be exactly: const RL = (() => { ... })();');
let RL;
try { RL = new Function(src + '\nreturn RL;')(); } catch (e) { console.error('rl_ko.js does not run: ' + e.message); process.exit(1); }

const KEYS = ['cat', 'gloss', 'home', 'base', 'T', 'kana', 'learn', 'name'];
for (const k of KEYS) if (!(k in RL)) fail('shape', `RL.${k} is missing`);
if (Object.keys(RL).sort().join() !== [...KEYS].sort().join()) fail('shape', `RL has other keys than ${KEYS.join(', ')}`);
const { cat = {}, gloss = {}, home = {}, base = {}, T = [], kana = {} } = RL;
if (RL.name !== '시시') fail('shape', 'RL.name must be 시시');
if (typeof RL.learn !== 'function') fail('shape', 'RL.learn must be a function');
if (!kana || typeof kana !== 'object' || Object.keys(kana).length) fail('shape', 'RL.kana must be an empty object');

const CATS = ['food', 'drink', 'place', 'person', 'animal', 'thing', 'act', 'skill', 'time', 'happy', 'low', 'taste', 'look', 'cond', 'weather', 'dish', 'fruit', 'gift', 'carry', 'town', 'pet', 'hobby'];
const MIN = { food: 30, drink: 12, place: 30, person: 8, animal: 12, thing: 30, act: 14, skill: 12, time: 6, happy: 3, low: 6, taste: 6, look: 6, cond: 8, weather: 5, dish: 10, fruit: 6, gift: 9, carry: 8, town: 8, pet: 3, hobby: 6 };
const NOUN = new Set(['food', 'drink', 'place', 'person', 'animal', 'thing', 'act', 'skill', 'time', 'dish', 'fruit', 'gift', 'carry', 'town', 'pet', 'hobby']);
const ADJ = new Set(['happy', 'low', 'taste', 'look', 'cond', 'weather']);
const PUNCT = new Set([',', '.', '!', '?', '“', '”']);
const ENDS = new Set(['.', '!', '?']);
// two-shape particles: written shape (after a consonant) -> shape after a vowel
const TWO = { '은': '는', '이': '가', '을': '를', '과': '와', '으로': '로', '이에요': '예요', '이었어요': '였어요', '아': '야', '이랑': '랑', '이나': '나', '이라는': '라는', '이라고': '라고' };
const VOWEL_SHAPES = new Set(Object.values(TWO));
const ONE = new Set(['밖에', '처럼', '뿐이었어요', '에', '에서', '도', '의', '만', '까지', '부터', '한테', '에게', '하고', '보다', '처럼', '마다', '입니다']);
const isHangul = c => c >= '가' && c <= '힣';
const hasHangul = s => [...s].some(isHangul);

// ---- the dictionaries
const ko = new Map(), topik = new Map();
for (const line of fs.readFileSync(path.join(root, 'dict', 'ko-en.tsv'), 'utf8').split('\n')) {
  if (!line || line[0] === '#') continue;
  const p = line.replace(/\r$/, '').split('\t'); if (p.length < 4) continue;
  (ko.get(p[0]) || ko.set(p[0], []).get(p[0])).push({ kind: p[3], level: p[4] || '' });
}
for (const line of fs.readFileSync(path.join(root, 'dict', 'topik.tsv'), 'utf8').split('\n')) {
  if (!line || line[0] === '#') continue;
  const p = line.replace(/\r$/, '').split('\t'); if (p.length < 2) continue;
  const lv = Number(p[0]); if (!topik.has(p[1]) || lv < topik.get(p[1])) topik.set(p[1], lv);
}
const kinds = w => (ko.get(w) || []).map(e => e.kind);

// ---- the fixed-word list G, read from the source: one entry per token, "token meaning" or "token=base meaning"
const gm = /const G = `([\s\S]*?)`\.split\('\|'\)/.exec(src);
if (!gm) fail('shape', 'cannot find const G = `...`.split(\'|\') in rl_ko.js');
else {
  const seenG = new Set();
  for (const raw of gm[1].split('|')) {
    const x = raw.trim(), i = x.indexOf(' ');
    if (i < 1) { fail('G', `bad entry "${x}"`); continue; }
    const tokPart = x.slice(0, i), meaning = x.slice(i + 1).trim();
    const [tok, b, extra] = tokPart.split('=');
    if (extra !== undefined || (b !== undefined && !b)) fail('G', `bad "=" in "${tokPart}"`);
    if (!meaning) fail('G', `${tok} has no meaning`);
    if (/=/.test(meaning)) fail('G', `"${x}": "=" belongs right after the token, before the meaning`);
    if (seenG.has(tok)) fail('G', `${tok} is listed twice`); seenG.add(tok);
    if (b !== undefined) {
      if (!/다$/.test(b)) fail('G', `${tok}: dictionary form ${b} does not end in 다`);
      if (!ko.has(b)) fail('dict', `${tok}: dictionary form ${b} is not in dict/ko-en.tsv`);
      else if (!kinds(b).some(k => k === 'v' || k === 'adj')) fail('dict', `${tok}: ${b} is not a verb or adjective in dict/ko-en.tsv (${kinds(b).join(', ')})`);
    }
  }
}

// ---- categories
const wordLevel = w => topik.get(w);
const above3 = [];
for (const k of Object.keys(cat)) if (!CATS.includes(k)) fail('category', `unknown category ${k}`);
for (const k of CATS) {
  const ws = cat[k];
  if (!Array.isArray(ws)) { fail('category', `${k} is missing`); continue; }
  if (ws.length < MIN[k]) fail('category', `${k} has ${ws.length} words, needs ${MIN[k]}`);
  const seen = new Set();
  for (const w of ws) {
    if (!w || /\s/.test(w) || !hasHangul(w)) fail('category', `${k}: bad word "${w}"`);
    if (seen.has(w)) fail('category', `${k}: ${w} is listed twice`); seen.add(w);
    if (!gloss[w]) fail('gloss', `${k}: ${w} has no meaning`);
    if (!ko.has(w)) { fail('dict', `${k}: ${w} is not in dict/ko-en.tsv`); continue; }
    if (!topik.has(w)) warn('topik', `${k}: ${w} is not in dict/topik.tsv`);
    else if (wordLevel(w) > 3) above3.push(`${w} (${wordLevel(w)})`);
    if (ADJ.has(k)) {
      if (!/다$/.test(w)) fail('adjective', `${k}: ${w} is not in the dictionary form`);
      if (!kinds(w).includes('adj')) fail('adjective', `${k}: ${w} is not an adjective in dict/ko-en.tsv (${kinds(w).join(', ')}); a verb's plain present is not its dictionary form`);
    }
    if (NOUN.has(k) && !kinds(w).includes('n')) warn('noun', `${k}: ${w} is not listed as a noun in dict/ko-en.tsv (${kinds(w).join(', ')})`);
  }
}

// ---- whole stories: [title, English, level 1-3, [[2|5|10, sentence, ...], ...]]
const gapOf = t => { const m = /^\{([a-z]+)(\d*)\}$/.exec(t); return m ? { kind: m[1], n: Number(m[2] || 1) } : null; };
const fixedTok = new Set();
const titles = new Set(), etitles = new Set();
const checkToken = (tok, where) => {
  fixedTok.add(tok);
  if (PUNCT.has(tok) || tok === RL.name) return;
  if (!(tok in home)) fail('home', `${where}: "${tok}" has no meaning`);
  if (tok.startsWith('-')) {
    const p = tok.slice(1);
    if (VOWEL_SHAPES.has(p)) fail('particle', `${where}: ${tok} is an after-vowel shape; write -${Object.keys(TWO).find(k => TWO[k] === p)} (the app picks the shape)`);
    else if (!(p in TWO) && !ONE.has(p)) warn('particle', `${where}: ${tok} is not a known particle`);
  }
};
if (T.length < 12) fail('stories', `${T.length} stories, needs 12 or more`);
T.forEach((t, fi) => {
  const at = `story ${fi + 1} "${t?.[0]}"`;
  if (!Array.isArray(t) || t.length !== 4 || typeof t[0] !== 'string' || typeof t[1] !== 'string' || ![1, 2, 3].includes(t[2]) || !Array.isArray(t[3])) { fail('stories', `${at}: must be [title, English, level 1-3, paragraphs]`); return; }
  if (titles.has(t[0])) fail('stories', `${at}: title is used twice`); titles.add(t[0]);
  if (etitles.has(t[1])) fail('stories', `${at}: English title is used twice`); etitles.add(t[1]);
  const most = {};
  t[3].forEach((p, pi) => {
    if (![2, 5, 10].includes(p[0]) || p.length < 2) { fail('stories', `${at}, paragraph ${pi + 1}: must start with 2, 5 or 10 and hold a sentence`); return; }
    p.slice(1).forEach((line, li) => {
      const where = `${at}, paragraph ${pi + 1}, sentence ${li + 1}`;
      if (line !== line.trim() || / {2}/.test(line)) fail('stories', `${where}: stray spaces`);
      const toks = line.split(' ');
      let open = 0;
      toks.forEach((tok, i) => {
        const next = toks[i + 1], prev = toks[i - 1];
        if (tok === '“') open++; if (tok === '”') open--;
        if (open < 0 || open > 1) fail('stories', `${where}: quotes do not match`);
        if (tok.includes('{') || tok.includes('}')) {
          const g = gapOf(tok);
          if (!g) { fail('gap', `${where}: bad gap ${tok}`); return; }
          if (g.kind === 'any') { if (prev !== '“' || next !== '”') fail('gap', `${where}: ${tok} must stand alone inside quotes`); return; }
          if (!cat[g.kind]) { fail('gap', `${where}: ${tok} has no category`); return; }
          most[g.kind] = Math.max(most[g.kind] || 0, g.n);
          if (ADJ.has(g.kind) && !['.', '!'].includes(next)) fail('grammar', `${where}: ${tok} (an adjective gap) must be the last word, right before . or !`);
          if (ADJ.has(g.kind) && open !== 1) fail('grammar', `${where}: ${tok} (an adjective gap) must be inside a quoted line`);
          return;
        }
        if (/[,.!?“”]/.test(tok) && !PUNCT.has(tok)) fail('stories', `${where}: punctuation glued to "${tok}"`);
        if (tok.startsWith('-') && (i === 0 || prev === '“' || prev === ',')) fail('particle', `${where}: ${tok} has no word to attach to`);
        checkToken(tok, where);
      });
      if (open !== 0) fail('stories', `${where}: quotes do not match`);
    });
  });
  for (const [k, n] of Object.entries(most)) if ((cat[k]?.length || 0) < n) fail('gap', `${at}: uses {${k}${n}} but ${k} has only ${cat[k]?.length || 0} words`);
});

// ---- the line that writes down new words
let learned = [];
try { learned = RL.learn(['山']); } catch (e) { fail('shape', 'RL.learn throws: ' + e.message); }
if (!Array.isArray(learned) || !learned.includes('山')) fail('shape', 'RL.learn(words) must return a list of tokens with the words in it');
else learned.forEach(tok => tok !== '山' && checkToken(tok, 'learn'));

// ---- fixed words
for (const tok of fixedTok) {
  if (PUNCT.has(tok)) { if (home[tok] !== '') fail('home', `punctuation ${tok} must map to ''`); continue; }
  if (tok === RL.name || tok.startsWith('-')) continue;
  if (home[tok] === '') fail('home', `"${tok}" has an empty meaning`);
  if (!(tok in base) && !ko.has(tok) && !gloss[tok]) warn('dict', `fixed word ${tok} is not in dict/ko-en.tsv (if it is an inflected verb or adjective, give it =its dictionary form)`);
  if (tok in base && ko.has(tok) && kinds(tok).every(k => k === 'n')) warn('dict', `fixed word ${tok} is a noun in the dictionary but has =${base[tok]}`);
}
for (const [w, b] of Object.entries(base)) if (!(w in home)) fail('base', `base has ${w} but home does not`);
for (const w of Object.keys(home)) if (!fixedTok.has(w)) fail('home', `"${w}" is in G but no frame uses it`);

// ---- how the app shows a line: particles take the right shape, spacing as in Korean
const lastSyl = s => { const cs = [...s].filter(isHangul); return cs.at(-1); };
const endsInConsonant = c => (c.charCodeAt(0) - 0xAC00) % 28 !== 0;
const endsInRieul = c => (c.charCodeAt(0) - 0xAC00) % 28 === 8;
const shape = (p, prev) => {
  if (!(p in TWO) || !prev) return p;
  if (p === '으로') return endsInConsonant(prev) && !endsInRieul(prev) ? '으로' : '로';
  return endsInConsonant(prev) ? p : TWO[p];
};
const render = toks => {
  const out = [];   // shown pieces, one per token
  let s = '';
  toks.forEach((tok, i) => {
    let piece;
    if (tok.startsWith('-')) {
      let prev;   // the last Hangul syllable shown before it, skipping quotes and punctuation
      for (let j = out.length - 1; j >= 0 && !prev; j--) prev = lastSyl(out[j]);
      piece = shape(tok.slice(1), prev); s += piece;
    } else if ([',', '.', '!', '?', '”'].includes(tok) || toks[i - 1] === '“') { piece = tok; s += piece; }
    else { piece = tok; s += (s ? ' ' : '') + piece; }
    out.push(piece);
  });
  return s;
};
// self-test of the shapes
const st = [[['시시', '-은'], '시시는'], [['책', '-이'], '책이'], [['서울', '-으로'], '서울로'], [['산', '-으로'], '산으로'], [['“', '학교', '”', '-이라는'], '“학교”라는'],
  [['“', '좋아요', '!', '”', '-이라고'], '“좋아요!”라고'], [['앞', '-으로', '-은'], '앞으로는'], [['그릇', '-이나'], '그릇이나'], [['친구', '-이었어요'], '친구였어요'], [['떡', '-이에요'], '떡이에요']];
for (const [toks, want] of st) { const got = render(toks); if (got !== want) fail('render', `${toks.join(' ')} shows as ${got}, expected ${want}`); }

// ---- report, then every story at its three lengths with its gaps filled
console.log('Categories: ' + CATS.map(k => `${k} ${cat[k]?.length ?? 0}`).join(', '));
console.log(`Stories: ${T.length}, fixed words: ${[...fixedTok].filter(t => !PUNCT.has(t)).length}`);
if (warns.length) { console.log(`\n${warns.length} warning${warns.length > 1 ? 's' : ''}:`); for (const w of warns) console.log('  ' + w); }
if (fails.length) { console.log(`\n${fails.length} FAILURE${fails.length > 1 ? 'S' : ''}:`); for (const f of fails) console.log('  ' + f); }
else console.log('\n0 failures');
let s = seed >>> 0;
const rnd = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const anyPool = [...new Set(['food', 'place', 'thing'].flatMap(k => cat[k] || []))];
const show = toks => render(toks);
if (showAll) for (const t of T) {
  const taken = new Set(), fill = {};
  console.log(`\n== ${t[0]} / ${t[1]} (level ${t[2]})`);
  for (const p of t[3]) console.log(`  [${p[0]}] ` + p.slice(1).map(l => show(l.split(' ').map(tok => {
    const m = /^\{(\w+)\}$/.exec(tok); if (!m) return tok;
    return fill[m[1]] ||= shuffle(m[1] === 'any' ? anyPool : cat[m[1].replace(/\d+$/, '')]).find(w => !taken.has(w) && taken.add(w));
  }))).join(' '));
}
process.exitCode = fails.length ? 1 : 0;
