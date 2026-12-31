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
2. Run `python3 scripts/art/process_hero.py --preview` (needs Pillow) and check
   `art/hero-preview.png`: every frame should be the same size with its feet on the line.
   It writes the sheet the game draws, `src/assets/hero/hero-smooth.png` (the strips' own shading
   at 3× native size), and the pixel sheet `hero.png` with the same layout at native size, which
   the blade glow is painted on (below) and `?heroArt=pixel` shows for comparison.
   `art/hero-compare-idle.png` and `hero-compare-glow.png` show the two side by side in battle.
3. Use the new frames in `src/core/anim/heroClips.ts` and check them at `?scene=rig&clip=<name>`.

Tips for prompts: one animation per request, same chat, re-upload a reference sheet, and ask for
at least 40 px of empty magenta between frames so they never touch.

# Girl hero art

`hero-girl-raw/` holds the girl hero's strips (ChatGPT-drafted, same format as the boy's).
`python3 scripts/art/process_hero.py --hero girl --preview` builds `src/assets/hero/hero-girl.png`
and `src/core/anim/heroGirlSheet.ts` with exactly the boy's frames in the boy's order, so every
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
cell pixels; `python3 scripts/art/paint_blade_glow.py --preview` snaps each line onto the blade,
paints the glow and writes the tips to `src/core/anim/heroBlade.ts` (sparks fly from them). Check
`hero-blade-preview.png` and `hero-girl-blade-preview.png`. Re-run it after `process_hero.py`, and
re-mark a frame in `hero-blades.json` if its glow lands off the blade.

# Angel art

`angel-raw/` holds the angel strips drafted in ChatGPT, in the same format as the hero strips
(frames left to right, facing right, flat magenta background). `python3 scripts/art/process_angel.py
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

- The game shows **smooth painted icons** (`src/assets/items/icons-smooth-<size>.webp`): every icon
  below redrawn by local Qwen-Image-Edit with `scripts/art/comfy/paint_smooth_icons.py`, from the
  pixel icons in `art/icons-painted/guides/` to the paintings in `art/icons-painted/`. All icons on
  one sheet: `art/icons-smooth-preview.png`. The pixel sheets described next are where they came
  from and are no longer loaded.

- `src/assets/items/icons32.png` holds 32x32 **third-party art** by Idylwild, all **CC0** (no credit
  required), built by `python3 scripts/art/build_icons32.py <armory dir> <arsenal dir>`:

  | Icon            | Source                                                                                   |
  | --------------- | ---------------------------------------------------------------------------------------- |
  | Attack          | `sword2`, Idylwilds Arsenal (https://opengameart.org/content/idylwilds-arsenal)          |
  | Sword of Spirit | `sword3`, Idylwilds Arsenal, recoloured by the script (blue blade, gold hilt)            |
  | Shield          | `wood_kite_shield`, Idylwild's Armory (https://opengameart.org/content/idylwilds-armory) |
  | Breastplate     | `breastplate`, Idylwild's Armory (cell no longer shown, see below)                       |
  | Sandals         | `cloth_shoes`, Idylwild's Armory (cell no longer shown, see below)                       |
  | Full Armor      | `platemail_helmet`, Idylwild's Armory                                                    |

- The Breastplate (steel, gold trim, red heart) and Sandals (winged, gold buckle) are **original**
  32 px art in the same look, painted by `python3 scripts/art/paint_armor32.py [--preview]` into
  `src/assets/items/armor32.png` (preview beside the Idylwild icons in `art/armor32-preview.png`).
  Never edit the PNG by hand.
- These icons are the armor everywhere: the action buttons, the gift the angel presents,
  the armor page after it, the Character sheet and the Equipment screen.
- The energy bolt and the foes' next-move icons were painted by `paint_icons.py` into `icons.png`
  (20 px).

# Foe art

- These sheets in `src/assets/foes/` are **third-party art** from CraftPix free packs
  (https://craftpix.net), under the CraftPix file licence (https://craftpix.net/file-licenses/):

  | Sheet                        | Pack                                           | Character          |
  | ---------------------------- | ---------------------------------------------- | ------------------ |
  | `slime-blue`, `slime-lava`   | Free Slime Mobs Pixel Art Top-Down Sprite Pack | Slime2, Slime3     |
  | `thorn-plant`, `fire-spirit` | Free Fantasy Enemies Pixel Art Sprite Pack     | Plent, Fire_Spirit |

- These sheets in `src/assets/foes/` are **third-party art** from Admurin's "Enemy Galore I"
  (https://opengameart.org/content/enemy-galore-i), under **CC-BY 4.0** — the credits screen must
  name _Admurin_:

  | Sheet          | Character    |
  | -------------- | ------------ |
  | `night-bat`    | Bat          |
  | `spiked-slime` | Spiked Slime |

  This pack draws each state in its own file, as a strip that wraps onto further rows, so
  `process_foes.py` reads it in reading order and drops the blank padding cells. Its characters
  are small (11–23 px tall), so they are drawn at a larger pixel scale than the hero and suit
  minions rather than bosses.

  The packs themselves are not kept here; `python3 scripts/art/process_foes.py --help` shows how
  to rebuild the sheets from the unzipped packs. A foe uses one by setting `"sprite"` in its
  encounter JSON. Sizes and frame counts live in `src/scenes/battle/FoeSprite.ts`.

- These sheets are **original**, painted pixel by pixel by
  `python3 scripts/art/paint_foes.py [name…] --preview` (engine in `scripts/art/foe_engine.py`,
  previews in `art/foe-previews/`):

  | Sheet      | Passage               | Foe         |
  | ---------- | --------------------- | ----------- |
  | `hissling` | Gen 3:1–6 (gen-005)   | Hissling    |
  | `gust`     | Gen 6:13–14 (gen-008) | Gust        |
  | `wave`     | Gen 7:11–12 (gen-009) | Rising Wave |
  | `squall`   | Gen 9:12–13 (gen-010) | Squall      |

  Each is a grid of 128px cells, 8 wide, with rows idle, attack, hurt and death (8, 8, 4 and 8
  frames), facing left, the ground line 8px above the bottom of the cell. Shapes are lit round
  primitives quantised to short colour ramps, so change the painter and re-run it rather than
  editing a PNG. `?scene=foes` shows every passage's foes in the game; `art/foe-gallery.jpg` is a
  picture of all of them.

- `wind-wisp` (Formless Swirl, gen-004), `flame-wisp` (Restless Spark, gen-006), `storm-wisp` (Thunderhead, gen-021), `leaf-wisp` (Thistle Brute, gen-011), `shade-wisp` (Shade of the Deep, gen-001; Lingering Dark, gen-003) and `surf-wisp` (Churning Wave, gen-002) are **AI-drafted** (generated by Sam in ChatGPT, original
  characters): the raw 8×4 pictures are in `art/foe-raw/` (rows idle, run, attack, death; the run
  row is unused, and hurt reuses the first death frames; the flame wisp's last row is 4 hurt then
  the burst, so it has a 6-frame death). Rebuild with
  `python3 scripts/art/process_generated_foes.py [name…] --preview`, which keys out the
  generator's fake checkerboard, shrinks each frame to native pixels and writes the same 128px
  painted layout as above. Never edit the PNG in `src/assets/foes/` by hand.

- `viper` (False Tongue, gen-126), `thunder-cloud` (Night Worry, gen-127), `deluge` (The
  Deluge, gen-023) and `whirlwind` (Troubled Mind, gen-130) are **AI-drafted** restyles of the
  painted `serpent`, `storm-cloud`, `flood-surge` and `tempest` (those sheets are since removed; git history has them): their own idle and attack frames
  re-rendered in Stable Diffusion XL (img2img, strength 0.5, seed 7, `pixel-art-xl` LoRA by nerijs,
  CreativeML OpenRAIL-M) through a local ComfyUI. `scripts/art/comfy/gen_i2i.py <game sheet>
<comfy input dir> <prefix> <row> 8 0.5 7 "<prompt>"` generates 8 frames of a row (paths and
  server address assume the author's ComfyUI install); run it for row 0 (idle) and row 1
  (attack). `scripts/art/comfy/build_foe.py <out.png> <game sheet> <idle prefix> <attack prefix>`
  keys out the background with the original's silhouette as a guide, snaps every frame to one
  shared palette (plus a small accent palette for eyes and lightning) and writes the 128px sheet;
  its hurt and death rows are built in code from the first idle frame (white flash, then a
  dissolve) because the originals' death rows are smoke or scattering puffs. `gen_i2i.py` also
  reads `EXTRA_NEG` (more "avoid" terms), and `build_foe.py` with `KEEP_EYES=1` copies the
  original's yellow eye pixels onto every frame (only for sprites without yellow lightning). The
  deluge uses strength 0.58 and `KEEP_EYES=1` (generated eyes came out round or scary); the viper
  and cloud use 0.5; the whirlwind uses 0.42, because higher strengths made its cloud lumpy and its
  face inconsistent. Same layout as
  the painted foes. Needs human review.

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
     The painted `squall.png` stays; to switch back, restore its import and its native sizes in
     `FoeSprite.ts`.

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
  (about 3.5 times the detail of the game's 128px sheet). Recipe:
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
     The pixel `shade-wisp.png` stays; to switch back, restore its import and entry in `FoeSprite.ts`.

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
     beam itself are code (`Fighter.foeBeam`). The pixel `flame-wisp.png` stays.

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
     The pixel `leaf-wisp.png` stays.

- `storm-wisp` (Thunderhead, gen-021) is now a **smooth foe (AI-drafted, needs human review)**,
  redrawn the same way. Its work is in `art/foe-wip/storm-wisp-qwen/`:
  1. `wisp_guide.py storm-wisp …/guide.png`, then `gen_qwen_edit.py`, seed 7, no `REF` (`render.sh`,
     then the re-rolls in `render-fix.sh`; idle 0 is `prompt.txt`). Naming lightning in the prompt
     made Qwen add cartoon bolt icons, so some frames use prompts that never say it.
  2. `$PY …/flicker.py` makes eight idle frames with flickering lightning into `final/`, cutting the
     bolts from idle 0 and taking the cloud behind them from `nobolt/idle-0.png`.
  3. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/storm-wisp-qwen/final src/assets/foes/storm-wisp-smooth.png 8 6`
     (it sways those eight). The pixel `storm-wisp.png` stays.

- `surf-wisp` (Churning Wave and Rolling Surf, gen-002) is now a **smooth foe (AI-drafted, needs
  human review)**, redrawn the same way. Its work is in `art/foe-wip/surf-wisp-qwen/`:
  1. `wisp_guide.py surf-wisp …/guide.png`, then `gen_qwen_edit.py`, seed 7 (`render.sh`, then the
     re-rolls in `render-fix.sh`; idle 0 is `prompt.txt`). Death 0 and 1 repeat hurt 2 and 3.
     `match_blobs.py` (in `leaf-wisp-qwen/`) erased extra drops from death 2 and 3.
  2. Attack 6, where the ball leaves the wisp, is put together by `free_ball.py`: attack 7's body
     and the ball from `free/idle-0.png`, on a wider frame.
  3. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/surf-wisp-qwen/final src/assets/foes/surf-wisp-smooth.png 8 6`.
     `final/still-base.json` keeps the splash on the ground while it ripples and floats the loose
     drops. The pixel `surf-wisp.png` stays.
- `wind-wisp` (Formless Swirl, gen-004) is now a **smooth foe (AI-drafted, needs human review)**,
  redrawn the same way, the last of the wisps. Its work is in `art/foe-wip/wind-wisp-qwen/`:
  1. `wisp_guide.py wind-wisp …/guide.png` (its `clear_checker` removes the untinted checkerboard
     scraps and patches the ones inside attack 5's slash), then `gen_qwen_edit.py`, seed 7, no `REF`
     (`render.sh`, then `render-fix.sh` for frames that gained a swoosh, shadows or clouds).
  2. `render-mouth.sh` edited single frames to lose fangs and shadows. It drew smiles on attacks 1,
     6 and 8, so `fix_faces.py` flips those mouths into frowns and paints out the last shadows.
     `final/death-6.png` has its noisy background flattened.
  3. `$PY scripts/art/comfy/build_smooth_wisp.py art/foe-wip/wind-wisp-qwen/final src/assets/foes/wind-wisp-smooth.png 8 8`.
     The pixel `wind-wisp.png` stays.

- `pecking-crow` (Pecking Flock, gen-129) and `empty-basket` (Empty Basket, gen-137) are **new foes,
  painted first, then redrawn by SDXL (AI-drafted, needs human review)**, built the same way as the
  thunder-cloud. They replace the body-plan rig versions (2026-12-21). A ragged black crow that
  rears back with a caw and dives beak-first, and a grumpy wicker basket that hops, flings its
  toothy lid wide and snaps it shut. Recipe:
  1. `python scripts/art/paint_foes.py pecking-crow empty-basket --preview --out art/foe-wip/painted`
     paints the guide sheets (`crow_frame`, `basket_frame`; previews `art/foe-previews/<name>.png`).
  2. `gen_i2i.py art/foe-wip/painted/<name>.png <comfy input dir> <prefix> <row> 8 <strength> 7
"<prompt>"` for rows 0 and 1 (`pixel-art-xl`, no ControlNet). Crow: strength 0.5, prefixes
     `cri5`/`cra5`, prompt "pixel art sprite of a ragged black crow monster flying, side view facing
     left, wings spread, sharp orange beak, scruffy feathers, glaring pale yellow eye, game enemy,
     clean outline, flat colors, plain grey background", `EXTRA_NEG=", front view, top-down, multiple
birds, perched, tree"`. Basket: strength 0.42 (0.5 dripped from the rim and darkened the wicker), prefixes `bki4`/`bkb4`, prompt "pixel art sprite of a
     living woven wicker basket monster with a lid, grumpy cartoon face with big eyes and a toothy
     mouth, little woven arms, side view facing left, game enemy, clean outline, flat colors, plain
     grey background", `EXTRA_NEG=", bread, fruit, flowers, picnic, front view, multiple baskets, legs"`.
  3. `build_foe.py src/assets/foes/<name>.png art/foe-wip/painted/<name>.png <idle> <attack>` with
     `KEEP_EYES=1 NO_SHADOW=1 PAINTED_ROWS=death` and `PAINTED_KEEP` = the smoke and spark colours
     (`6f6a8c,a9a6c4,dcdaf0,ffffff,4b4768,b8560c,ffab1c,ffe85a,fffde0`). `FACE_COLORS` lists the
     painter's face colours, copied exactly onto every frame: crow
     `c8b870,f2e6a0,fffbe0,e0a23a,b87a26,f6cc74,8a5a1a,4a0c26,8a1436` (eye and beak; SDXL turned the
     diving beak grey) with `FACE_DARK=35` and `ACCENT` = the same colours minus `fffbe0`; basket
     `d8ccb0,f4ecd6,fffaf0,c8bc9c,e6dcc0,2a1810,4a2a1a` (eyes, teeth, mouth) with `FACE_DARK=50` and
     `ACCENT=none` (its tan body would pass the built-in accent test). Hurt is built in code (white
     flash, knock-back); death is the painter's (the crow tumbles onto its back, the basket's lid
     pops off and it slumps), snapped to the sheet's palette. Same layout as the painted foes;
     listed in `PAINTED_FOES` (`src/core/content/rigFoe.ts`) so the gallery tags them DRAFT.
     Comparison with the rig versions: `art/foe-wip/compare-crow-basket-sdxl.png`.

- `grain-scarab` (Greedy Hoarder, gen-136) is a **brand-new AI-drafted creature**, not a restyle: a
  golden scarab beetle seen from the side, facing left. `scripts/art/comfy/gen_txt2img.py "<prompt>"
<seed> <prefix>` makes four candidates with SDXL and the `pixel-art-xl` LoRA (`EXTRA_NEG` adds
  avoid-terms). SDXL draws beetles from above and toads facing the camera unless the prompt asks
  for a strict side profile at ground level and the negative prompt rules out top-down and front
  views; even then only three of eight were side-on. The chosen one was enlarged and redrawn by
  `zoom_refine.py` (img2img, strength 0.42, seed 31) so it has native-pixel detail, then
  `EYES_YELLOW=1 build_from_scratch.py <image> <out.png>` keys out the background, turns the blue
  eye glint yellow, snaps it to one 28-colour palette and builds every row in code: a breathing
  idle, a crouch-lunge-slam attack, a white-flash knock-back hurt and a flatten-and-dissolve
  death. Same layout as the painted foes. Needs human review.

- `slime-lava` (Dust Wraith) is the CraftPix slime redrawn at 4x resolution, frame by frame, keeping its original animation: `scripts/art/comfy/upscale_sheet.py` runs each 64px frame through img2img (SDXL + pixel-art-xl, strength 0.4, one seed and prompt for every frame), keys out the grey and reduces to 256px cells. Shown at scale 1.5. AI-drafted; needs human review.

- `grabsack` (greed: Silver Greed gen-120, Greedy Grabber gen-026, Greedy Hoarder gen-136, Empty
  Basket gen-137, Tight Grip gen-139, Gleaming Trap gen-145, Stingy Grip gen-151, Empty Purse gen-157)
  is a **new foe, painted first, then redrawn by SDXL (AI-drafted)**. A burlap coin pouch with no
  feet: it hops, and grabs with a stretchy arm. Recipe:
  1. `python3 scripts/art/paint_foes.py grabsack --preview --faces <body.json>` paints the guide sheet
     into `src/assets/foes/grabsack.png` and writes where the body is in every frame.
  2. `scripts/art/comfy/restyle_sheet.py` redraws each row in its own window (img2img, strength 0.45,
     seed 7, `pixel-art-xl`; `EXTRA_NEG=", faceless, blank face, closed mouth, feet, legs"`; prompt asks
     for a greedy coin pouch monster with "(angry cartoon face with narrowed yellow eyes and a wide grin
     full of gold teeth:1.4)"): `WIN=26,50,76` idle `8,0,0,0` prefix `hid`; `WIN=0,22,104` attack
     `0,8,0,0` `hat`; `WIN=34,50,76` hurt `0,0,4,0` `hhu`; `WIN=28,52,76` death `0,0,0,8` `hde`.
  3. `KEEP_EYES=1 PAINTED=3:3 scripts/art/comfy/lock_face.py src/assets/foes/grabsack.png <body.json>
<comfy output> src/assets/foes/grabsack.png art/foe-wip/grabsack-face-ref.png 30,52,76
66,102,17,16 hid:0:8:26,50,76:1 hat:1:8:0,22,104:1 hhu:2:4:34,50,76:0 hde:3:8:28,52,76:0`
     pastes one face (the chosen frame, `art/foe-wip/grabsack-face-ref.png`, an earlier redraw that
     still had feet) onto every idle and attack frame, copies the painter's yellow eyes back over it,
     takes death frames 4–8 (smoke and spilled coins) from the painted sheet, and shrinks to 128px cells
     on one palette with a separate accent palette for gold, yellow and teal.
     Previews: `art/foe-previews/grabsack.png` (painted), `grabsack-sd.png` (the game's sheet),
     `compare-grabsack.png` (idle hop, painted above SDXL). Needs human review.

## Foe work images are not in git

The images in `art/foe-wip/` (guides, trials, single frames) come to hundreds of MB, so git ignores new
ones: only their prompts, notes and scripts are tracked. The game does not need them, but rebuilding a
smooth foe from its drawn frames does, so back that folder up yourself.

## Smooth redraws of the other foes (2026-12-24)

`viper`, `hissling`, `deluge`, `wave`, `whirlwind`, `gust`, `grabsack`, `rock-rhino`, `grain-scarab`,
`famine-cow`, `pecking-crow`, `empty-basket`, `slime-blue`, `slime-lava`, `thorn-plant` and `fire-spirit`
are now **smooth foes (AI-drafted, approved 2026-12-25)**: `src/assets/foes/<name>-smooth.png`, redrawn by
Qwen-Image-Edit from their previous sheets, so each keeps its character and poses. The old PNGs stay; to
switch one back, restore its import and entry in `FoeSprite.ts`. `famine-cow` keeps its rig numbers.

`scripts/art/comfy/smooth_redraw.py` does all of it (`guide`, `render`, `build`; its `FOES` table holds
each foe's description and which frames are redrawn). The guide is the old sheet upscaled and blurred;
Qwen draws the look and the telling frames (seed 7, no `REF`; `famine-cow`'s colours are matched to its idle
frame);
code makes the idle motion, hurt flash and most deaths, and strips any ground shadow Qwen painted. Work
files, `prompt.txt` and `notes.json` are in `art/foe-wip/<name>-qwen/`. Sheets are 2 pixels per painted
pixel, to keep the memory of loading every sheet at boot down.

`rock-rhino` and `grain-scarab` charge head down: their attack rows are not redrawn but posed in code
from `idle-0.png` (`charge_poses.py`: head, legs and body turned as parts; re-measure its outlines if
that frame is drawn again), and the game runs them at the hero (`charge` in `FoeSprite.ts`).

`slime-lava` is the exception (2026-12-25): frames drawn one by one changed its shape and face, so
`scripts/art/comfy/build_slime_lava.py` (run by `smooth_redraw.py build slime-lava`) animates one drawn
body in code, with the flames from two idle frames and the lava pillars cut from `attack-4.png`.

## Rig foes (retired for new foes)

New foes now follow the painted-then-SDXL route above (the `/new-foe` skill,
`.claude/skills/new-foe/SKILL.md`); pecking-crow and empty-basket were rebuilt that way. The
body-plan rig remains only for `famine-cow`: a spec in `art/foe-specs/<id>.json` picks a plan (`beast`,
`flyer`, `object`), its proportions, palette, prompt and seed. `scripts/art/foe_rig/` draws the
rig (`rig.py`, `plans.py`: parts, idle/attack/hurt/death motion per plan), then a finisher paints
it with local SDXL (`pixel-art-xl` LoRA, canny ControlNet on the rig):

- `parts` (default): the AI redraws the rest pose once; the finished pixels are cut into the
  rig's parts and moved exactly as the rig moves them, so every frame matches.
- `frames`: every rig frame is redrawn (same seed), kept to its silhouette and one palette.

Eyes, pupils and outlines always come from the rig. Rebuild with
`C:/ComfyUI/ComfyUI_windows_portable/python_embeded/python.exe scripts/art/foe_rig/build.py <id>`
(`--rig` for the grey-box only, `--bakeoff` for both finishers). Never edit the PNGs or
`src/core/content/rigFoes.generated.ts` by hand. Previews: `art/foe-rig/`.

| Sheet        | Plan  | Passage / foe         | Status                   |
| ------------ | ----- | --------------------- | ------------------------ |
| `famine-cow` | beast | gen-133 Coming Famine | AI-drafted, needs review |

# UI art

- `src/assets/ui/` (the gold-rimmed frame of every card and menu, the stars and the hint arrow) is
  original art, painted in code by `python scripts/art/paint_ui.py`. Buttons are drawn by the game
  in the same style (`src/scenes/ui/pixelUi.ts`). They replaced pieces of a CraftPix pixel-art pack.

# Item art

- `src/assets/items/item-art.png` (large sword, shield, breastplate and sandals pictures, once used
  on the Equipment screen, which now shows the 32 px icons; still loaded but not drawn) is **original** art drafted in ChatGPT as one sheet,
  `art/items-raw/armor-of-god.webp` (flat magenta background, about 12 screen px per art pixel).
  `python3 scripts/art/process_item_art.py --preview` measures the pixel grid, reads one colour
  per art pixel, keys out the magenta and snaps colours to one palette (preview in
  `art/item-art-preview.png`). Never edit the PNG by hand; redraw the source and re-run it.

# Blessing art

- `src/assets/items/runes-smooth-<size>.webp` (the blessing gems and the Forge's recipe scrolls) is
  original art, painted in code by `python scripts/art/paint_runes.py --preview` (preview in
  `art/runes-preview.png`): one cluster of crystals per item, ruby columns (sword), sapphire blocks
  (shield), rounded emeralds (breastplate) and topaz shards (sandals), and a scroll with a wax seal
  in each colour. Drawn by `src/scenes/runeIcon.ts`, which adds each blessing's white mark on a small
  badge in code. They replaced recoloured crystals from a CraftPix pack.

# Backdrop art

Each passage also has a smooth picture that the game shows instead of these pixel layers: paintings,
their sky marks and `scenes.json` in `art/scenes-painted/`, made with local Qwen-Image-Edit by
`scripts/art/comfy/paint_scenes.py`. Drafts until a human approves them.

Every passage has its own environment, painted by `python3 scripts/art/paint_backdrops.py`
(previews in `art/backdrop-previews/`): deep, light, shore, wilds, garden, grove, wilderness,
fields, shipyard, flood-storm, flood-clearing, babel, sodom, plain and brimstone; for Joseph in Egypt
canaan, dothan, caravan, estate, prison, nile, palace, granary and goshen; for the Gospel of John jordan, cana, temple, well, galilee,
lake-storm, jerusalem, sheepfold, bethany, upper-room, vineyard, gethsemane, courtyard, golgotha and
garden-tomb (no people are painted, and never Jesus). See the Backgrounds section of `CLAUDE.md`.

- `rock-rhino` (replaces the minotaur in gen-031, 053, 124, 138, 146, 161) is a **brand-new AI-drafted creature**: a stone-plated rhinoceros in side profile. `gen_txt2img.py` (prompt asking for a strict side profile and four legs; `EXTRA_NEG` rules out front and top-down views), the chosen candidate mirrored to face left, `zoom_refine.py` (strength 0.42, seed 31), then `key_flat.py` (its grey body matches the grey background, so flat areas are keyed to magenta first) and `EYES_YELLOW=1 KEY_DIST=270 build_from_scratch.py`. A first try, a stone golem, came out front-facing and was dropped. Needs human review.

- `stone-golem` was redrawn smooth on 2027-01-01 with `scripts/art/comfy/smooth_redraw.py` (idle 0 and attack 1–6, seed 7, no notes; the rest built from those; work files in `art/foe-wip/stone-golem-qwen/`). **AI-drafted, needs human review.** The pixel sheet it was drawn from is described next.
- `stone-golem` (not assigned to a fight yet) is a **brand-new AI-drafted creature**: a boulder golem in side profile, its raised arm recoloured from moss green to stone. SDXL only draws a standing humanoid front-on, so `golem_guide.py` draws a crude side-on silhouette that `zoom_refine.py` redraws (img2img, strength 0.7, seed 13), then `MIN_AREA=300 SHADOW_Y=820 key_flat.py`, `stone_arm.py` and `EYES_YELLOW=1 KEY_DIST=270 build_from_scratch.py`. A version with two full arms (seed 21) looked worse and was dropped. Needs human review.

- `hissling`, `wave` and `squall` were restyled in place with the same recipe as the viper (SDXL img2img, strength 0.5, seed 7, `pixel-art-xl`, `KEEP_EYES=1`; see above), so `src/assets/foes/*.png` for these three are now **AI-drafted** and no longer what `paint_foes.py` produces (the painter would overwrite them; the originals are in git history). Previews in `art/foe-previews/*-restyle.png`. A `gust` restyle was tried and dropped: its face changed from frame to frame. Needs human review.
  The restyled wave and squall lost their eyes (the originals' are white or dark, not yellow, so
  `KEEP_EYES` found none): `build_foe.py` with `EYE_BOX=x0,y0,x1,y1` (and `EYE_GROW=1` for tiny glints)
  redraws the original's white/blue eye pixels in yellow, and its dark brow pixels, inside that box
  (wave `50,84,70,96`; squall `50,81,68,88` with `EYE_GROW=1`).
- `gust` was restyled in place too (img2img strength 0.38, seed 7, `EXTRA_NEG=", multiple faces, human face, realistic face, nose, mouth, teeth"`, prompt asks for a simple angry face), with `EYE_COLOR=110,190,255 EYE_BLUE=1 EYE_GROW=1 EYE_BOX=48,78,70,88 KEEP_EYES=1` (game sheet = the original gust from git history) to redraw its blue glint eyes (`EYE_COLOR` defaults to yellow). An earlier try at strength 0.5 gave a different face every frame. A night-bat redraw with `upscale_sheet.py` was tried and dropped (muddy dark-on-dark, tiny in its cell). AI-drafted; needs human review.

- `fire-spirit` is the original third-party sheet again. A 2x-resolution restyle (`scripts/art/comfy/restyle_sheet.py`, SDXL img2img strength 0.45) was tried and put back because its face came out weaker; see the TODO in `art/foe-wip/README.md`.

- `shade-wisp` was restyled in place: `scripts/art/comfy/restyle_sheet.py <sheet> <out> <comfy input> <comfy output> sw 8,4,4,6 8 0.4 "<prompt>"` (SDXL img2img, seed 7, `pixel-art-xl`; 256px cells), then `halve_sheet.py` reduced it to the game's 128px cells on one 32-colour palette. Its eyes are the restyle's own (soft, round and white); copying the original's eyes over them (filled in) was tried and undone. Side-by-side with the original: `art/foe-previews/compare-shade-wisp.png` (top row original). The original is in git history. AI-drafted; needs human review.

- `flame-wisp` was restyled in place: `scripts/art/comfy/restyle_sheet.py <sheet> <out> <comfy input> <comfy output> fw 8,8,4,6 8 0.4 "<prompt>"` (SDXL img2img, seed 7, `pixel-art-xl`; 256px cells), then `halve_sheet.py` reduced it to the game's 128px cells on one 32-colour palette. It kept the original's angry face; richer flames and a brighter core. Side-by-side with the original: `art/foe-previews/compare-flame-wisp.png` (top row original). The original is in git history. AI-drafted; needs human review.

- `leaf-wisp`, `storm-wisp`, `surf-wisp` and `wind-wisp` were restyled in place like the shade-wisp and flame-wisp: `scripts/art/comfy/restyle_sheet.py <sheet> <out> <comfy input> <comfy output> <prefix> <idle,attack,hurt,death counts> 8 0.4 "<prompt>"` (leaf 8,4,4,6; storm 8,8,4,8; surf 8,8,4,6; wind 8,8,4,8), then `halve_sheet.py` to the game's 128px cells. The changes are subtle (smoother shading, cleaner outlines); the storm wisp's eyes are softer than before. Side-by-side with the originals (top row): `art/foe-previews/compare-<name>.png` and `compare-wisps-all.png` (it still shows the removed tide wisp). The originals are in git history. AI-drafted; needs human review.

## Foe voice clips (CC0)

`src/assets/sfx/foes/` holds recorded slime sounds from the CC0 packs "80 CC0 creature SFX" and
"80 CC0 creature SFX #2" by rubberduck (opengameart.org): `slime-burble` = burble_01, `slime-idle` =
slime_01 (both idle), `slime-attack` = monster_11. Candidates for other foes are auditioned in
`art/sfx-candidates/index.html`.
