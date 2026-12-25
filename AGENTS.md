# ShiHangul: rules for agents

ShiHangul is ilkem's third app: ShiHanzi for Korean. It started on 2026-12-12 as a copy of ShiKanji 0.3.5
(`C:\Users\ilkem\shikanji`), which itself came from ShiHanzi (`C:\Users\ilkem\moka2`), and now lives on its own.

## Which app ilkem means

| App | Folder | Repo | Live at |
|---|---|---|---|
| ShiHanzi (Chinese) | `C:\Users\ilkem\moka2` | `ilkegits/moka2` | https://ilkegits.github.io/moka2/ |
| ShiKanji (Japanese) | `C:\Users\ilkem\shikanji` | `ilkegits/shikanji` | https://ilkegits.github.io/shikanji/ |
| **ShiHangul (Korean)** | `C:\Users\ilkem\shihangul` (this one) | `ilkegits/shihangul` | https://ilkegits.github.io/shihangul/ |

Change this folder only when ilkem says ShiHangul, Hangul or the Korean app. ilkem dictates, so "she hangul",
"shi hangeul" and "the Korean one" all mean this app.

## Keep the apps apart

- ShiHangul saves under its own names (`shihangul.v1`, `shihangul.log`, `shihangul.sync`, `shihangul.cloud`, cache
  `shihangul-vN`). Never read or write ShiHanzi's or ShiKanji's: all the apps can sit on the same website address, so
  they share the browser's storage.
- Accounts are on since 0.1.69 (`const ACCOUNTS = true`, ilkem 2026-12-20): the same logins as ShiHanzi and ShiKanji,
  saves in the table `saves_hangul` (`tools/cloud/schema-shihangul.sql`, run). Like the other apps, the sign-in page
  covers the app until you are signed in. Google comes back through shihanzi.app/auth/ (state `h-` web app, `g-` phone
  app); Apple sign-in on iPhone (`APPLE` in native.js). **Ask ilkem before any Supabase change.** Never test with
  ilkem's own Google login.

## Grammar notes

The Read tab has a Stories | Grammar switch (ShiHanzi 3.45.312-323 brought over in ShiHangul 0.1.9; the Review card
is gone from the daily deck, never bring it back). The notes are data: `grammar/topik1.json` and up, one file per TOPIK
level; `GR_LV` in index.html lists the levels that have a file. `tools/grammar/README.md` is the format (the "How it
changes" table, colours, Watch out; no romanization in the notes, the app writes it), `tools/grammar/syllabus.md` is
the researched plan for all six levels, and `node tools/grammar/check.mjs` must say `all good` before notes ship.
Levels sit on a quiet rail with no progress, no route and no "Your level" tag.

## How the code is laid out

One page: `index.html` (styles, then the app). Names from ShiHanzi are kept so the code stays comparable:

| In the code | In ShiHangul it holds |
|---|---|
| card `hanzi` | the Korean word (학교) |
| card `pinyin` | how it is said, in Hangul, only when that differs from the spelling ([학꾜]) |
| `HAN`, `hanChars` | Hangul syllable blocks |
| levels 1 to 6 (`HSK_NAME`) | TOPIK 1 to 6 |
| `S.H` | the TOPIK word lists (`dict/topik.tsv`) |
| `DCV.D` | the dictionary (`dict/ko-en.tsv`, senses in `dict/more/`) |
| `RL` | the Read tab's whole stories, paragraphs tagged 2/5/10 minutes (source: `tools/stories/rl_ko.js`, checked by `check_rl_ko.mjs`; change both copies together) |
| `TOPICS` | the topic decks (source: `tools/topics/topics_ko.py`) |
| `S.write`, route `#/deck/<id>/write`, free allowance `write` | the Type mode (see the English, type the Korean) |
| `HGC`, `#/hangul` | the Hangul course: 9 lessons and the chart |

Korean pieces: `romanize()` / `soundOf()` (Revised Romanization and sound changes), `hkbHtml()` / `hkbMount()` (the
on-screen 두벌식 keyboard), `conjBases()` / `conjTable()` (verb forms), `deinflect()` / `departicle()` (a typed form
back to its dictionary word), `koToks()` (story particles take their 은/는 shape from the word before).

The file still holds ShiHanzi code that ShiHangul never shows (lessons, map, comics, tones). Leave it unless asked;
see `FINDINGS.md`. Data is built by `tools/build_data.py` (see `tools/README-data.md`).

## Design

Purple to pink: `--seal` #7A3FE0, `--seal-pink` #E255A8, the big buttons in `--seal-grad`, on lilac-white paper
(#F8F5FC). The signature is the three letter colours of a Hangul block: first consonant `--hg-c` (purple), vowel
`--hg-v` (pink), bottom consonant `--hg-j` (deep purple). Shi Shi's mane is purple (#B592FF, line #5E35C2); the app
icon is Shi Shi peeking up on light pink (#FFDDEA), redrawn by `tools/icons/make_icons.py`. Korean in Noto Sans KR,
letters in Satoshi. Titles in English only. Calm and grown-up, XP only, no badges. ilkem's design rules from
ShiHanzi apply. Write mode is handwriting (since 0.1.30, checked by Google's handwriting reader); Test and the Dictionary are typed.

## Ship without asking

Published on 2026-12-12 with ilkem's yes: GitHub Pages from `main` (repo root). Since 0.1.84 (2026-12-25) the **Website** workflow (`.github/workflows/pages.yml`, `tools/build-site.mjs`) publishes each push and serves every font from the site itself; a new font must be added to `tools/fonts.mjs` or the build fails. ilkem's standing rule (said
2026-12-12, "Yes, ship freely"): when a change is finished and verified, commit it and push it live. Do not ask
first, and never offer "commit?" or "push?". Still ask before force-pushes, rewriting history, Supabase changes, or
publishing anywhere other than this repo. To release a change: bump
`APP_VERSION` in `index.html`, `version.json` and `CACHE` in `sw.js` together, commit with explicit paths
(`v0.N.N: what changed`), push through
`git -c credential.helper= -c credential.helper='!gh auth git-credential' push origin main`, wait until
`gh api repos/ilkegits/shihangul/pages/builds/latest` reports `built` for that commit, and confirm the live
`version.json`.

    ## Other languages (since 2026-12-25)

    Spanish, French, German, Brazilian Portuguese and Italian, picked from the phone's language or in Menu > Language (`i18n.js`, `lang/`).
    New or changed text on screen: `node tools/i18n/translate.mjs` (needs `acorn`; moka2's copy works:
    `ACORN_DIR=C:/Users/ilkem/moka2/node_modules`), then commit `lang/`. Hand corrections: `tools/i18n/fix.json`.
    Romanised readings that must stay as they are: `tools/i18n/keep.json`. Longer words must still fit: check the
    screens in German and French at 320 and 390 wide before shipping.

- **Word meanings and example sentences** are translated too: after a change to `dict/`, run `node tools/i18n/words.mjs` and commit `lang/*/words.json` and `sentences.json`. Hand fixes go in `tools/i18n/words-fix.json`. Widget words live in `ios-app/widget-art.js`, `ShiWidgetViews.swift` and `res/values-*`; redraw with `node widget-before.mjs` and `node widget-streak.mjs`.
- **The Dictionary in the app's language**: `dict/<lang>/` holds the meanings of the common words, one line per row of `dict/ko-en.tsv`, found by row number. After any change to `dict/ko-en.tsv` run `python -X utf8 tools/build_dict_langs.py C:/Users/ilkem/.shicards/dict-src` (add `--todo` first to list new lines, translate them there with `node <app>/tools/dict_mt.mjs <lang> todo-*.json`). Hand fixes go in the tables at the top of that script. Rare words stay English.
