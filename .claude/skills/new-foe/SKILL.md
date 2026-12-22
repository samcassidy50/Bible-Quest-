---
name: new-foe
description: Propose, paint, restyle and register a new Bible Quest foe sprite (painted in code by scripts/art/paint_foes.py, then its idle and attack rows redrawn by local SDXL img2img). Use when the user asks for a new monster or foe, a better foe for an encounter, or when the new-encounter flow needs a foe.
---

# New foe

Every new foe goes one route, the one that made the thunder-cloud, viper, deluge, whirlwind,
pecking-crow and empty-basket:

1. **Paint** every frame in code (`scripts/art/paint_foes.py`, engine `foe_engine.py`).
2. **Restyle** the idle and attack rows with SDXL img2img, one frame at a time, the painted frame as
   the guide (`scripts/art/comfy/gen_i2i.py`).
3. **Build** the game sheet (`scripts/art/comfy/build_foe.py`): key out the background with the
   painted silhouette, one shared palette, the painter's face copied onto every frame, hurt and
   death from code or the painter.
4. **Register** it by hand (`FOE_SPRITES`, `FoeSprite.ts`) and check it in the gallery.

For a smooth, hand-painted foe instead of pixel art, step 2 onwards is the `/smooth-foe` skill (Qwen-Image-Edit).

The body-plan rig (`scripts/art/foe_rig/`, `parts`/`frames` finishers) is retired for new foes:
its art was flat and its motion stiff. Only `famine-cow` still uses it.

Two stops for the user: they approve the **proposal** (concept + painted preview) and then look at
the **finished foe** in the gallery. Never skip the first stop.

## 0. Setup

- `python` (system, has Pillow) runs `paint_foes.py` (it imports `foe_engine` from its folder).
- `PY=C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe` (numpy + Pillow) runs the
  `scripts/art/comfy/` scripts.
- ComfyUI on :8188. If `curl -s http://127.0.0.1:8188/system_stats` fails, start it in the
  background: `cd C:/ComfyUI/ComfyUI_windows_portable && ./python_embeded/python.exe -s ComfyUI/main.py --windows-standalone-build --disable-auto-launch`.
  Models: `sd_xl_base_1.0`, LoRA `pixel-art-xl`. No ControlNet.

## 1. Propose and paint

1. Read the encounter (`content/encounters/<book>/<id>.json`) and its passage. Foes are personified
   obstacles, chaos or temptations from the passage, **never biblical people** (CLAUDE.md).
2. Write a `<name>_frame(state, f)` painter in `paint_foes.py` and add it to `FOES`. The layout is
   fixed: 128px cells, 8 columns, rows idle 8 / attack 8 / hurt 4 / death 8, facing **left**, ground
   line y=120. Small palette (5-tone ramps), 1px outline (`c.outline()`), chunky shapes; match the hero.
   Model the motion on `storm_cloud_frame`, `crow_frame`, `basket_frame`: squash and stretch, a
   clear windup then impact (keep the impact frame, usually 4), wide eyes and a roar on the attack,
   `flash` on hurt frame 0, and a death that reads as defeat without gore (`poof`, falling bits).
   Keep everything inside the cell and the body in one connected piece on idle/attack frames
   (`build_foe.py` keeps only the largest blob).
3. `python scripts/art/paint_foes.py <name> --preview --out art/foe-wip/painted` (the guide; never
   into `src/assets/foes/`), then **look at** `art/foe-previews/<name>.png` yourself and fix it.
4. Show the user the concept, the passage it fits, and the painted preview. Wait for a yes.

## 2. Restyle and build

1. One row at a time, same seed and prompt for the whole row (use a fresh prefix each run; ComfyUI
   numbers repeated names `_00002_`, which `build_foe.py` doesn't read):
   `EXTRA_NEG=", <avoid terms>" $PY scripts/art/comfy/gen_i2i.py art/foe-wip/painted/<name>.png C:/ComfyUI/ComfyUI_windows_portable/ComfyUI/input <prefix> <row> 8 0.5 7 "pixel art sprite of <the foe>, side view facing left, game enemy, clean outline, flat colors, plain grey background"`
   for row 0 (idle, prefix e.g. `abi5`) and row 1 (attack, `aba5`). Start at strength 0.5. If the
   face or shape drifts between frames, lower it (the whirlwind needed 0.42).
2. `KEEP_EYES=1 FACE_COLORS=<the painter's eye/mouth/teeth hex colours> ACCENT=<beak/eye hex, or none> NO_SHADOW=1 PAINTED_ROWS=death $PY scripts/art/comfy/build_foe.py src/assets/foes/<name>.png art/foe-wip/painted/<name>.png <idle prefix> <attack prefix>`
   (options in the script's docstring). `FACE_COLORS` copies the painted face exactly onto every
   frame, so faces never drift; give each face colour its own hex not used elsewhere on the body.
   Hurt is built in code (white flash, knock-back); `PAINTED_ROWS=death` (or `hurt,death`) takes
   those rows from the painter.
3. Look at `src/assets/foes/<name>_preview.png` (then delete it). If the AI drifted, change the
   strength, prompt, `EXTRA_NEG` or seed and redo that row. Never edit the PNG by hand.

## 3. Register and test

1. Add the id to `FOE_SPRITES` (`src/core/content/schema.ts`) and a layout to `HAND_SHEETS` in
   `src/scenes/battle/FoeSprite.ts` (`...PAINTED`, `...GLIDE` for floaters, `bodyHeight`,
   `shadow`, `front`, `impact`). List it in `PAINTED_FOES` (`src/core/content/rigFoe.ts`) with
   `status: 'draft'` (the gallery tags it DRAFT) and its synthesized voice (`beast`, `flyer`,
   `object`).
2. Point the encounter's foe at it (`"sprite": "<id>"`), run `npm run validate:content`.
3. `npm run dev`, `/?scene=foes&encounter=<encounter id>` (add `&freeze=1` for screenshots); watch
   idle → attack → hurt → death and look at the screenshots yourself.
4. Add an entry in `art/README.md` next to the thunder-cloud one: recipe (prompt, strength, seed,
   env options) and **AI-drafted, needs human review**.
5. `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`.
6. Tell the user the art is an **AI draft**. When they approve it, set its `status` in
   `PAINTED_FOES` to `'approved'`.

## Called from the new-encounter flow

Input: the encounter id and section. Do steps 1–3 for each section foe that needs new art; the
proposal stop still applies (batch all of an encounter's proposals into one message).
