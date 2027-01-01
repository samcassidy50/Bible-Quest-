# Art sources and recipes

The game's art is smooth and hand-painted. Pixel art is kept only here, under `art/`, as the guides
that smooth art was (and can again be) redrawn from: `foe-guides/`, `backdrop-guides/`, `hero-guides/`,
`icons-painted/guides/` and `map-pixel/`. The game loads none of it.

# Hero art

`hero-raw/` holds the hero strips as drafted in ChatGPT: one animation per image, frames left to
right, facing right, on a flat magenta (#FF00FF) background. They are AI-drafted source art;
the game only uses the processed sheet.

| File                 | Frames                                                                                                              |
| -------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `idle.webp`          | `idle_0`–`idle_3` (breathing loop)                                                                                  |
| `run.webp`           | `run_0`–`run_7`                                                                                                     |
| `slash.webp`         | `slash_0`–`slash_5` (ready, anticipation, swing, impact, follow-through, recovery)                                  |
| `slash-powered.webp` | `power_0`–`power_5` (crouch, leap, overhead, strike…)                                                               |
| `poses.webp`         | (unused idle), `walk`, `thrust`, (old hurt and victory poses, unused)                                               |
| `victory.webp`       | `win_0`–`win_4` (relief, crouch, jump, land, pose; puff and landing lines erased)                                   |
| `block.webp`         | `block_0`–`block_3` (brace, guard, take the hit, recover; impact marks erased)                                      |
| `cast.webp`          | `cast_0`–`cast_4` (ready, bow, raise, power hop, point forward)                                                     |
| `down.webp`          | `down_0`–`down_4` (stagger, sway, kneel, slump, rest)                                                               |
| `hurt.webp`          | `hurt_0`–`hurt_2` (flinch, recoil, shake it off)                                                                    |
| `sling.webp`         | `sling_0`–`sling_5` (aim, two whirl poses, release, follow-through, recover); the sling and stone are drawn in code |

## Adding or replacing a strip

1. Save the image here and add or edit its entry in `STRIPS` in `scripts/art/process_hero.py`
   (frame names in order, and `rel_scale`: the hero's size in that image relative to `idle.webp`).
2. Run `python scripts/art/process_hero.py --preview` (needs Pillow) and check
   `art/hero-preview.png`: every frame should be the same size with its feet on the line.
   It writes the sheet the game draws, `src/assets/hero/hero-smooth.png` (the strips' own shading
   at 3× native size), and a small guide with the same layout, `art/hero-guides/hero.png`,
   which the blade glow is painted on (below).
3. Use the new frames in `src/core/anim/heroClips.ts` and check them at `?scene=rig&clip=<name>`.

Tips for prompts: one animation per request, same chat, re-upload a reference sheet, and ask for
at least 40 px of empty magenta between frames so they never touch.

# Girl hero art

`hero-girl-raw/` holds the girl hero's strips (ChatGPT-drafted, same format as the boy's).
`python scripts/art/process_hero.py --hero girl --preview` builds `src/assets/hero/hero-girl-smooth.png`,
its guide `art/hero-guides/hero-girl.png` and `src/core/anim/heroGirlSheet.ts` with exactly the boy's frames in the boy's order, so every
clip plays on either hero. She has every strip the boy has; a strip she lacks can borrow her
other frames for a while (`GIRL_FALLBACKS` in the script) until it is added to `GIRL_STRIPS`.
Her `poses.png` has just two frames, `walk` and `thrust`.
Each strip's `rel_scale` there is her size relative to `idle.png` (check `art/hero-girl-preview.png`).
Her blade is plain grey steel: `--hero girl` reserves grey sword colours (`STEEL = 'grey'`, see
`is_steel`) where the boy's are blue-grey, so her blade never turns blue in the shared palette.
`girl-chatgpt-kit/` is what she was drawn from: a reference picture of her, the boy's strips as
pose guides, and the prompt for each strip in `PROMPTS.md`.

# Sword glow

After a right answer the hero's sword glows. The glow is a second sheet per hero
(`src/assets/hero/hero-blade.png`, `hero-girl-blade.png`) with exactly the hero sheet's cells,
drawn over the hero on the same frame with an additive blend, so the hero art itself is untouched.
`hero-blades.json` marks the blade in every frame as a rough `[hiltX, hiltY, tipX, tipY]` line in
cell pixels; `python scripts/art/paint_blade_glow.py --preview` snaps each line onto the blade,
paints the glow and writes the tips to `src/core/anim/heroBlade.ts` (sparks fly from them). Check
`hero-blade-preview.png` and `hero-girl-blade-preview.png`. Re-run it after `process_hero.py`, and
re-mark a frame in `hero-blades.json` if its glow lands off the blade.

# Angel art

`angel-raw/` holds the angel strips drafted in ChatGPT, in the same format as the hero strips
(frames left to right, facing right, flat magenta background). `python scripts/art/process_angel.py
--preview` cuts them into `src/assets/angel/angel-smooth.png` (her own
shading at 3× native size, like the heroes) and the generated
`src/scenes/angel/angelSheet.ts` (cell size, robe-hem origin, where the hands are, animation
ranges); never edit those by hand. Each frame is lined up on its robe hem, and the game adds the
hover bob. Check `art/angel-preview.png`: the red dot marks the hands, where the gift sits.

| File         | Frames                                     |
| ------------ | ------------------------------------------ |
| `hover.webp` | 6-frame wing-flap loop (`hover` animation) |

To add a strip (descend, present, depart…), save it here, add it to `STRIPS` in the script and
re-run it.

# Action icons

- Every icon (`src/assets/items/icons-smooth-<size>.webp`) is a smooth painting by local
  Qwen-Image-Edit, made by `scripts/art/comfy/paint_smooth_icons.py` from the 32 px guides in
  `art/icons-painted/guides/` to the paintings in `art/icons-painted/`. All icons on one sheet:
  `art/icons-smooth-preview.png`. They are the armor everywhere: the action buttons, the gift the
  angel presents, the armor page after it, the Character sheet and the Equipment screen.
- Four guides began as **third-party art** by Idylwild, all **CC0** (no credit required). The rest,
  the Breastplate and Sandals included, are original.

  | Icon            | Source                                                                                   |
  | --------------- | ---------------------------------------------------------------------------------------- |
  | Attack          | `sword2`, Idylwilds Arsenal (https://opengameart.org/content/idylwilds-arsenal)          |
  | Sword of Spirit | `sword3`, Idylwilds Arsenal, recoloured (blue blade, gold hilt)                          |
  | Shield          | `wood_kite_shield`, Idylwild's Armory (https://opengameart.org/content/idylwilds-armory) |
  | Full Armor      | `platemail_helmet`, Idylwild's Armory                                                    |

# Foe art

Every foe the game shows is a smooth sheet in `src/assets/foes/`, redrawn by local Qwen-Image-Edit; never
edit one by hand. `?scene=foes` shows every passage's foes in the game.

## Where the guides came from

The guides in `art/foe-guides/` are the pixel sheets the smooth foes were redrawn from. Each kept its
character and poses, so their sources still need their licences and credits:

| Guides                                                                 | Source                                                                                                                         |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `slime-blue`, `slime-lava`                                             | **Third-party**, CraftPix: Free Slime Mobs Pixel Art Top-Down Sprite Pack (Slime2, Slime3)                                     |
| `thorn-plant`, `fire-spirit`                                           | **Third-party**, CraftPix: Free Fantasy Enemies Pixel Art Sprite Pack (Plent, Fire_Spirit)                                     |
| `hissling`, `gust`, `wave`, `grabsack`, `pecking-crow`, `empty-basket` | Original, painted by `scripts/art/paint_foes.py`, then restyled by local SDXL (**AI-drafted**)                                 |
| `viper`, `deluge`, `whirlwind`                                         | Original, restyled by local SDXL from the painted `serpent`, `flood-surge` and `tempest` (**AI-drafted**)                      |
| `grain-scarab`, `rock-rhino`, `stone-golem`                            | Original, drawn by local SDXL (**AI-drafted**), with the motion built in code                                                  |
| `famine-cow`                                                           | Original, posed by a rig in code and painted by local SDXL (**AI-drafted**)                                                    |
| the six wisps (`art/foe-raw/`, not `foe-guides/`)                      | Original characters, generated by Sam in ChatGPT (**AI-drafted**); `wisp_guide.py` cuts their guides from the raw 8×4 pictures |

- CraftPix packs (https://craftpix.net) are under the CraftPix file licence
  (https://craftpix.net/file-licenses/). They are not kept here; `python scripts/art/process_foes.py --help`
  shows how to rebuild the guides from the unzipped packs.
- SDXL used the `pixel-art-xl` LoRA by nerijs (CreativeML OpenRAIL-M). Its scripts and recipes are in git
  history, before 2027-01-01.
- `python scripts/art/paint_foes.py <name…> --preview` (engine in `scripts/art/foe_engine.py`) paints a
  guide: 128px cells, 8 wide, rows idle, attack, hurt and death (8, 8, 4 and 8 frames), facing left, the
  ground line 8px above the bottom of the cell. It would undo the restyling of the guides above, so
  name only the foe you are working on.

## Heavy attacks

- `thunder-cloud-heavy` (`src/assets/foes/thunder-cloud-heavy.webp`, 2026-12-28) is the thunder
  cloud's charging turn and heavy attack, **AI-drafted, approved 2026-12-28**. Recipe:
  1. `art/foe-wip/thunder-cloud-heavy/body.png` is `storm-cloud-qwen/idle-0.png` with the rain and
     background noise removed (largest shape kept, laid on flat grey 180,179,182).
  2. `CELL=1024 gen_qwen_edit.py body.png <dir>/charge 0 1 7 "$(cat prompt-charge.txt)"`, and the same
     for `roar`: Qwen changes the face and leaves the body as it was.
  3. `build_heavy_cloud.py <dir> src/assets/foes/thunder-cloud-heavy.webp` (ComfyUI's Python) lays both
     faces on the one body and animates the swelling, the inner light and the crawling lightning.
     The giant bolt, dark sky and ground rings are drawn by the game (`src/scenes/fx/heavyFx.ts`).
- The other `<foe>-heavy.webp` sheets (rock-rhino, grain-scarab, wave, deluge, viper, fire-spirit,
  shade-wisp, surf-wisp, slime-lava, whirlwind, storm-wisp, squall, gust, wind-wisp; 2026-12-28) are
  **AI-drafted, approved 2026-12-28**. `scripts/art/comfy/heavy_poses.py render` has local
  Qwen-Image-Edit redraw two to four of each foe's own frames as key poses (prompts in the script)
  into `art/foe-wip/<foe>-heavy/`, then its charging pose once more with a pained face (`hurt.png`,
  for the thunder cloud too); `build_heavy.py` cuts them out, matches their size to the ordinary
  sheet, and adds the swelling, glow and sparks.

## Smooth foes with their own recipe

- `squall` (`src/assets/foes/squall-smooth.png`, 2026-12-22) is a **smooth redraw of the painted
  squall, AI-drafted, needs human review**. Qwen redrew the body differently in every frame, so only
  one body is used and code moves it. Work files are in `art/foe-wip/squall-qwen/`. Recipe:
  1. `python scripts/art/paint_foes.py squall --scale 4 --out art/foe-wip/painted-4x`, then
     `scripts/art/comfy/soften_guide.py` (ComfyUI's Python) blurs the pixel blocks into
     `guide-soft.png`; without that, Qwen copies the stair-steps.
  2. `gen_qwen_edit.py` (`CELL=512`, seed 7, `prompt.txt` + `notes.json`, no `REF`: with one, every
     frame copied the reference's pose) for idle 0. The wording added to `prompt.txt` later
     ("exactly three wisps…") was not in the idle 0 render.
  3. Three edits, seed 7, into `parts/`: `face-hurt` and `face-blow` from idle 0 (`CELL=1024`,
     "Change only the face/mouth… keep everything else exactly the same"), and `wind` from the gust
     alone (`wind-guide.png`). `face-blow` is unused: it drew smoke, so the mouth is drawn in code.
  4. `scripts/art/comfy/build_smooth_squall.py art/foe-wip/squall-qwen src/assets/foes/squall-smooth.png`
     builds every row and warns if a frame touches the edge of its cell.

- `chain-snarl` (Unfair Chains, gen-126) is a **new smooth foe (AI-drafted, needs human review)**: a
  brass padlock with a keyhole mouth on a heap of prison chain, which whips an open cuff over its
  head at the hero. Qwen drew the chain differently in every frame, so each part is redrawn once and
  posed in code. Recipe:
  1. `python scripts/art/paint_foes.py chain-snarl --preview --out art/foe-wip/painted` paints the
     guide (`snarl_frame`; a 192px cell, for the whip).
  2. `python scripts/art/comfy/snarl_parts_guide.py art/foe-wip/chain-snarl-qwen/parts-guide.png`
     paints its parts one by one: three lock faces, the heap, the links and the cuff.
  3. `gen_qwen_edit.py` with `CELL=400`, row 0, `prompt.txt` and `notes.json` from
     `art/foe-wip/chain-snarl-qwen/`, seed 7, into its `parts/`; the wincing lock takes the idle lock
     as `REF`. The roaring lock is seed 23 from `parts-guide-soft.png` (`CELL=800`, blurred guide,
     same `REF`), and only its face is used.
  4. `$PY scripts/art/comfy/build_smooth_snarl.py art/foe-wip/chain-snarl-qwen <out.png>` runs the
     painter's poses with the redrawn parts. Copy the sheet to `src/assets/foes/chain-snarl.png`.
     To change the motion, edit `snarl_frame` and run only this step.

  `reach` in `FoeSprite.ts` is how far its whip lands, so it stops to attack at a distance.

- `shade-wisp` (Prison Gloom, gen-126, and 16 more foes) is now a **smooth foe (AI-drafted, needs
  human review)**, redrawn by Qwen-Image-Edit from its original ChatGPT sheet in `art/foe-raw/`
  (about 3.5 times the detail of the 128px pixel sheet it replaced). Recipe:
  1. `python scripts/art/comfy/wisp_guide.py shade-wisp art/foe-wip/shade-wisp-qwen/guide.png` cuts
     and softens the guide (it works for the other wisps too).
  2. `gen_qwen_edit.py` with `CELL=512`, `prompt.txt` and `notes.json` from
     `art/foe-wip/shade-wisp-qwen/`, seed 7 and **no `REF`**: with a reference every frame copied its
     pose. The frames used are in `final/`. Hurt 0 uses `prompt-hurt0.txt` (shut eyes) and
     death 3–5 `prompt-smoke.txt` (smoke only), both without notes; hurt 3 repeats hurt 1, and
     death 0 repeats hurt 2.
  3. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/shade-wisp-qwen/final src/assets/foes/shade-wisp-smooth.png 4 6`
     builds the sheet. The idle is idle 0 swayed in code, because Qwen changed the tail between frames.
     `final/throw-body.png` (attack 3 with its orb removed: `prompt-throw-body.txt`, `CELL=1024`) adds
     three attack frames, whose flying orb, burst and sparks are drawn in code.

- `flame-wisp` (Restless Spark, gen-006) is now a **smooth foe (AI-drafted, needs human review)**,
  redrawn the same way as the shade wisp. Its work is in `art/foe-wip/flame-wisp-qwen/`:
  1. `wisp_guide.py flame-wisp …/guide.png` (it clears every white pixel for this wisp: trapped
     checkerboard).
  2. `gen_qwen_edit.py`, seed 7, no `REF`: idle 0 with `prompt.txt`, hurt with `prompt-hurt.txt`,
     death 2–3 with `prompt-smoke-body.txt`, death 4–5 with `prompt-smoke.txt`, all with `notes.json`
     (`render.sh`). Death 0–1 repeat hurt 2–3.
  3. The attack is new: it crouches, floats up and fires a beam. Its poses have no guide art; Qwen
     re-posed idle 0 (`CELL=1024`, seed 7) with `dive/crouch.txt`, `dive/rise.txt` (from an earlier
     dive attack) and `beam/cast.txt`.
  4. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/flame-wisp-qwen/final src/assets/foes/flame-wisp-smooth.png 3 6`.
     `final/flames.json` makes the flames ripple in the rising and casting poses. The float and the
     beam itself are code (`Fighter.foeBeam`).

- `leaf-wisp` (Thistle Brute, gen-011) is now a **smooth foe (AI-drafted, needs human review)**,
  redrawn the same way. Its work is in `art/foe-wip/leaf-wisp-qwen/`:
  1. `wisp_guide.py leaf-wisp …/guide.png`, then `gen_qwen_edit.py` with `CELL=512`, no `REF`
     (`render.sh`, then the re-rolls in `render-fix.sh`; idle 0 is seed 7 with `prompt.txt`).
     `match_blobs.py` erased the extra leaves Qwen drew in death 5, from `try1/death-5.png`.
  2. `prompt-throw-body.txt` (`CELL=1024` on `attack-3.png`) redraws attack 3 without its comet, into
     `throw/idle-0.png`.
  3. `$PY …/green_arms.py` turns the brown twigs green in every chosen frame, into `final/`; then
     `$PY …/fly_comet.py` makes attack 3 and 4: the comet leaving the hand, and farther out.
  4. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/leaf-wisp-qwen/final src/assets/foes/leaf-wisp-smooth.png 5 6`.

- `storm-wisp` (Thunderhead, gen-021) is now a **smooth foe (AI-drafted, needs human review)**,
  redrawn the same way. Its work is in `art/foe-wip/storm-wisp-qwen/`:
  1. `wisp_guide.py storm-wisp …/guide.png`, then `gen_qwen_edit.py`, seed 7, no `REF` (`render.sh`,
     then the re-rolls in `render-fix.sh`; idle 0 is `prompt.txt`). Naming lightning in the prompt
     made Qwen add cartoon bolt icons, so some frames use prompts that never say it.
  2. `$PY …/flicker.py` makes eight idle frames with flickering lightning into `final/`, cutting the
     bolts from idle 0 and taking the cloud behind them from `nobolt/idle-0.png`.
  3. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/storm-wisp-qwen/final src/assets/foes/storm-wisp-smooth.png 8 6`
     (it sways those eight).

- `surf-wisp` (Churning Wave and Rolling Surf, gen-002) is now a **smooth foe (AI-drafted, needs
  human review)**, redrawn the same way. Its work is in `art/foe-wip/surf-wisp-qwen/`:
  1. `wisp_guide.py surf-wisp …/guide.png`, then `gen_qwen_edit.py`, seed 7 (`render.sh`, then the
     re-rolls in `render-fix.sh`; idle 0 is `prompt.txt`). Death 0 and 1 repeat hurt 2 and 3.
     `match_blobs.py` (in `leaf-wisp-qwen/`) erased extra drops from death 2 and 3.
  2. Attack 6, where the ball leaves the wisp, is put together by `free_ball.py`: attack 7's body
     and the ball from `free/idle-0.png`, on a wider frame.
  3. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/surf-wisp-qwen/final src/assets/foes/surf-wisp-smooth.png 8 6`.
     `final/still-base.json` keeps the splash on the ground while it ripples and floats the loose
     drops.
- `wind-wisp` (Formless Swirl, gen-004) is now a **smooth foe (AI-drafted, needs human review)**,
  redrawn the same way, the last of the wisps. Its work is in `art/foe-wip/wind-wisp-qwen/`:
  1. `wisp_guide.py wind-wisp …/guide.png` (its `clear_checker` removes the untinted checkerboard
     scraps and patches the ones inside attack 5's slash), then `gen_qwen_edit.py`, seed 7, no `REF`
     (`render.sh`, then `render-fix.sh` for frames that gained a swoosh, shadows or clouds).
  2. `render-mouth.sh` edited single frames to lose fangs and shadows. It drew smiles on attacks 1,
     6 and 8, so `fix_faces.py` flips those mouths into frowns and paints out the last shadows.
     `final/death-6.png` has its noisy background flattened.
  3. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/wind-wisp-qwen/final src/assets/foes/wind-wisp-smooth.png 8 8`.

## Foe work images are not in git

The images in `art/foe-wip/` (guides, trials, single frames) come to hundreds of MB, so git ignores new
ones: only their prompts, notes and scripts are tracked. The game does not need them, but rebuilding a
smooth foe from its drawn frames does, so back that folder up yourself.

## Smooth redraws of the other foes (2026-12-24)

`viper`, `hissling`, `deluge`, `wave`, `whirlwind`, `gust`, `grabsack`, `rock-rhino`, `grain-scarab`,
`famine-cow`, `pecking-crow`, `empty-basket`, `slime-blue`, `slime-lava`, `thorn-plant` and `fire-spirit`
are now **smooth foes (AI-drafted, approved 2026-12-25)**: `src/assets/foes/<name>-smooth.png`, redrawn by
Qwen-Image-Edit from their guides, so each keeps its character and poses. `stone-golem` (not assigned to a
fight yet) followed on 2027-01-01 (idle 0 and attack 1–6, no notes; the rest built from those). **It needs
human review.**

`scripts/art/comfy/smooth_redraw.py` does all of it (`guide`, `render`, `build`; its `FOES` table holds
each foe's description and which frames are redrawn). The guide is the pixel sheet in `art/foe-guides/` upscaled and blurred;
Qwen draws the look and the telling frames (seed 7, no `REF`; `famine-cow`'s colours are matched to its idle
frame);
code makes the idle motion, hurt flash and most deaths, and strips any ground shadow Qwen painted. Work
files, `prompt.txt` and `notes.json` are in `art/foe-wip/<name>-qwen/`. Sheets are 2 pixels per painted
pixel, to keep the memory of loading every sheet at boot down.

`rock-rhino` and `grain-scarab` charge head down: their attack rows are not redrawn but posed in code
from `idle-0.png` (`charge_poses.py`: the neck bends, each leg turns about its joint; re-measure its
outlines if that frame is drawn again), and the game runs them at the hero (`charge` in `FoeSprite.ts`).
The run is six steps: attack frames 3 and 4, then the four spare cells at the end of the hurt row. Their
heavy sheets are posed by the same code from one lit-up drawing (`glow.png`), with the run in a fourth
row. The bent necks, the runs and the redrawn glow (2027-01-01) **need human review**.

`slime-lava` is the exception (2026-12-25): frames drawn one by one changed its shape and face, so
`scripts/art/comfy/build_slime_lava.py` (run by `smooth_redraw.py build slime-lava`) animates one drawn
body in code, with the flames from two idle frames and the lava pillars cut from `attack-4.png`.

# UI art

- `src/assets/ui/` (the gold-rimmed frame of every card and menu, the stars and the hint arrow) is
  original art, painted in code by `python scripts/art/paint_ui.py`. Buttons are drawn by the game
  in the same style (`src/scenes/ui/pixelUi.ts`).

# Blessing art

- `src/assets/items/runes-smooth-<size>.webp` (the blessing gems and the Forge's recipe scrolls) is
  original art, painted in code by `python scripts/art/paint_runes.py --preview` (preview in
  `art/runes-preview.png`): one cluster of crystals per item, ruby columns (sword), sapphire blocks
  (shield), rounded emeralds (breastplate) and topaz shards (sandals), and a scroll with a wax seal
  in each colour. Drawn by `src/scenes/runeIcon.ts`, which adds each blessing's white mark on a small
  badge in code.

# Backdrop art

Each passage has a smooth picture: paintings, their sky marks and `scenes.json` in
`art/scenes-painted/`, made with local Qwen-Image-Edit by `scripts/art/comfy/paint_scenes.py`. Drafts
until a human approves them.

They are repainted from the pixel environments in `art/backdrop-guides/`, which
`python scripts/art/paint_backdrops.py` paints (`--preview` writes to `art/backdrop-previews/`) and the
game does not load. The Backgrounds section of `CLAUDE.md` lists them. No people are painted in
them, and never Jesus.

## Foe voice clips (CC0)

`src/assets/sfx/foes/` holds recorded slime sounds from the CC0 packs "80 CC0 creature SFX" and
"80 CC0 creature SFX #2" by rubberduck (opengameart.org): `slime-burble` = burble_01, `slime-idle` =
slime_01 (both idle), `slime-attack` = monster_11. Candidates for other foes are auditioned in
`art/sfx-candidates/index.html`.
