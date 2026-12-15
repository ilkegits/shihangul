import fs from 'fs';
const t = fs.readFileSync('live.html', 'utf8'), a = t.indexOf('const HG = (() => {'), b = t.indexOf('})();', a) + 5;
const HG = new Function(t.slice(a, b).replace('return { ref, compose,', 'return { HJ, PAIR, ref, compose,') + '; return HG;')();
const chars = JSON.parse(fs.readFileSync('chars.json', 'utf8')), out = {};
const L = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', T = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ', grp = {};
for (const ch of chars) { const S = HG.compose(ch); if (!S) continue; out[ch] = S.map(P => P.map(([x, y]) => [+x.toFixed(2), +y.toFixed(2)]));
  const n = ch.codePointAt(0) - 0xAC00; if (n < 0 || n > 11171) { grp[ch] = S.map(() => 0); continue; }
  const l = L[Math.floor(n / 588)], t = T[n % 28].trim(), nl = HG.HJ[l].length, nt = !t ? 0 : HG.PAIR[t] ? [...HG.PAIR[t]].reduce((a, j) => a + HG.HJ[j].length, 0) : HG.HJ[t].length;
  grp[ch] = S.map((_, i) => i < nl ? 0 : i >= S.length - nt ? 2 : 1); }
fs.writeFileSync('groups.json', JSON.stringify(grp));
fs.writeFileSync('gen.json', JSON.stringify(out)); console.log(Object.keys(out).length);
