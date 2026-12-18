---
name: new-foe
description: Propose, build and register a new Bible Quest foe sprite with the body-plan rig (scripts/art/foe_rig/). Use when the user asks for a new monster or foe, a better foe for an encounter, or when the new-encounter flow needs a foe.
---

# New foe

Every new foe goes through one route: a **spec** (`art/foe-specs/<id>.json`) drives a
**body-plan rig** that sets the parts and the motion, then an automatic **finisher** paints the
final pixel art with local SDXL. Nobody draws anything by hand. Old foes keep their own scripts
(art/README.md) until someone asks for one to be rebuilt.

Two stops for the user: they approve the **proposal** (concept + grey-box rig) and then test the
**finished foe** in the gallery. Never skip the first stop.

## 0. Setup

- Python with numpy + Pillow: `PY=C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe`
  (ComfyUI's bundled Python).
- ComfyUI for the finish step only. If `curl -s http://127.0.0.1:8188/system_stats` fails, start
  it in the background: `cd C:/ComfyUI/ComfyUI_windows_portable && ./python_embeded/python.exe -s ComfyUI/main.py --windows-standalone-build --disable-auto-launch`.
  Models it uses: `sd_xl_base_1.0`, LoRA `pixel-art-xl`, ControlNet `xinsir-canny-sdxl`.

## 1. Propose

1. Read the encounter (`content/encounters/<book>/<id>.json`) and its passage. Foes are personified
   obstacles, chaos or temptations from the passage, **never biblical people** (CLAUDE.md).
2. Pick a plan:
   - `beast`: four legs, body, neck, head, tail. Shape keys: `bodyLength bodyHeight legLength legThick headSize horns ribs`.
   - `flyer`: body, head with beak, two wings, tail, dangling legs; hovers. Keys: `bodySize wingSpan headSize hover`.
   - `object`: a thing come alive (basket, jar, purse). Body, rim, lid, face, arms; hops. Keys: `width height taper arms`.
     If none fits, say so and propose a new plan in `plans.py` instead of forcing one.
3. Write `art/foe-specs/<id>.json` (copy a sibling): `id name concept encounters plan status finisher voice shape palette prompt negative seed`, with `status` `"draft"`. Palette roles the plan uses:
   `body belly dark outline eye pupil` plus `hoof horn dust` (beast), `wing accent` (flyer),
   `rim lid mouth spill` (object). Keep 1px-outlined, chunky, small-palette: match the hero.
4. `$PY scripts/art/foe_rig/build.py <id> --rig`, then **look at** `art/foe-rig/<id>-rig.png`
   yourself (idle, attack, hurt, death; facing left, feet on the line, attack reaches left).
5. Show the user the concept, the plan, the passage it fits, and the rig picture/GIF. Wait for a yes.

## 2. Build

1. `$PY scripts/art/foe_rig/build.py <id>` (the spec's `finisher`, default `parts`) — about 30 s
   for `parts`, ~10 min for `frames`. `--bakeoff` makes both. It writes `src/assets/foes/<id>.png`,
   the measured `game` numbers into the spec, previews in `art/foe-rig/`, and regenerates
   `src/core/content/rigFoes.generated.ts` (never edit it by hand). No edits to `schema.ts` or
   `FoeSprite.ts` are needed.
2. Look at `art/foe-rig/<id>-<finisher>.png`. If the AI drifted, tune `finish.denoise`
   (default 0.62; lower keeps the rig's colours), `finish.control` (0.75), `finish.colors` (14),
   the prompt/negative, or `seed`, and rebuild.
3. Point the encounter's foe at it: `"sprite": "<id>"`. Run `npm run validate:content`.
4. Add the foe to the table in `art/README.md` ("Rig foes") as AI-drafted, needing review.

## 3. Test

- `npm run dev`, then `/?scene=foes&encounter=<encounter id>` (DRAFT tag under the name),
  `&bakeoff=1` to compare finishers. Screenshot it and look before saying it works.
- Run `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`.
- Tell the user the art is an **AI draft**. When they approve it, set `"status": "approved"` and run
  `$PY scripts/art/foe_rig/build.py --registry`.

## Called from the new-encounter flow

Input: the encounter id and section. Do steps 1–3 for each section foe that needs new art; the
proposal stop still applies (batch all of an encounter's proposals into one message).
