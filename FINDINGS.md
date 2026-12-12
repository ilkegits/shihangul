# Findings

Things seen while working that were out of scope, or left for later. Newest first.

| Date | Where | Severity | What | Suggested fix | Status |
|---|---|---|---|---|---|
| 2026-12-12 | index.html (asks for `dict/audio-words.txt`) | low | The app asks for `dict/audio-words.txt` on start and gets a 404 (also on the live site): the file is not in the repo, so the console shows an error and whatever list it holds is empty. | Add the file (ShiHanzi/ShiKanji have one for their words) or stop asking for it. | open |
| 2026-12-12 | Listen, word sounds | medium | Every sound in the app (Hangul course, Word of the day, stories, cards) uses the phone's Korean voice, else Google's. The test browser has neither, so no sound was heard in testing. | Try the Hangul course and one story on a real phone. | open |
| 2026-12-12 | `index.html` sign-in pages (`OB_STORY`, `obStory`) | low | The animated story on the sign-in page is still ShiKanji's Japanese. It never shows while `ACCOUNTS = false`. | Rewrite it in Korean before accounts are turned on. | open |
| 2026-12-12 | `privacy.html`, `support.html` | low | They forward to the shared pages (shihanzi.vercel.app, `?app=hangul`), which talk about accounts; ShiHangul has none yet. | Fine once accounts are on; otherwise add a line for apps without accounts. | open |
| 2026-12-12 | `tools/stories/rl_ko.js` | low | 21 story words (Korean dishes and places: 김밥, 비빔밥, 한강, 제주도…) have no TOPIK level, so they never count toward a level. Shi Shi has no fixed gender, so 언니, 오빠, 누나 and 형 are left out of the stories. | Give the dishes a level by hand in `tools/build_data.py`; decide Shi Shi's gender if those words are wanted. | open |
| 2026-12-12 | `dict/topik.tsv` | low | TOPIK levels are a best guess: the dictionary's three grades, each split by frequency. Some words land a level off (a few grammar words high in TOPIK 3 and 5). | Check against a published TOPIK vocabulary book if ilkem wants exact levels. | open |
| 2026-12-12 | `index.html` (lessons, map, comics, tones, coins) | low | ShiHanzi code that ShiHangul never shows is still in the file, with Chinese text inside. It makes the page heavier. | Cut it out feature by feature, testing after each. | open |
| 2026-12-12 | `index.html` font links | low | Fonts load from Google Fonts and Fontshare. ShiHanzi and ShiKanji serve them from their own site at publish time. | Port `tools/build-site.mjs`, `tools/fonts.mjs` (add Noto Sans KR and Gowun Batang) and the Pages workflow when publishing. | open |
| 2026-12-12 | `index.html` Plus pages, notifications, widgets | low | ShiHanzi's Plus pages, phone notifications and widget code are asleep on the web and were not checked for Korean. | Check them when ShiHangul gets a phone app. | open |
