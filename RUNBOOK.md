# kook_kook.zip daily runbook (for the scheduled Claude runs)

Account: Instagram @kook_kook.zip — Korean slang explained in English. Owner approved fully automatic
creation + posting for the topics in `content/schedule.json`. 12/23 user: after 063, go back to the ORIGINAL order (003 배가 아프다, 004 입이 싸다, 005 간이 배 밖으로 나왔다, 006 손이 참 크다), not the 연애 series; remaining D topics 064–080 are status "hold" with no date (do not build them). Old images in posts/003 are from the old pipeline: rebuild with the current pipeline. If today has no entry, report and stop.
NUMBERING (user 12/20): the number shown on cards/reels ('SLANG.ZIP / NNN', 'next file → NNN.zip') is the
publication order `post_no` in schedule.json (061→003, 062→004 …), not the topic number. Files/folders keep the topic
number. The pipeline does this automatically via pipeline/numbering.py.

One topic = carousel on day 1, reel of the same topic on day 2, posted daily at 21:00 KST.

## 0. Setup (every fresh session)
```
git clone --depth 1 -b media https://github.com/pilmoon903/kook-media /home/user/kook-media   # attach repo first if needed
cd /home/user/kook-media && bash pipeline/setup.sh        # must print SETUP_OK
```

## A. BUILD run (daily ~17:40 KST)
1. Open `content/schedule.json`, find today's entry (KST date). If none or status != "todo": report and stop.
2. **Carousel day** (`type: carousel`): write `content/NNN.py` (copy the structure of `content/061.py` exactly).
   - Research the expression first (WebSearch): real meaning, usage, and the ORIGIN. If the origin is
     uncertain, say so in `origin.note` ("* Origin unclear. Folk explanation."). Never invent dates or sources.
   - Rules: every Korean sentence gets [romanization]; English is short and witty; tone is playful but never
     explicit (no sexual detail, no slurs); the DON'T slide explains *why not*; `safe` uses ok/mid/no honestly;
     risk "높음" topics stay innuendo-only.
   - `caption` = 5 parts: search line "What does X mean in Korean? <emoji> Korean slang explained" → literal hook
     → example (Korean / [romanization] / = English) → question 👇 + "📩 Send this to the friend who…" →
     exactly 5 hashtags: #learnkorean #koreanslang #koreanphrases + 2 fitting ones.
   - `reel`: 8 scenes (cover, literal, meaning, use, don't, cheat sheet, origin, CTA), each a list of
     (spoken, bubble) lines, 2–4 lines per scene, total ~50–60 s. `spoken` spells Korean phonetically for the
     English TTS (e.g. "Rah-myun mok-go gal-leh?"), `bubble` shows the real romanization.
     HOOK (strategy 12/20): scene 1's FIRST line = the funny English literal as a short question, under 6 words
     (e.g. "Your hand is spicy?"), so it is on screen in the first 3 s; the Korean comes second.
     Last scene always ends with TWO lines: "Send this to the friend who …" (topic-specific, drives sends per
     reach) then "Follow for more Korean. Netflix won't teach you."
     Length: ~50–60 s until 12/27; from 12/28 (week 2) alternate 30–40 s and 60 s versions to compare watch time
     (strategy doc https://claude.ai/artifact/UKtsKrHZS24e3nUBGszKZv).
   - `reel_caption`: same 5-part template, different example/question from the carousel caption.
   - `hero`: 8 strings of 1–3 space-separated emoji that illustrate each scene (big animated visual in the
     empty middle of the reel). `char`: recolour the mascot to match the topic, e.g.
     `dict(body=[r,g,b], stem=[r,g,b], speckle=bool, flesh=[r,g,b] or omit, seeds=bool)` (0–1 floats).
     Photo: if content/photos/NNN.jpg exists it is used automatically (credit from content/photos/credits.json).
     If it does not exist, try to add one (real photo, see 'Card design v4'); otherwise build without photo.
   - Build: `python3 pipeline/build_card.py NNN` then LOOK at `/tmp/kook_card/NNN_overview_post.jpg` and, when a photo
     exists, `/tmp/kook_card/NNN_overview_alt.jpg` (Read tool). With a photo, TWO versions are built (owner request
     12/23): posts/NNN/ = posted version, posts/NNN/alt/ = other photo position. Posted alternates by post number
     (even = photo on slide 1, odd = photo on slide 2) so the weekly report can compare reach.
     Fix overflow/overlap (reduce *_px sizes) and rebuild until clean.
   - Also build the reel now so tomorrow only publishes: `python3 pipeline/build_reel.py NNN --preview`,
     look at `/tmp/kook_reel/NNN_preview.jpg`, fix, then `python3 pipeline/build_reel.py NNN`.
   - Mark BOTH schedule entries of NNN (carousel + reel) status "built".
3. **Reel day** (`type: reel`): it is normally already "built" by the carousel day. If not, build it as above.
4. Commit + push to `media` (`git -c push.negotiate=true push origin HEAD:media`; on rejection fetch
   `media` with --depth=20 and rebase). Verify `https://raw.githubusercontent.com/pilmoon903/kook-media/media/posts/NNN/slide-01.jpg` (or reels/NNN/reel.mp4) returns 200.
5. If a Google Drive connector is available: in folder 'kook_kook 발행관리' (id 1po-0msmdMWS9aRzkTQPhXJibBemGnBfv)
   create subfolder NNN (if missing) and upload the 8 slides + caption.txt, plus the alt/ slides named
   alt-slide-0N.jpg when they exist (copy files under /home/user first; disableConversionToGoogleType=true;
   reel mp4 is too large for the connector — skip it).
6. Report: topic, what was built, link to the files, anything uncertain.

## B. PUBLISH run (daily 20:58 KST)
```
cd /home/user/kook-media && python3 tools/publish.py today
```
Run once. On success it prints PUBLISHED + permalink and sets status "published" → commit + push schedule.json.
If it prints NOT_BUILT, do not build in a hurry; report it. If the API says "API access blocked", the Meta
developer account needs identity re-verification by the owner — report that, do not retry in a loop.

## C. WEEKLY INSIGHTS run (Sundays)
1. `bash pipeline/setup.sh` is NOT needed. Run `python3 tools/insights.py 7`.
2. Commit + push `reports/insights.md` to `media` (fetch/rebase if rejected).
3. Reply in Korean, short: the table's key numbers (best post by sends-per-reach, reel avg watch time vs
   length, follower change) and ONE concrete adjustment for next week, following the 4-week plan in
   https://claude.ai/artifact/UKtsKrHZS24e3nUBGszKZv. Do not change the schedule or content rules yourself.

## Card design (12/24: owner reverted to the ORIGINAL v3 design)
- build_card.py uses pipeline/tpl_v3.py, ONE version, photo (if any) on slide 2. Do not switch back to v4 (pipeline/tpl.py) unless the owner asks.
- CC BY / CC BY-SA photos need credit: add a last caption line 'Photo: <author> / Wikimedia Commons (<license>)' from content/photos/credits.json (CC0/public domain: optional).

- TODO 12/25 build run: Drive folder for 003 (post 006) may hold v4 slides; re-upload posts/003 slides (v3) there and trash files named alt-*.

## (old) Card design v4 (12/23)
- pipeline/tpl.py = v4 (no cream, no STEP/mono labels, no boxes/shadows, no single-word highlight, no emoji bullets). Old template kept as pipeline/tpl_v3.py.
- Photos: REAL photos only, never AI-generated. Use public-domain or CC images (Wikimedia Commons, NASA, gov sites) or the owner's own photos. Do not use YouTube frames or Google/Naver map captures (copyright/terms). Save as content/photos/NNN.jpg and set in content/NNN.py: or just put the file at content/photos/NNN.jpg and its credit in content/photos/credits.json (both versions are built automatically).
- Photos are fetched from a browser (Wikimedia blocks this server with 429): Claude in Chrome tab on commons, show the image full-viewport, screenshot with save_to_disk. Photos for 003-006 are already in content/photos/. If no suitable free photo is found, leave photo out; the card works without it.
