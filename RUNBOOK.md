# kook_kook.zip runbook (제작·게시·주간·마감 절차)

Account: Instagram @kook_kook.zip, Korean slang explained in English. Company rules: `CLAUDE.md` and
`docs/COMPANY.md` on branch `main`. State: `ops/STATE.md` (read first, update last). If a rule here clashes with
`docs/COMPANY.md`, that document wins.

- **Who runs what.** Entries dated 2026-12-30/31 (006) belong to the OLD scheduled runs (build 17:41, publish 20:58).
  Everything from 2027-01-01 (topic numbers 101+) belongs to the kook-company runs.
  **OLD runs: if today's entry is dated 2027-01-01 or later, do not build anything. Report one line and stop.**
- Topics 064-080 are `hold`: usable if data supports it, never the ones with risk "높음".
- NUMBERING: the number on screen is `post_no` in schedule.json (order of publication), one per topic; a carousel and
  a reel of the same topic share it. Files use the topic number `no`. New topics: `no` from 101.
- One post a day at ~21:00 KST. From 1/1: 5 reels + 2 carousels a week (see `ops/STRATEGY.md`). Not every topic has both.

## 0. Setup (every fresh session)
```
git clone --depth 1 -b media https://github.com/pilmoon903/kook-media /home/user/kook-media   # old runs; company runs use the worktree in CLAUDE.md
cd <media checkout> && bash pipeline/setup.sh        # must print SETUP_OK (needed only for building)
```

## A. BUILD run (daily 10:07 KST; the goal is that the next 3 days are READY)
0. `python3 tools/sched.py status` shows holes, unfinished days and overdue entries.
   - Change the calendar only with `python3 tools/sched.py add | move | drop` (it hands out `post_no`). Never edit the JSON by hand.
   - OVERDUE entries that never went out: `move` them to the day after the last scheduled date.
   - "Next 3 days" leaves out 006 on 12/30 and 12/31 (old runs), except as written in STATE.
   - Next 3 days all READY and no comments waiting: update STATE in one line and stop. Never rebuild READY entries.
   - Fewer than 5 days scheduled ahead: call `strategist` for topics.
1. Comments: section D, step 3.
2. For each unfinished entry in the next 3 days (independent topics in parallel):
   a. `researcher` → save the note as `ops/facts/NNN.md` (sources, no personal data).
   b. `writer` → `content/NNN.py` following the content rules below.
   c. `producer` → builds only what the schedule needs (`build_card.py` for carousels, `build_reel.py` for reels).
   d. `python3 tools/sched.py built NNN reel|carousel`
   e. `reviewer` gets only: number, type, fact note path. First line PASS → `python3 tools/sched.py approve NNN type`.
      Save the answer as `ops/reviews/NNN-type.md`: line 1 exactly as the reviewer wrote it, then date and points.
      `approve` refuses without that PASS line. Never write a PASS the reviewer did not give.
      FAIL → send it back to `writer` or `producer` (do not fix it yourself; if you had to, say so in `ops/DECISIONS.md`),
      rebuild, `built` again, review again. Second FAIL → `sched.py drop`, log it in `ops/DECISIONS.md`, `add` a spare
      topic of the same `arm` on that date (spares are marked in `ops/backlog.json`).
      A reel outside 30-36 s is refused by `built`: back to the writer. This is not a review FAIL.
   Any file change after approval voids it: `publish.py` compares a hash.
3. Commit + push to `media`. Then `python3 tools/publish.py today --dry --date <next date>` must print WOULD_PUBLISH
   (it checks that the public URLs serve exactly the approved files; raw URLs may lag 5 minutes after a rebuild).

4. If a Google Drive connector is available: in folder 'kook_kook 발행관리' (id 1po-0msmdMWS9aRzkTQPhXJibBemGnBfv)
   create subfolder NNN (if missing) and upload finished slides + caption.txt (disableConversionToGoogleType=true; the
   mp4 is too large, skip it). Optional: a Drive failure never blocks publishing.

**OLD build run, 2026-12-30 only (topic 006):** skip steps 0-3 above. Research, write `content/006.py` with the
structure of `content/005.py`, `python3 pipeline/build_card.py 006`, `python3 pipeline/build_reel.py 006 --preview`
then without `--preview`, look at the results, `python3 tools/sched.py built 006 carousel` and `... 006 reel`,
commit + push to `media`. The CC BY photo needs its credit line in the caption. On 12/31 there is nothing to build.

### Content rules
- TONE COMES FIRST (owner, 2026-12-31): fresh and cute, never negative or sensational. The gate is the "톤" section of
  `ops/STRATEGY.md`; a topic or joke that fails it is not used, whatever its score.
- Research the expression first (WebSearch): real meaning, usage, and the ORIGIN. If the origin is
  uncertain, say so in `origin.note` ("* Origin unclear. Folk explanation."). Never invent dates or sources.
- Rules: every Korean sentence gets [romanization]; English is short and witty; tone is playful but never
  explicit (no sexual detail, no slurs); the DON'T slide explains *why not*; `safe` uses ok/mid/no honestly;
  risk "높음" topics are not used.
- `caption` = 5 parts: search line "What does X mean in Korean? <emoji> Korean slang explained" → literal hook
  → example (Korean / [romanization] / = English) → question 👇 + "📩 Send this to the friend who…" →
  at most 5 hashtags: #learnkorean #koreanslang #koreanphrases + 2 fitting ones.
- `reel`: 8 scenes (cover, literal, meaning, use, don't, cheat sheet, origin, CTA), each a list of
  (spoken, bubble) lines, 2–4 lines per scene, `spoken` spells Korean phonetically for the
  English TTS (e.g. "Rah-myun mok-go gal-leh?"), `bubble` shows the real romanization.
  HOOK (strategy 12/20): scene 1's FIRST line = the funny English literal as a short question, at most 6 words
  (e.g. "Your hand is spicy?"), so it is on screen in the first 3 s; the Korean comes second.
  Last scene always ends with TWO lines: "Send this to the friend who …" (topic-specific, drives sends per
  reach) then "Follow for more Korean. Netflix won't teach you."
  Length: the target in `ops/STRATEGY.md`.
- `reel_caption`: same 5-part template, different example/question from the carousel caption.
- `hero`: 8 strings of 1–3 space-separated emoji that illustrate each scene (big animated visual in the
  empty middle of the reel). `char`: recolour the mascot to match the topic, e.g.
  `dict(body=[r,g,b], stem=[r,g,b], speckle=bool, flesh=[r,g,b] or omit, seeds=bool)` (0–1 floats).
  Photo: if content/photos/NNN.jpg exists it is used automatically (credit from content/photos/credits.json).
  If it does not exist, build without photo.
- LOOK at the finished files, not the plan: `python3 tools/sheet.py card NNN` / `reel NNN`, then open the images.

## B. PUBLISH run (daily 21:07 KST; old run 20:58)
```
python3 tools/publish.py today
```
Run it ONCE, then commit + push `content/schedule.json` and `ops/runlog.jsonl`, whatever was printed.

| Output | Meaning / next step |
|---|---|
| PUBLISHED | posted, state saved. Push. |
| ALREADY | today's post is out (another run did it). Push if the file changed. |
| TOO_SOON | something was posted within 12 h or earlier today. Nothing to do. |
| PULLED_FORWARD | today's entry was not ready, the next approved one went out and dates were swapped. Push. |
| NOTHING_READY / NOT_BUILT | nothing approved. Do not build in a hurry; note it in STATE for the build run. |
| PAUSED / PAUSE_WRITTEN | see `ops/PAUSE` (first word = kind, last line = when it may be deleted). Push the file. Owner-only fixes go to `ops/HUMAN_TODO.md` once. |
| ERROR | do not run again now. The code already checked Instagram; the 22:37 run tries once more. |

The code enforces: one post per KST day, 12 h gap, duplicate check against Instagram (format + first caption line)
before and after containers are built, approval hash, public URL = local file, AI label on reels.

## C. WEEKLY run (Sunday 18:37 KST; old run 18:13 does only steps 1 and 2)
1. `python3 tools/insights.py 14` (old run: `7`) → appends `reports/insights.md`, refreshes `reports/metrics.json`. NO_INSIGHTS = that post keeps its old numbers.
2. Commit + push.
3. `analyst` reads the numbers → facts, guesses, experiment verdict.
4. Decide. One change at a time. Two weeks worse in a row → undo the latest decision first. Update `ops/STRATEGY.md`,
   one line per decision in `ops/DECISIONS.md` (date | decision | why | undo when), `ops/LESSONS.md` if something was learned.
5. `strategist` → next 14 days. Put them in `schedule.json` (`arm` = experiment condition) and refresh `ops/backlog.json`.
   Entries that are already READY keep their number and date.
   New reels of an experiment: `arm` as named in STRATEGY.md (`A`, `B`, later `E2-N`, `E2-O`).
6. Owner report in Korean, at most 5 lines: followers, best post, decision, next week, what the owner must do ("없음" if nothing).
   Append the same lines with the date to `reports/weekly.md` (no personal data), push, then send it.

## D. CLOSING run (daily 22:37 KST)
1. `python3 tools/publish.py today` once. ALREADY is the normal answer; otherwise it posts, with the same guards.
2. `python3 tools/publish.py verify` → VERIFIED. GONE = Instagram removed a post or limited the account: the tool writes
   `ops/PAUSE` (ACCOUNT). Put it in `ops/HUMAN_TODO.md` and tell the owner once. (REPEAT_FAIL pauses are written by `today`.)
   If the content itself turns out to be seriously wrong or harmful, write `ops/PAUSE` yourself with first word CONTENT.
3. Comments: `python3 tools/reply.py list` → WAITING 0: done. Otherwise `community` reads /tmp/kook_comments.json and
   returns JSON → check every line yourself → save as /tmp/kook_drafts.json →
   `python3 tools/reply.py post /tmp/kook_drafts.json --dry`, then without `--dry`.
   `FACT_CHECK` notes → `researcher`; if we were wrong, reply admitting it and add a line to `ops/LESSONS.md`.
   Commit `ops/replied.json` (ids only). Never commit comment text or names.
4. `python3 tools/insights.py --json` (keeps the 72 h reading close to 72 h).
5. Update STATE, commit, push.

## Card design (12/24: owner reverted to the ORIGINAL v3 design)
- build_card.py uses pipeline/tpl_v3.py, ONE version, photo (if any) on slide 2. Do not switch back to v4 (pipeline/tpl.py) unless the owner asks.
- CC BY / CC BY-SA photos need credit: add a last caption line 'Photo: <author> / Wikimedia Commons (<license>)' from content/photos/credits.json (CC0/public domain: optional).

- Photos: real photos only, never AI-generated. Public domain or CC, saved as content/photos/NNN.jpg with the credit in
  content/photos/credits.json. Wikimedia refuses this server (429): then build without a photo, the card works without it.

## Tests
`python3 tests/test_tools.py` (fake API). Run after any change in `tools/`.
