---
name: new-foe
description: Proposes, paints and registers a new Bible Quest foe (a guide painted in code by scripts/art/paint_foes.py, then redrawn smooth with the smooth-foe skill). Use when the user asks for a new monster or foe, a better foe for an encounter, or when a new encounter needs a foe.
---

# New foe

Every new foe goes one route:

1. **Paint** every frame in code as a guide (`scripts/art/paint_foes.py`, engine `foe_engine.py`).
2. **Redraw** the guide in the game's smooth, hand-painted style with the `/smooth-foe` skill.
3. **Register** it by hand and check it in the gallery.

The guide is pixel art and never goes into the game: `src/assets/foes/` holds smooth sheets only.

The user approves the **proposal** (concept + painted preview) before any redrawing, then looks at the
**finished foe** moving in the gallery, about three at a time. Never skip the first stop.

## 1. Propose and paint

1. Read the encounter (`content/encounters/<book>/<id>.json`) and its passage. Foes are personified
   obstacles, chaos or temptations from the passage, **never biblical people** (CLAUDE.md).
2. Write the painter in its own file, `scripts/art/foes/<name>.py` (`lonely_blanket.py` paints
   `lonely-blanket`): a `frame(state, f)` that returns one cell. `paint_foes.py` finds it by itself; take
   shapes from `foe_engine` and shared helpers (`poof`, `glare`…) from `paint_foes`. The layout is
   fixed: 128px cells, 8 columns, rows idle 8 / attack 8 / hurt 4 / death 8, facing **left**, ground
   line y=120. Small palette (5-tone ramps), 1px outline (`c.outline()`), chunky shapes.
   Model the motion on `storm_cloud_frame`, `crow_frame`, `basket_frame`: squash and stretch, a
   clear windup then impact (keep the impact frame, usually 4), wide eyes and a roar on the attack,
   `flash` on hurt frame 0, and a hurt frame 2 that winces with the whole foe in view. Do not paint a death: every foe shares
   one (it bursts into bits of what it is made of). Name its bits in `KINDS` in
   `scripts/art/burst_death.py` and the painter adds the row.
   Where they suit the foe, also paint a second attack after a charging turn (`heavy`) and moves of its
   own (`EXTRAS`: move, guard, trick); the header of `paint_foes.py` says how.
   Keep everything inside the cell and the body in one connected piece on idle/attack frames.
3. `python scripts/art/paint_foes.py <name> --preview` writes the guide to `art/foe-guides/<name>.png`.
   **Look at** `art/foe-previews/<name>.png` yourself and fix it. Always give the name: without one the
   script repaints every guide, and some were changed after they were painted.
4. Show the user the concept, the passage it fits, and the painted preview. Wait for a yes.

## 2. Redraw it smooth

Follow the `/smooth-foe` skill from its step 1. Do step 3 below before its last step, where the user
approves the finished foe: that is the only approval after the proposal.

## 3. Register and test

1. Add the id to `FOE_SPRITES` (`src/core/content/schema.ts`), its layout to `SHEETS` in
   `src/scenes/battle/FoeSprite.ts` (sizes in `/smooth-foe` step 5; `...GLIDE` for floaters), and its
   family to `src/core/content/foeFamilies.ts`. List it in `PAINTED_FOES`
   (`src/core/content/foeArt.ts`) with `status: 'draft'` (the gallery tags it DRAFT) and its
   synthesized voice (`beast`, `flyer`, `object`).
2. Point the encounter's foe at it (`"sprite": "<id>"`), run `npm run validate:content`.
3. `npm run dev`, `/?scene=foes&encounter=<encounter id>` (add `&freeze=1` for screenshots); watch
   idle → attack → hurt → death and look at the screenshots yourself.
4. Add its recipe to `art/README.md`, marked **AI-drafted, needs human review**.
5. `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`.
6. Show the user the finished foe as `/smooth-foe` step 5 says. When they approve it, set its `status`
   in `PAINTED_FOES` to `'approved'`.

## Art for a whole encounter

Input: the encounter id and section. Do steps 1–3 for each section foe that needs new art; the
proposal stop still applies (batch all of an encounter's proposals into one message).
