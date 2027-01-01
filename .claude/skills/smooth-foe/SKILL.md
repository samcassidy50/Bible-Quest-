---
name: smooth-foe
description: Redraws a painted Bible Quest foe in the smooth hand-painted style with local Qwen-Image-Edit (ComfyUI) and builds it into a smooth 256px game sheet. Use when the user asks for a smooth or painted foe, to redraw a foe with Qwen, or to fix a smooth foe whose frames grow, sprout extra puffs or drift.
---

# Smooth foe (Qwen redraw)

The route that made the smooth `thunder-cloud`: a painted guide sheet, every frame redrawn by
Qwen-Image-Edit-2511 with a per-frame instruction, then a builder that cuts the frames out, holds
them to the guide's size and writes a smooth sheet. Model output drifts from frame to frame; most of
this skill is about pinning it down.

For the flame, leaf, storm, surf and wind wisps, follow [wisps.md](wisps.md) instead of steps 1–4.

The user approves once: the **finished foe, moving in the gallery** (step 5), about three foes at a
time. Until then, check every step yourself and fix what is wrong without asking.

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
guide Qwen reads (`CELL=512`); the 1× guide in `art/foe-guides/<name>.png` is what the builder
fits to. A foe with no painter goes through the `/new-foe` skill's paint step first.

For a foe listed in `FOES` in `scripts/art/comfy/smooth_redraw.py`, that script does steps 1–4 (`guide`,
`render`, `build`; see its header).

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
   `CELL=512 python scripts/art/comfy/gen_qwen_edit.py art/foe-wip/painted-4x/<name>.png art/foe-wip/<name>-qwen 0 1 7 "$(cat art/foe-wip/<name>-qwen/prompt.txt)"`.
   Look at it beside its guide frame; it becomes the look every other frame copies.
2. Test two or three telling frames (a plain idle, a special idle, the impact frame) with
   `REF=<dir>/idle-0.png NOTES=<dir>/notes.json START=<i>`, appending "Draw it in the same style and
   colours as image 2." to the prompt. Fix what is wrong before rendering whole rows.
3. Render the rows in the background. Idle frames built by `IDLE_BODY` (step 4) need rendering only
   when they carry extras below the body (rain, a flicker); otherwise idle 0 alone is enough. Render
   hurt too when the guide's rows are real poses; the builder uses them when every frame
   of the row exists.
4. Build a comparison grid (guide row / old sheet / Qwen row per state) and inspect it at full
   size, since small views make a darker back layer look like a doubled body. Re-roll a bad frame
   with a new seed into a side folder (`seed23/`) and keep the old one.

### When the bodies will not match

If the guide has hard pixel blocks that Qwen copies, blur it first with
`$PY scripts/art/comfy/soften_guide.py <4x guide> <dir>/guide-soft.png`. If `REF` makes Qwen copy the
reference's pose, drop it. If the bodies still differ frame to frame, stop rendering rows: keep idle 0
as the only body, have Qwen edit just the face on it (`CELL=1024`, "change only the face, keep
everything else exactly the same") and draw the attack effect alone, then animate in code as
`scripts/art/comfy/build_smooth_squall.py` does. Check that effects start at the mouth and that no
frame touches the edge of its cell (the end would be cut off).

## 4. Build

`GUIDE=art/foe-guides/<name>.png IDLE_BODY=0 $PY scripts/art/comfy/build_smooth_foe.py art/foe-wip/<name>-qwen src/assets/foes/<name>-smooth.png`,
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
(`frames.png`: idle then attack, "attack 3" over each cell) and go over it frame by frame.

Last, name what the foe breaks into in `KINDS` in `scripts/art/burst_death.py` and run
`python scripts/art/burst_death.py <name>`: it writes the death every foe shares into the sheet's last
row, from hurt frame 2. Run it again after every rebuild. Never render a death with Qwen.

## 5. Wire in and check

1. In `src/scenes/battle/FoeSprite.ts`, point the sheet at `<name>-smooth.png` with `cell: 256`,
   `feet: { x: 128, y: 240 }`, `scale: 1.5`, and **double** every native size
   (`bodyHeight`, `shadow`, `front`).
2. Gallery: `/?scene=foes&encounter=<id>`. Call `mcp__ccd_view__show_pane` with `preview` first: a
   hidden pane does not animate. Click Idle, Move, Attack, Hurt, Death and watch each.
3. Battle: `/?scene=battle&encounter=<id>&narration=off`, checking the HP bar and shadow sit right.
4. `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`.
5. Add an `art/README.md` entry: prompt, notes, seeds, builder options, **AI-drafted, needs human
   review**. Set the foe's `status` to `'draft'` in `PAINTED_FOES` (`src/core/content/foeArt.ts`).
6. **The approval**: when about three foes are ready (or all that were asked for), show them to the user
   moving in the gallery, one link per foe, say they are AI drafts, and wait for their word on each. Redo
   what they turn down and show it again. Set an approved foe's `status` to `'approved'` and update its
   `art/README.md` entry.

Done when the user has approved every foe in the gallery and all checks are green.
