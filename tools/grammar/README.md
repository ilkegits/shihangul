# Grammar notes (Read tab, Grammar half)

One file per TOPIK level in `grammar/`: `topik1.json` … `topik6.json`.
Check them with `node tools/grammar/check.mjs` (all levels) or `node tools/grammar/check.mjs some-file.json`
(a level file, or a bare array of notes while a part is being written). The page that draws them is `GramView()` in
`index.html`. The plan of which note sits at which level is `tools/grammar/syllabus.md`.

A level file is `{ "level": 1, "name": "First sentences", "sample": "저는 학생이에요", "notes": [ ... ] }`.

## What a note is for

A learner reads it once, calmly, and understands one thing. It is a note to read, not an exercise. Plain English, short
sentences, no linguistics jargon where an everyday word works ("describing word" next to "adjective" the first time,
"the thing the action is done to" for object). The names learners meet everywhere stay: particle, stem, ending.

## A note

```json
{
  "id": "t1-ieyo-yeyo",
  "title": "이에요 / 예요: A is B",
  "tag": "First sentences",
  "rule": "To say one thing is another, put <b>이에요</b> or <b>예요</b> right after the noun: 이에요 after a bottom consonant, 예요 after a vowel.",
  "pattern": [["w", "Topic", "who or what"], ["o", "Noun", "what it is"], ["x", "Is", "", "이에요 / 예요"]],
  "table": { "title": "Which one", "cols": ["The noun ends in", "Add", "Example"],
             "rows": [["a consonant", "이에요", "학생<b>이에요</b>"], ["a vowel", "예요", "의사<b>예요</b>"]] },
  "examples": [
    { "p": [["저는", "w"], [" ", ""], ["학생", "o"], ["이에요", "x"], [".", ""]], "en": "{w:I} {x:am} {o:a student}." }
  ],
  "extra": { "title": "No a, no the", "text": "Korean has no 'a' or 'the'. 학생이에요 can be 'I am a student' or 'they are students'." },
  "watch": { "no": ["저는 의사이에요."], "yes": ["저는 의사예요."], "why": "의사 ends in a vowel, so it takes 예요." },
  "find": "(이에요|예요)[.?!]"
}
```

- **id**: the syllabus id, `t1-…` to `t6-…`, lowercase with dashes.
- **title**: short, usually the Korean form, a colon, a plain meaning (`(으)니까: because, so`, `안 and 못`).
  46 characters at most.
- **tag**: the section the note sits in on the level's list (`Particles`, `Verb endings`, `Politeness`). The notes of
  one section follow each other.
- **rule**: 1 to 3 plain sentences, 340 letters at most. The first sentence is also the grey line under the title on the
  level's list, so it must make sense alone. `<b>` marks the grammar word.
- **pattern**: 2 to 5 coloured tiles, in the order the sentence is built.
  - A slot to fill in: `[kind, label, hint]`, like `["w", "Topic", "who"]`. Label 16 letters at most, hint 22.
  - A fixed grammar word: `[kind, label, "", word]`, like `["x", "Topic marker", "", "은 / 는"]`. The app writes the
    romanization under it itself. Only when the word starts with a bare letter (ㅂ니다, ㄴ데) add the romanization as a
    fifth item: `["x", "Formal ending", "", "ㅂ니다 / 습니다", "mnida / seumnida"]`.
  - Kinds are only colours. Use them the same way in every note: `w` who or what the sentence is about (topic, subject,
    a person, the first noun); `v` the verb, action or describing word (its stem, when the ending is the point); `o` the
    object, the second noun, the result or the second half; `t` time, place, a condition or the first clause; `x` the
    grammar word itself (particle, ending, connector).
- **table** (only where a word changes its ending, or the form depends on the last letter): a title (`How it changes`,
  `Which one`), 2 to 4 short headings (the first may be `""`), 2 to 10 rows. `<b>` marks the part that changes. Keep
  cells short: with 3 columns about 6 Korean letters a cell, with 4 about 4. An optional one-line `note`.
- **examples**: 3 to 5, usually 4. Each is `p` (the sentence cut into pieces, `[text, kind]`, kind `""` for plain
  pieces, spaces and punctuation) and `en` (natural English, written in full: "do not", "it is"; `{v:eat}` marks the
  English words that stand for a coloured piece). Korean spacing is real: put each space in a plain piece (`[" ", ""]`
  or at the edge of a plain piece like `[" 빵을 ", ""]`), never at the edge of a coloured one. A particle or an ending
  can be its own coloured piece right after its word, with no space between (`["학생", "o"], ["이에요", "x"]`). At
  least two coloured pieces a sentence, only kinds that are in the pattern. Start easy and vary the sentences:
  statement, negative, question, another person. Words of the note's own level or below.
- **extra** (optional): one more thing worth knowing, `{ title, text, ladder? }`. `ladder` is 2 to 6 short Korean items
  shown in a row with arrows (a scale such as 항상 › 자주 › 가끔).
- **watch**: the mistake English speakers really make. `no` 1 or 2 wrong lines, `yes` the right ones (22 characters at
  most each), `why` in one or two sentences.
- **find**: a regular expression that spots the pattern in a story's sentence (the sentence as written, words apart by
  single spaces), so the story can link to the note; or `null` when the pattern has no telltale string (은/는 alone
  would match everything). It must match at least one of the note's own examples.

## Korean rules

- Standard Seoul Korean with correct spacing (띄어쓰기). Polite 해요체 sentences by default; 합니다체, 반말 or the plain
  written style only where the note is about them or the pattern needs them.
- Hangul only: no Hanja. No romanization in the notes (the app adds it while the Romanization switch is on), except the
  fifth item of a fixed word that starts with a bare letter.
- Pronunciation notes, where they matter, in square brackets in Hangul: `[감니다]`.
- End sentences with . ? or !
- No long dashes anywhere.
