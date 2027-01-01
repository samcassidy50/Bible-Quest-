# Big projects: what we decided (2027-01-01)

Words in `GLOSSARY.md`; the download decision in `docs/adr/0001-john-is-a-book-download-on-android.md`.
Sizes are estimates.

## Scope

- **Genesis stays at its 68 passages.** No Cain and Abel, Abraham, Isaac or Jacob, and no Exodus.
- **First store release: Genesis only,** Android first. John follows as an update.
- Nothing is published yet, so old saves need no special care.

## Order

1. Merge `main` into `john`, then `john` into `main`, with John a hidden book: store builds leave its files out.
   This also brings Genesis's 32 kbps narration (the app goes from about 142 MB to 113 MB).
2. Android store release of Genesis. Meanwhile, redraw the 10 monsters it shares with John; the release takes
   those approved in time and does not wait for the rest.
3. Build the online review page early, so that reading John runs alongside everything else.
4. John's backgrounds, then its story cards, then its own 14 monsters.
5. Build the book download for Android before John is switched on.
6. Later: moving cards for John; the monsters' extra moves (walk, guard, trick) as a project of their own.

The PC paints one thing at a time, so the art waits in a queue.

## John is switched on when

- you and a second person have reviewed every verse, question and answer;
- every passage has its background and its story card;
- the download works on Android.

Its monsters and moving cards may come after.

## Size

- The 150 MB budget stays for the Android app. John is a book download: over Wi-Fi only, as a whole, when the
  player reaches it. Its map stays locked until then, and the rest of the app keeps working.
- On iPhone, John is built in (about 230 MB in all).

## John's art

- **Jesus is never drawn:** no hands, shadow, back or outline. Objects, light, and other people's faces and
  poses show that He is there.
- **Backgrounds:** one per passage, reused where it makes sense, such as the same place and time.
- **Story cards:** one idea per passage, shown finished about 10 at a time. The 18 passages marked `hard` or
  `grown-up` get three options each.
- **Monsters:** checked once by you, finished and moving in the gallery, about three at a time. This replaces
  the three stops in the `/smooth-foe` skill.

## Online review page

A private Claude page with the text, the audio and a note for each line, shared by you with the second
reviewer. First test a small version: can they open it and save notes, and does the audio fit?

It is made (1 January 2027), with all 102 passages of John: https://claude.ai/artifact/EE4hf8AQsfNMDVRyF4QFst.
The second reviewer has still to be invited and to save a note; someone outside your Claude organization has to be
invited as an Editor.

- **After changing John's text or recordings:** `npx vite-node scripts/content/build_online_review.ts jhn`, then
  update that page with the changed files from `dist-review/` (two files for each passage, 53 MB in all; send the
  passages first and `index.html` last). Notes stay: they are in the page's database.
- **To act on the notes:** save the database's `notes` collection to a file (`db_list` with `as_file`), run
  `npx vite-node scripts/content/import_online_notes.ts <file>`, then `apply_review_edits.ts`, which lists them.
  A note that was acted on does not come back unless its writer changes it. Its `done` collection says who has
  finished which passage.

## Documents to change in step 1

- `docs/DESIGN.md`: "work fully offline", the Genesis passages "not built yet", and Phase 7 (Genesis 12-50, then
  Exodus).
- `docs/john-plan.md`: the rule that John waits for its backgrounds before merging.
- `CLAUDE.md` and the `/smooth-foe` and `/story-card` skills: the new approval steps, and how Jesus is shown.
