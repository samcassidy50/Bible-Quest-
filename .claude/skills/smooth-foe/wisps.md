# Wisps: the route that made Prison Gloom

The flame, leaf, storm, surf and wind wisps have an original ChatGPT sheet in `art/foe-raw/` with about
three times the detail of the game sheet, so they skip step 1's painter and step 4's builder. The worked
example is `shade-wisp` (`art/foe-wip/shade-wisp-qwen/`: `prompt*.txt`, `notes.json`, `final/`; recipe in
`art/README.md`). The user approves once, at the end ([SKILL.md](SKILL.md) step 5).
Render one wisp at a time: the GPU renders one frame at a time.

1. **Guide:** `python scripts/art/comfy/wisp_guide.py <name> art/foe-wip/<name>-qwen/guide.png`, then look
   at every frame on grey. Scraps of white checkerboard and holes in white eyes or orbs get copied by
   Qwen, so fix them first. `clear_trapped` runs only for wisps with `clear_neutral_rows`, and its
   "glow" test is tuned to violet; another colour needs its own test (`DEBUG=1` lists the patches).
2. **Idle 0** alone, `CELL=512`, seed 7: this is the look. Check it beside the old sprite.
3. **Every other frame without `REF`.** With idle 0 as `REF`, Qwen copied its pose into every frame.
   Render only idle 0, the attack row, and the hurt and death frames that are not repeats: frames that
   share a (row, column) in `SHEETS` (`process_generated_foes.py`) are the same picture, so copy them.
4. **The shared prompt beats the notes.** A frame that contradicts it needs its own prompt file:
   - shut eyes: replace the words about glowing eyes (`prompt-hurt0.txt`);
   - smoke-only death frames: a prompt with no creature in it, or Qwen draws the creature back in
     (`prompt-smoke.txt`);
   - a light trail: "a wide ragged burst of light, not a stick, rod or handle".

   Compare every frame with its guide frame, and redo any that differ.

5. **Build:** put the chosen frames in `<name>-qwen/final/` (idle-0, `attack-*`, `hurt-0..3`, `death-*`), then
   `$PY scripts/art/comfy/build_smooth_wisp.py <final dir> src/assets/foes/<name>-smooth.png <attack count> <death count>`.
   It sways idle 0 in code, because Qwen changes the tail between frames. `sway()` is shaped to the shade
   wisp (hair above y 390, tail below y 620 of 1024): check it fits, and keep the surf wisp's splash still.
   If a hurt or death frame is missing it prints DRAFT and fakes that row. Look at every frame of the sheet.
6. **Wire in** `FoeSprite.ts`: `cell: 320`, `feet: { x: 160, y: 288 }`, `detail: 4`, leave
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
