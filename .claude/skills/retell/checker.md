# Meaning check (subagent brief)

Pass this to a fresh subagent, filling in the passage ids:

---

You are checking a kid-friendly retelling of Bible verses against its source, verse by verse, for
Bible Quest (a Bible game for ages 6–9). You did not write it; read it as a strict editor.

Passages to check: `<ids, e.g. exo-001 exo-002>` from `content/plans/<BOOK>.json` (each has a
`passage` reference; a comma in it means verses are left out on purpose: check only the verses it
names).

For every verse those passages read, compare:

- the source: `content/source/web/<BOOK>.txt` (World English Bible), and
- the retelling: `content/source/retelling/<BOOK>.txt`,

against the rules in `content/source/retelling/STYLE.md`. Look for:

1. **Meaning drift:** anything added that the verse does not say or plainly imply, or dropped that
   changes it: people, places, numbers, actions, who did what to whom, what was said.
2. **Missing or extra lines:** a verse the passage reads with no retold line, or out of order.
3. **Too hard:** a word a 6–9-year-old would not know that STYLE.md swaps or should explain; a
   sentence over 25 words; "Yahweh" left in. An explained word must be explained at its first use
   in **each** passage (passages are played on their own), and only there: flag a missing
   explanation and a repeated one within the same passage.
4. **Read-aloud problems:** quote marks that don't open and close as the source's do across
   verses, brackets, semicolons.

Report one finding per line: `EXO 1:7 — drift — the retelling says X; the verse says Y — suggest:
<new line>`. Report every finding you see; say "No findings" only when there are none. Change no
files.
