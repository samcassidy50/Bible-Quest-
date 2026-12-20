# Kid-friendly retelling

The verse text Bible Quest shows and reads aloud. Each verse is retold in simple words for
children, keeping the meaning of the passage: nothing added or left out that changes what it says.

- **Format:** one verse per line, `GEN <chapter>:<verse> <text>`, one file per book
  (`<CODE>.txt`, codes in `BOOK_NAMES`, `src/core/content/bible.ts`). Only the verses the game
  reads are here: a unit test checks every line is read by a built encounter or a planned passage
  (`content/plans/`).
- **How it is made:** with the `/retell` skill, verse by verse from the World English Bible in
  `../web/` and the rules in [STYLE.md](STYLE.md), never from memory. Retold verses are **drafts**
  until a human reviews them (`/review.html`; `scripts/content/apply_review_edits.ts` applies the
  edits saved there).
- **Narration:** after changing a verse, re-record it with `scripts/audio/narrate.py` (a unit test
  fails while any verse has no up-to-date recording).
- **Questions:** each encounter's question `highlight` and orb `word` must appear word for word in
  this text; `npm run validate:content` checks them.

## Adding a book

Run `/retell <CODE> <chapters>`: it saves the WEB text, plans the passages with you, and creates
`<CODE>.txt`. The game loads every `.txt` here, so no code changes are needed.
