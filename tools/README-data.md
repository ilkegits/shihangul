# ShiHangul's data

The files in `dict/` are built from open sources that are not kept in this repo. On ilkem's computer they are in
`C:\Users\ilkem\.shicards\korean-src`.

```
python -X utf8 tools/krdict_parse.py C:/Users/ilkem/.shicards/korean-src   # once: the XML dump to krdict.json
python -X utf8 tools/build_data.py  C:/Users/ilkem/.shicards/korean-src
```

| Source | What it gives | Licence |
|---|---|---|
| 한국어기초사전 (Korean Learners' Dictionary, National Institute of Korean Language), XML dump in `krdict/` | words, pronunciations, English meanings and explanations, example phrases, the beginner / intermediate / advanced grade | CC BY-SA 2.0 KR |
| `ko-langs.json` (`tools/krdict_langs.py`) | the dictionary's own Spanish and French; German, Italian and Portuguese by Google Translate (`tools/build_dict_langs.py`) | CC BY-SA 2.0 KR |
| `wikt5800.txt` (NIKL's 2003 learner word list by frequency, Wiktionary copy) | how common a word is, to order words inside a grade | CC BY-SA |
| `ko_full.txt` (hermitdave/FrequencyWords, OpenSubtitles 2018) | word counts for words not on the NIKL list | CC BY-SA 4.0 |
| `tatoeba/` | Korean sentences with English | CC BY 2.0 FR |

There are no official TOPIK word lists. TOPIK 1-2 are the dictionary's beginner words, 3-4 intermediate, 5-6
advanced, each grade split in two by how common the word is.

## Topic decks and stories

- `tools/topics/topics_ko.py` checks every topic word against the dictionary and writes `topics.json`; paste that
  into `index.html` between `/*TOPICS*/` and `/*/TOPICS*/`.
- `tools/stories/rl_ko.js` holds the Read tab's story frames (`const RL = ...`); `node tools/stories/check_rl_ko.mjs`
  checks them. Paste the file over the `const RL = (() => { ... })();` block in `index.html`.
- `tools/icons/make_icons.py <out dir>` redraws the app icons.
