---
name: smooth-foe
description: Redraw a painted Bible Quest foe in the smooth hand-painted style with local Qwen-Image-Edit (ComfyUI) and build it into a smooth 256px game sheet. Use when the user asks for a smooth, painted or non-pixel foe, to redraw a foe with Qwen, or to fix a smooth foe whose frames grow, sprout extra puffs or drift.
---

# Smooth foe (Qwen redraw)

The route that made the smooth `thunder-cloud`: a painted guide sheet, every frame redrawn by
Qwen-Image-Edit-2511 with a per-frame instruction, then a builder that cuts the frames out, holds
them to the guide's size and writes a smooth sheet. Model output drifts from frame to frame; most of
this skill is about pinning it down.

For the wisps, use the shorter route in **Wisps** below.

The user checks the art at three stops: the test frames, the full comparison, the labelled frame
sheet. Show each one with `SendUserFile` and wait for their word before moving on.

## Setup

- ComfyUI on :8188. If `curl -s http://127.0.0.1:8188/system_stats` fails, start it in the
  background: `cd C:/ComfyUI/ComfyUI_windows_portable && ./python_embeded/python.exe -s ComfyUI/main.py --windows-standalone-build --disable-auto-launch`.
  It needs the ComfyUI-GGUF node and the four Qwen files listed in the header of
  `scripts/art/comfy/gen_qwen_edit.py`.
- Three Pythons: system `python` runs `paint_foes.py` and `gen_qwen_edit.py` (Pillow only);
  `PY=C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe` runs `build_smooth_foe.py`
  (numpy).
- One frame takes 60–110 s on the 8 GB RTX 5060. Run whole rows with `run_in_background`.
- Work in `art/foe-wip/<name>-qwen/` (frames, `prompt.txt`, `notes.json`).

## 1. Guide

`python scripts/art/paint_foes.py <name> --scale 4 --out art/foe-wip/painted-4x` paints the 4×
guide Qwen reads (`CELL=512`); the 1× guide in `art/foe-wip/painted/<name>.png` is what the builder
fits to. A foe with no painter goes through the `/new-foe` skill's paint step first.

Lay out both guide rows large and **look at every frame**: each one differs (a lightning flicker
on two idle frames, a raised arm, an open mouth), and the instructions must name those differences.

## 2. Instructions

- `prompt.txt`: one shared instruction: the creature in the target style, "copy the picture
  exactly: same pose, size, position, outline and facing direction", "do not add anything that is
  not in the picture", "plain flat grey background, no text".
- `notes.json`: one sentence per frame, `{"idle": {"0": "..."}, "attack": {...}}`, saying exactly
  what that frame shows (mouth shape, bolt or none, which way the arm points) and what it lacks.
  Qwen follows the words over the picture: "keep any lightning bolt" put bolts on frames that had
  none, and leaving the rain unmentioned dropped it. Name small things as small ("the few tiny
  rain specks stay tiny").
- Body parts that tend to sprout (a cloud's back puffs) get "one single outline, no extra puffs
  behind or above it" in their note.

## 3. Test, then render

1. Render idle 0 alone, without `REF`:
   `CELL=512 python scripts/art/comfy/gen_qwen_edit.py art/foe-wip/painted-4x/<name>.png art/foe-wip/<name>-qwen 0 1 7 "$(cat prompt.txt)"`.
   Look at it beside its guide frame; it becomes the look every other frame copies.
2. Test two or three telling frames (a plain idle, a special idle, the impact frame) with
   `REF=<dir>/idle-0.png NOTES=<dir>/notes.json START=<i>`, appending "Draw it in the same style and
   colours as image 2." to the prompt. **Stop 1**: show them.
3. Render the rows in the background. Idle frames built by `IDLE_BODY` (step 4) need rendering only
   when they carry extras below the body (rain, a flicker); otherwise idle 0 alone is enough. Render
   hurt and death too when the guide's rows are real poses; the builder uses them when every frame
   of the row exists.
4. Build a comparison grid (guide row / old sheet / Qwen row per state) and inspect it at full
   size, since small views make a darker back layer look like a doubled body. Re-roll a bad frame
   with a new seed into a side folder (`seed23/`) and keep the old one. **Stop 2**: show the grid.

### When the bodies will not match

If the guide has hard pixel blocks that Qwen copies, blur it first with
`$PY scripts/art/comfy/soften_guide.py <4x guide> <dir>/guide-soft.png`. If `REF` makes Qwen copy the
reference's pose, drop it. If the bodies still differ frame to frame, stop rendering rows: keep idle 0
as the only body, have Qwen edit just the face on it (`CELL=1024`, "change only the face, keep
everything else exactly the same") and draw the attack effect alone, then animate in code as
`scripts/art/comfy/build_smooth_squall.py` does. Check that effects start at the mouth and that no
frame touches the edge of its cell (the end would be cut off).

## 4. Build

`GUIDE=art/foe-wip/painted/<name>.png IDLE_BODY=0 $PY scripts/art/comfy/build_smooth_foe.py art/foe-wip/<name>-qwen src/assets/foes/<name>-smooth.png`,
then move `<name>-smooth_preview.png` out of `src/assets/foes/`. Options are in the script's
docstring; reach for them by symptom:

| Symptom when it plays                                | Fix                                                                                                                                             |
| ---------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| A frame is bigger or smaller than its neighbours     | `GUIDE=` (always on): each body is resized to the guide's body box                                                                              |
| The idle top swells and shrinks                      | `IDLE_BODY=0`: every idle body is idle 0, bobbed to the guide                                                                                   |
| Attack frames sprout extra puffs or a second outline | `ATTACK_BODY=<calm frames>` builds them from idle 0; `ATTACK_FACE=<i>` copies that frame's own face back; `GLOW=<i>` paints an orange underglow |
| A face or mouth is malformed                         | Re-roll that frame with a new seed                                                                                                              |
| Grey specks around the body                          | Already handled (background judged on a median-filtered copy)                                                                                   |

Re-rolling seeds rarely fixes sprouting puffs (two seeds failed on the cloud); building from idle 0
does. Then measure: overlay each built frame's silhouette on its guide frame (red = beyond the
guide, blue = short of it) and check that no frame stands out. Make a labelled frame sheet
(`frames.png`: idle then attack, "attack 3" over each cell). **Stop 3**: show it.

## Wisps: the route that made Prison Gloom

The flame, leaf, storm, surf and wind wisps have an original ChatGPT sheet in `art/foe-raw/` with about
three times the detail of the game sheet, so they skip step 1's painter and step 4's builder. The worked
example is `shade-wisp` (`art/foe-wip/shade-wisp-qwen/`: `prompt*.txt`, `notes.json`, `final/`; recipe in
`art/README.md`). The three stops still apply. One wisp at a time: the GPU renders one frame at a time.

1. **Guide:** `python scripts/art/comfy/wisp_guide.py <name> art/foe-wip/<name>-qwen/guide.png`, then look
   at every frame on grey. Scraps of white checkerboard and holes in white eyes or orbs get copied by
   Qwen, so fix them first. `clear_trapped` runs only for wisps with `clear_neutral_rows`, and its
   "glow" test is tuned to violet; another colour needs its own test (`DEBUG=1` lists the patches).
2. **Idle 0** alone, `CELL=512`, seed 7: this is the look. **Stop 1:** show it beside the old sprite.
3. **Every other frame without `REF`.** With idle 0 as `REF`, Qwen copied its pose into every frame.
   Render only idle 0, the attack row, and the hurt and death frames that are not repeats: frames that
   share a (row, column) in `SHEETS` (`process_generated_foes.py`) are the same picture, so copy them.
4. **The shared prompt beats the notes.** A frame that contradicts it needs its own prompt file:
   - shut eyes: replace the words about glowing eyes (`prompt-hurt0.txt`);
   - smoke-only death frames: a prompt with no creature in it, or Qwen draws the creature back in
     (`prompt-smoke.txt`);
   - a light trail: "a wide ragged burst of light, not a stick, rod or handle".
     Compare every frame with its guide frame. **Stop 2:** show the comparison.
5. **Build:** put the chosen frames in `<name>-qwen/final/` (idle-0, attack-_, hurt-0..3, death-_), then
   `$PY scripts/art/comfy/build_smooth_wisp.py <final dir> src/assets/foes/<name>-smooth.png <attack count> <death count>`.
   It sways idle 0 in code, because Qwen changes the tail between frames. `sway()` is shaped to the shade
   wisp (hair above y 390, tail below y 620 of 1024): check it fits, and keep the surf wisp's splash still.
   If a hurt or death frame is missing it prints DRAFT and fakes that row. **Stop 3:** show the sheet.
6. **Wire in** `FoeSprite.ts`: `cell: 320`, `feet: { x: 160, y: 288 }`, `detail: 4`, `smooth: true`, leave
   `scale` at the painted 3 (`detail` keeps small and boss foes their old size), and multiply
   `bodyHeight`, `shadow` and `front` by 4. Keep the frame counts and `impact`.
7. **A thrown orb** (only if the user wants it): remove the orb from the last attack frame with
   `prompt-throw-body.txt` (`CELL=1024`, the frame itself as the sheet) and save it as
   `final/throw-body.png`. The builder then adds three frames: the orb flying on, a burst, sparks. The
   cell becomes 400 with feet at (240, 368); set `reach` (how far away it stops), `impact` (the frame the
   orb arrives) and `attackMs` (0.85 s for 7 frames; 0.4 s looked too quick). The `ORB_*` numbers and the
   violet colours are the shade wisp's, and a row holds 8 frames, so a wisp that already has 8 attack
   frames has no room for three more without dropping some.

To show it in a fight, use `/?scene=battle&encounter=<id>&narration=off&autoAnswer=correct`. Screenshots are
too slow for the attack: record with Playwright's CDP `Page.startScreencast` and cut a GIF.

## 5. Wire in and check

1. In `src/scenes/battle/FoeSprite.ts`, point the sheet at `<name>-smooth.png` with `cell: 256`,
   `feet: { x: 128, y: 240 }`, `scale: 1.5`, `smooth: true`, and **double** every native size
   (`bodyHeight`, `shadow`, `front`). The old PNG stays, so switching back is one line.
2. Gallery: `/?scene=foes&encounter=<id>`. Call `mcp__ccd_view__show_pane` with `preview` first: a
   hidden pane does not animate. Click Idle, Move, Attack, Hurt, Death and watch each.
3. Battle: `/?scene=battle&encounter=<id>&narration=off`, checking the HP bar and shadow sit right.
4. `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`.
5. Add an `art/README.md` entry: prompt, notes, seeds, builder options, **AI-drafted, needs human
   review**. Tell the user it is an AI draft.

Done when the user has seen every row play in the gallery and all checks are green.
