# Hangul stroke files

One file per syllable (`<code point in hex>.json`), in HanziWriter's format: `strokes` are the outlines of each stroke and `medians` the line through it, on a 1024 grid with y up and 900 at the top.

The outlines are cut from **Noto Sans KR** (weight 500), licensed under the SIL Open Font License 1.1 (see `OFL.txt`, Copyright 2014-2021 Adobe). Stroke order and direction come from the app's own Hangul strokes (`HG` in index.html). Made by `tools/hangul-strokes/split.py`.
