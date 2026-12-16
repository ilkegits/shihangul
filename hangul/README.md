# Hangul stroke files

One file per syllable (`<code point in hex>.json`), in HanziWriter's format: `strokes` are the outlines of each stroke and `medians` the line through it, on a 1024 grid with y up and 900 at the top.

Since ShiHangul 0.1.48 the outlines are cut from **NanumSquare Round Bold** by NAVER Corporation, licensed under the SIL Open Font License 1.1 (see `OFL.txt`, Copyright (c) 2010 NAVER Corporation, with Reserved Font Name NanumSquareRound). These files are stroke data drawn from the font, not a font, and do not use its name as a font name. Before 0.1.48 they came from Noto Sans KR (weight 500, Adobe, also OFL 1.1).

Stroke order and direction come from the app's own Hangul strokes (`HG` in index.html). Made by `tools/hangul-strokes/split.py` (font, scale and centre at its top), with `ensemble.py` and `nudge.py` for misses, `hand_ye.py` and `hand_hok.py` for 예 and 혹, and `check.py` to confirm every stroke line runs on the ink.
