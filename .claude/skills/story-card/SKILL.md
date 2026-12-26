---
name: story-card
description: Paint a Bible Quest story card, the pixel stained-glass window a passage gives on its first win (scripts/art/story_cards/). Use when the user asks for a new or better story card, for the next batch of cards, or when a new encounter needs its window.
---

# Story card

Every passage has one window. A scene file, `scripts/art/story_cards/scenes/gen_024.py`, describes
it with shapes; the engine (`glass.py`) adds the lead lines, light and bevels. Nobody draws by
hand, and the PNGs in `src/assets/cards/` are never edited.

A passage with no scene shows a plain patterned window, so cards can come in small batches.
Paint **3 to 6 at a time**, one story at a time, and stop for the user to look at each batch.

## 1. Read, then choose one idea

1. `python3 scripts/art/paint_story_cards.py --list` shows what is painted, draft or missing.
2. Read the passage in `content/source/retelling/<BOOK>.txt`, all of it. Its verses are in the
   encounter's `passage` field. Never work from memory.
3. Choose **one moment** a child would remember, and say it in one sentence (`IDEA`). One or two
   large figures, or one large thing. A crowd becomes two or three people.
4. Look at the windows next to it in `art/story-cards.png`. Neighbours need different layouts and
   main colours.

## 2. Rules for the picture

- **God is shown only as light**, never as a person, face or hand.
- Nothing that is not in the passage, and nothing that goes against it: count things (eleven
  stars, seven cows), and no sun, moon or stars before the fourth day (Genesis 1:14).
- Nothing gory or frightening. For a hard passage, show the moment before or after, or the help
  God gives.
- People look the same on every card. Take colours from `CAST` in `people.py`; add a new person
  there first, with clothes that differ from everyone they appear beside. Skin is brown.
- No words in the glass.

## 3. Write the scene

Copy the closest scene file and change it. Keep `IDEA`, and `STATUS = 'draft'`.

- The glass is 104 x 150 pixels, y down. The point of the arch is at x 52; corners above y 60 are
  cut off, so keep faces and stars between x 15 and 90 there.
- Paint back to front with `w.add(mask, colours, cut)`.
  Shapes: `arch poly blob under ell star`. Cuts: `shards rays waves bricks`, or any whole-number
  expression such as `X // 9`.
- People: `head(w, cx, cy, who, mood)`, `eyes`, `mouth`, `coat` (Joseph's robe).
- Plants: `trunk crown berry flower leaf` in `nature.py`.
- `w.dot(mask, colour)` paints over the lead: eyes, beaks, small marks.
- **The lead eats small things.** A shape needs to be at least 7 pixels across, with no thin points.
  Use `fine=True` for small shapes, and `dot` for anything under 5 pixels.
- Big flat panes: a background in 15 to 45 pieces, a robe in 2 to 8. Strong light against dark
  shows the figure; do not put brown on brown.
- `Win((x, y, reach))` puts the light where the story's hope is.

## 4. Paint and look

```
python3 scripts/art/paint_story_cards.py gen-024 --preview
```

Look at `art/story-cards-check.png` yourself: large, at collection size, gold and unlit. Ask:

- Would a child who read the passage name the story **from the small one**?
- Does each face read as a face, with the right mood? Are hands and heads joined to bodies?
- Is anything there that the passage does not say?

Fix every "hidden by the lead" warning. Expect two or three rounds.

## 5. Finish the batch

1. `python3 scripts/art/paint_story_cards.py --preview` repaints everything and the sheet
   `art/story-cards.png`.
2. Look at it in the game: `npm run dev`, then `/?scene=cards` (`&freeze=1` for screenshots; dark
   windows light up only for passages the save has won).
3. `npm run lint && npm run typecheck && npm run test:coverage`, and the `storyCards` e2e test.
4. Show the user the batch with each `IDEA`, and say the art is a **draft**. When they approve a
   window, set its `STATUS = 'approved'`. Commit scene files, PNGs and the sheet together.
