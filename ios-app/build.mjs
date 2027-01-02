/* Builds www/, the copy of ShiHangul that goes inside the phone app: the website's own files, plus everything the
   website loads from elsewhere (libraries, fonts), so the app opens and works without internet. The stroke files for
   handwriting (hangul/, since 0.1.30) are the site's own and come along.
   Nothing here is committed: www/ is made again for every build. Run: npm run sync
   It stops with a message when index.html no longer has a line it has to change. */
import { build } from 'esbuild';
import { cp, mkdir, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Fonts } from '../tools/fonts.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), SITE = path.join(HERE, '..'), WWW = path.join(HERE, 'www');
const mod = (...p) => path.join(HERE, 'node_modules', ...p), out = (...p) => path.join(WWW, ...p);

await rm(WWW, { recursive: true, force: true });
await mkdir(out('vendor'), { recursive: true });
for (const f of ['dict', 'grammar', 'hangul', 'icons', 'mascots', 'version.json', 'lang', 'i18n.js']) await cp(path.join(SITE, f), out(f), { recursive: true });

// libraries
const bundle = { bundle: true, minify: true, target: 'safari16', logLevel: 'warning', absWorkingDir: HERE };
await build({ ...bundle, stdin: { contents: `export { createClient } from '@supabase/supabase-js'`, resolveDir: HERE }, format: 'esm', outfile: out('vendor/supabase.js') });
await build({ ...bundle, entryPoints: ['native.js'], format: 'iife', outfile: out('native.js') });
await cp(mod('hanzi-writer/dist/hanzi-writer.min.js'), out('vendor/hanzi-writer.js'));   // draws and checks the strokes (0.1.30)

// the licences that must travel with these copies (MIT)
await mkdir(out('licences'));
for (const p of ['hanzi-writer', ...(await readdir(mod('@supabase'))).map(d => '@supabase/' + d)])
  for (const f of ['LICENSE', 'LICENSE.md']) if (existsSync(mod(...p.split('/'), f))) { await cp(mod(...p.split('/'), f), out('licences', p.replace('/', '-').replace('@', '') + '-LICENSE.txt')); break; }
const chars = (await readdir(out('hangul'))).filter(f => f.endsWith('.json')).length;
if (chars < 2000) throw new Error(`only ${chars} Hangul blocks of stroke data`);

// the page itself
let html = await readFile(path.join(SITE, 'index.html'), 'utf8');
const swap = (from, to) => { const n = html.split(from).length - 1; if (n !== 1) throw new Error(`index.html has this ${n} times, not once: ${from}`); html = html.replace(from, () => to); };
// fonts and their licences, served from inside the app (tools/fonts.mjs: where each comes from and what its licence allows)
const fonts = new Fonts(out('fonts'));
html = await fonts.page(html);
if (fonts.css.size < 1 || !fonts.fontshare) throw new Error(`only ${fonts.css.size} Google font style sheets found${fonts.fontshare ? '' : ', and no Fontshare one'}`);
const fontNote = await fonts.readme();
html = html.replace(/<link rel="preconnect"[^>]*>\r?\n/g, '').replace(/<link rel="manifest"[^>]*>\r?\n/, '');
swap('<script src="https://cdn.jsdelivr.net/npm/hanzi-writer@3.7.2/dist/hanzi-writer.min.js"></script>', '<script src="vendor/hanzi-writer.js"></script>');
swap('<script>/* ShiHangul has one look', '<script src="native.js"></script>\n<script>/* ShiHangul has one look');
swap('https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.119.0/+esm', './vendor/supabase.js');
const left = html.match(/<(?:script|link)[^>]+(?:src|href)="https?:[^"]+"|fonts\.googleapis\.com|fontshare\.com/g);
if (left) throw new Error('still loaded from the internet: ' + left.join(' '));

// only for the automatic check in the emulator (.github/workflows/android.yml); never in a version people get
if (process.env.SHI_SELFTEST) { await cp(path.join(HERE, 'selftest.js'), out('selftest.js')); swap('</body>', '<script src="selftest.js"></script>\n</body>'); swap('<script src="native.js"></script>', '<script>window.SHI_SELFTEST = true</script>\n<script src="native.js"></script>'); }   // SHI_SELFTEST: its welcome pages aren't counted as a person (visitStart)
await writeFile(out('index.html'), html);
console.log(`www: version ${html.match(/APP_VERSION = '([^']+)'/)[1]}, ${chars} characters with strokes, ${fontNote}${process.env.SHI_SELFTEST ? ', WITH SELF-TEST' : ''}`);
