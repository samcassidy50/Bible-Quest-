---
name: retell
description: Retells Bible passages into Bible Quest's kid-friendly verse text (content/source/retelling/) from the World English Bible, planning the passage splits and verse cuts first. Use when the user asks to retell, simplify or add verses, start a new book, or apply review-page edits.
---

# Retell

Turns World English Bible (WEB) verses into the game's kid-friendly retelling, one line per verse,
for ages 6–9. The user's stops: they approve the **plan** (splits, and every cut one at a time),
and they review the finished **draft** in the review page afterwards. Encounters (foes, orbs,
questions) are not this skill's job; it ends at retold, narrated, committed text.

Input: a range (`/retell EXO 1-4`, chapters or `EXO 3:1-15`) or `next` (the next planned passages
of the book in progress that have no retelling yet; about five passages). Genesis is finished
planning: retell Genesis only as `docs/genesis-encounters.md` splits it, with no gaps.

Ask every question with AskUserQuestion, one per call, recommended option first.

## 1. Clear review feedback

1. `npx vite-node scripts/content/apply_review_edits.ts`. It applies edits whose `original` still
   matches and prints what is stale, missing, and every note.
2. Act on each note: change the verse or question it is about where the request is clear, then
   delete that entry from `content/review/edits.json`. Collect the unclear ones for the report.
3. When an applied verse edit shows a better word swap, add it to the tables in
   `content/source/retelling/STYLE.md`.

Done when edits.json holds only stale edits, missing keys and unclear notes, each listed for the
final report.

## 2. Get the source

`python scripts/content/fetch_web.py <BOOK>` saves `content/source/web/<BOOK>.txt` (skips a book
already saved). Every retold line is written from its line in this file, never from memory.

## 3. Plan

Skip for verses already in `content/plans/<BOOK>.json`.

1. Read every WEB verse of the range.
2. Split it into passages: one chapter each (a passage can't cross chapters), about 6–12 verses
   (a minute of narration), breaking where the story breaks. Ids count on from the plan's last:
   `exo-001`, `exo-002`…
3. Flag each passage that needs it: `list` (mostly names, ages, family lines), `grown-up` (tell
   gently), `hard` (hard for children even told gently).
4. Propose cuts, each with its reason: a gap inside a passage (`EXO 6:1-13,26-30`, with `cut`) for
   a few listed verses inside a story, or a `skipped` entry for a whole stretch. Cut only `list`
   and `hard` material; a dull verse that carries the story stays.
5. Show the split as a short table (id, title, passage, one-line summary), and ask whether it is
   right. Then ask about each proposed cut on its own, quoting the verses' gist and the reason,
   with options such as cut / keep / summarise-in-plan. A `hard` passage the user keeps gets the
   flag and is told gently.
6. Write `content/plans/<BOOK>.json` (format and rules in `src/core/content/plan.ts`; `summary` is
   one or two kid-friendly sentences) and run `npm run validate:content`.

Done when every verse of the range is in exactly one planned passage, an approved gap or an
approved `skipped` entry, and validate:content passes.

## 4. Retell

For each planned passage, write one line per verse it reads into
`content/source/retelling/<BOOK>.txt` (`EXO 1:1 …`), keeping the file in chapter and verse order.
Follow `content/source/retelling/STYLE.md` rule by rule; it is the standard the check holds you to.
A new book needs no code changes: the loader reads every `retelling/*.txt`.

Done when every verse of every planned passage in the range has its line.

## 5. Check the meaning

Dispatch one subagent with the brief in [checker.md](checker.md), giving it the passage ids. Then:
fix every finding you agree with, and keep each finding you leave as it is, with the reason, for
the report. Run the check again on any verse you changed.

Done when a check pass comes back with no finding you have not either fixed or listed.

## 6. Record and verify

1. Narration (Windows):
   `ESPEAK_LIB="C:/Program Files/eSpeak NG/libespeak-ng.dll" ESPEAK_DATA="C:/Program Files/eSpeak NG/espeak-ng-data" .venv-narration/Scripts/python scripts/audio/narrate.py`
   (it records only new or changed lines; macOS uses `.venv-narration/bin/python` without the env).
   Run it after step 1 changed anything too, as questions and answers are recorded as well.
2. `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`. A failure in
   something this run did not touch: report it rather than fix it.

## 7. Commit and report

Commit only the files this run changed (the user's other work may be in the tree), to `main`, with
a message that says the retold text is a **DRAFT for human review**, then push.

Report to the user: the passages retold (ids and references), the cuts made, check findings left
as they are, stale review edits, unclear notes, and that the text is ready to review at
`/review.html` (`npm run dev`).
