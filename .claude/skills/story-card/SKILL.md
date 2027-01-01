---
name: story-card
description: Paints a Bible Quest story card, the picture in an arched window that a passage gives on its first win, as a glass scene (scripts/art/story_cards/) repainted in storybook style with local Qwen-Image-Edit. Use when the user asks for a new or better story card, for the next batch of cards, or when a new encounter needs its window.
---

# Story card

Every passage has one window. A scene file, `scripts/art/story_cards/scenes/gen_024.py`, describes
it with shapes; the engine (`glass.py`) adds the lead lines, light and bevels. The game shows a
**storybook painting** made from that scene (step 7), chosen by the user. Nobody draws by hand, and
the files in `src/assets/cards/` are never edited.

The glass scene is the guide for the painting, so it still has to be right. Its finish is **smooth** glass: clean curves and thin dark lead, no pixels.
The stone hall behind the windows is a separate painting (`scripts/art/comfy/paint_screens.py cards`).

A passage with no scene shows a plain patterned window, so cards can come in small batches.
Work only on passages the user asked for. There are two routes:

- **Three options:** every passage outside John, and John's passages marked `hard` or `grown-up`
  (`flags` in `content/plans/JHN.json`). About 5 at a time: draw options A, B and C, show them all
  together, then stop: the user picks, never you.
- **One idea:** John's other passages. About 10 at a time: draw one scene each, skip steps 5 and 6, and
  show the user the **finished** paintings together (step 7).

Commands use `python` (Windows). On macOS use `python3`.

## 1. Read, then choose the ideas

1. `python scripts/art/paint_story_cards.py --list` shows what is painted, draft or missing.
2. Read the passage in `content/source/retelling/<BOOK>.txt`, all of it. Its verses are in the
   encounter's `passage` field. Never work from memory.
3. Choose **three different ideas** (one, on the one-idea route), each one moment a child would
   remember, each said in one sentence (`IDEA`). A new colour or a small change of pose is not a new option: change the moment,
   the distance (wide view, figures, close up) or the layout. One or two
   large figures, or one large thing. A crowd becomes two or three people.
4. Look at the windows next to it in `art/story-cards.png`. Neighbours need different layouts and
   main colours.

## 2. Rules for the picture

- **God is shown only as light**, never as a person, face or hand.
- **Jesus is never drawn: no hands, shadow, back or outline.** Objects, light, and other people's faces
  and poses show that He is there.
- Nothing that is not in the passage, and nothing that goes against it: count things (eleven
  stars, seven cows), and no sun, moon or stars before the fourth day (Genesis 1:14).
- Nothing gory or frightening. For a hard passage, show the moment before or after, or the help
  God gives.
- No round light or sun disc right behind a head: it reads as a halo. Use a beam from above
  (`light`), or put the sun to one side.
- Joseph in Egypt always wears the striped sash (`STRIPES`, only his). `joseph-servant` (brown hair)
  until Genesis 41:14, `joseph-egypt` (black wig) after he stands before Pharaoh.
- People look the same on every card. Take colours from `CAST` in `people.py`; add a new person
  there first, with clothes that differ from everyone they appear beside. Skin is brown.
- No words in the glass.

## 3. Write the scenes

Copy the closest scene file and change it, keeping `IDEA` and `STATUS`.

- One idea: `scenes/jhn_001.py`, `STATUS = 'draft'`.
- Three options: `options/gen_024_a.py`, `_b.py` and `_c.py`, `STATUS = 'option'`. They are only
  drawn on the options sheet and never reach the game; until the user picks, the game shows the plain window.

- The glass is 104 x 150 units, y down, and fractions are fine. The point of the arch is at x 52; corners above y 60 are
  cut off, so keep faces and stars between x 15 and 90 there.
- Paint back to front with `w.add(mask, colours, cut)`.
  Shapes: `arch poly blob under ell star`. Cuts: `shards rays waves bricks`, or any whole-number
  expression such as `X // 9`.
- `At(x, y, s, flip, turn)` draws in its own small space, so a shape can be resized and mirrored.
- People (`people.py`): `figure(w, x, y, who, s, mood, tall, arms, look)` is a whole person in a robe,
  posed by where the hands are; also `head`, `bowing`, `crowd`, `arm`, `eyes`, `mouth`.
- Animals (`animals.py`): `sheep goat cow donkey camel lion elephant giraffe bird`.
- Buildings and props (`props.py`): `ark tent house pyramid palm column wall sack jar cup ear sheaf
basket altar cart bag coin flame cloud rain bolt bars`, the ground (`hills`, `sea`) and God's light
  (`light`, a beam; `glory`, round). Add to these rather than drawing the same thing twice.
- Plants (`nature.py`): `trunk crown berry flower leaf`.
- `rays` draws a black knot where its lines meet: put that point outside the window or cover it.
- `w.dot(mask, colour)` paints over the lead: eyes, beaks, small marks. Draw marks with `ell` and
  `stroke(width, *points)` (a curved line: mouths, stalks, veins).
- Never test `X ==` or `Y ==`: that paints a jagged sliver. In a cut use `//` once, at the end, and
  `/` inside it, or the line comes out as steps.
- **The lead eats small things.** A shape needs to be at least 7 units across, with no thin points.
  Use `fine=True` for small shapes, and `dot` for anything under 5 units.
- Big flat panes: a background in 15 to 45 pieces, a robe in 2 to 8. Strong light against dark
  shows the figure; do not put brown on brown.
- `Win((x, y, reach))` puts the light where the story's hope is.

## 4. Paint and look

```
python scripts/art/paint_story_cards.py gen-024 gen-025 --options   # no ids: all that have options
```

Look at the sheet in `art/story-card-options/` yourself: a row per passage, large and at collection size. For
one window gold and unlit, and for the one-idea route, run it with `gen-024 --preview` instead
(`art/story-cards-check.png`). Ask:

- Would a child who read the passage name the story **from the small one**?
- Does each face read as a face, with the right mood? Are hands and heads joined to bodies?
- Is anything there that the passage does not say? A half circle of light on the horizon is a sun.
- Is any part of Jesus drawn, even a hand or a shadow?
- Are A, B and C really three different pictures?

Fix every "hidden by the lead" warning. Expect two or three rounds.

## 5. Show the options, then stop (three options only)

Commit, then send the user the sheet with the `IDEA` of each option, and wait for
a choice per passage ("1 B, 2 A..."). They may also ask for changes or a new option.

## 6. After the user picks (three options only)

For each passage, move the chosen file to `scenes/<id>.py`, set
`STATUS = 'approved'`, and fix the "option B" in its first line. Ask whether to keep or drop the
others; to keep them, leave them in `options/`. Then paint it.

## 7. Paint the storybook picture

Uses ComfyUI's own Python (it has numpy) and a running ComfyUI. One image job at a time: check no
other session is generating. Start it in the background, and stop it when done:

```
cd C:/ComfyUI/ComfyUI_windows_portable && ./python_embeded/python.exe -s ComfyUI/main.py --windows-standalone-build --disable-auto-launch
```

1. In `art/story-cards-painted/cards.json` add `"gen-024": {"text": "...", "edits": []}`. Say what
   each thing and person is, what they wear and how many there are ("The lion is an animal and wears
   no clothes at all"). Without that the model dresses animals, drops small things and adds people.
2. Paint it, about a minute a card:

   ```
   C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe -X utf8 scripts/art/comfy/paint_storybook.py gen-024
   ```

3. Look at `art/story-cards-painted/gen-024.webp` at full size against the passage. Check the count
   of hands, arms, people and animals; that men, women and children read as such (grown Joseph has
   turned into a girl or a child: short cropped hair and a thin gold headband fix it); no halos,
   writing or modern signs; nothing added such as a lake; in John, nobody who could be Jesus.
4. A wrong whole picture: sharpen its `text` and repaint with `--seed 41`. One wrong part: keep the
   picture and add `--edit "Change only ..."`, naming exactly who and what. An edit about one person
   can change another (a shave took an old man's beard), so look at the whole picture again.
5. Show the user the pictures, about ten at a time for John, each with its `IDEA`, and wait for
   approval. Then set a one-idea scene's `STATUS` to `'approved'`.

## 8. Put it in the game

1. `python scripts/art/paint_story_cards.py --preview` with ComfyUI's Python repaints every window
   and the sheet `art/story-cards.png`. If `plain.webp` or the frames change, restore them.
2. Look at it in the game: `npm run dev`, then `/?scene=cards` (`&freeze=1` for screenshots; dark
   windows light up only for passages the save has won).
3. `npm run lint && npm run typecheck && npm run test:coverage`, and the `storyCards` e2e test.
4. Commit the scene file, `cards.json`, both WebPs and the sheet together.
