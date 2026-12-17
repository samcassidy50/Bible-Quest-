# New foes (plan)

Status (2026-12-14): **grabsack built** (AI-drafted, needs review; see `art/README.md`) and swapped
into the eight greed fights listed below (Greedy Ooze renamed Greedy Grabber). The other foes are
still plan only. Foe names, looks and the swaps below are drafts for review.

## Why

The 66 passages built when this plan was written (68 now) use 21 sprite sheets, and four of them do most of the work: Shade Wisp and
Storm Cloud (17 fights each), Blue Slime and Gust (15 each). The Joseph arc is the main problem.
Its foes are feelings (fear, grief, pride, greed, lies, guilt), but they are drawn with weather
and slime sheets: _Hidden Tears_ is a sea wave, _Old Grudge_ is a stone golem, _False Tongue_ is
a viper, _Pecking Flock_ is a squall. DESIGN.md §2.4 already lists purpose-made art as a later
step (brick golems, a babble imp, fog, mud).

This plan adds **14 original foes** in two tiers. Tier 1 gives the feelings in the built content
their own look. Tier 2 covers the DESIGN.md wishlist and the arcs not built yet (Gen 4–11 gaps,
Abraham, Jacob).

## Rules every new foe follows

- Personified obstacle, chaos or temptation. **Never a biblical person**, and never an angel or a
  sign of God (no cherubim or flaming sword at Eden, no smoking firepot from Gen 15).
- Fits the verses read before the fight: no thorns or wild beasts before Gen 3:17, no storms after
  the rain stops (DESIGN.md §2.4 foe review).
- Cute-scary, bright cartoon pixel art of our own, in the same style as the hissling and gust.
- Painted by `scripts/art/paint_foes.py` in the shared `PAINTED` layout: 128px cells, 8 columns,
  rows idle / attack / hurt / death, facing left.
- Each has a clear **death that reads as defeat but not gore**: it pops, melts, crumbles, fades or
  shrinks away.

## Tier 1: feelings for the Joseph arc (and beyond)

Swap counts are the current fights that would move to the new sheet.

| Sprite id       | Foe idea                                                                                 | Idle / attack / death                                                          | Swaps now | Later uses                                                |
| --------------- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ | --------- | --------------------------------------------------------- |
| `shiverling`    | **Fear.** A tall, wobbly shadow-puppet with big white eyes that looms larger than it is. | trembles and flickers / lunges and stretches tall / shrinks to a tiny puff     | ~8        | Abram (15:1 "do not be afraid"), Jacob before Esau (32)   |
| `murk`          | **Confusion and forgetting.** A low rolling fog bank with two lantern eyes.              | drifts and thins / rolls over the hero / burns off in sunlight                 | ~6        | Gen 15:12 great darkness, any "didn't understand"         |
| `sorrow-drop`   | **Grief and heaviness.** A droopy blue teardrop with a raincloud hat.                    | drips and sighs / splashes a wave of drops / evaporates to a small sparkle     | ~10       | Sarah's death (23), Hagar in the desert (21), Esau's cry  |
| `swellhead`     | **Pride.** A puffed-up balloon toad, nose in the air, a little crown of air.             | swells and shrinks / belly-bumps / pops and flies off deflating                | ~5        | Babel, Laban, Joseph's brothers bowing                    |
| `grabsack`      | **Greed.** A coin pouch with grabby little hands and coin teeth.                         | jingles, eyes darting / snatches / spills its coins and goes flat              | ~8        | Lot chooses the best land (13), Laban's wages (29–31)     |
| `babble-imp`    | **Lies, gossip, grumbling.** A big mouth on legs that shouts scrambled letters.          | chatters / spits jumbled letter shapes / its words fall apart, mouth zips shut | ~8        | Babel (11), Laban's sons grumbling (31), Esau's threats   |
| `grudge-stone`  | **Guilt, blame, old grudges.** A mossy boulder with a heavy frown, arms crossed.         | grumbles, pebbles fall / rolls and slams / cracks open, moss turns to flowers  | ~5        | Esau's grudge (27:41), Joseph's brothers (50:15)          |
| `chain-crawler` | **Captivity and despair.** A caterpillar made of iron links with a padlock head.         | clinks and coils / lashes out / links break apart and fall                     | ~3        | Lot captured (14), all of Exodus (slavery)                |
| `green-eye`     | **Envy and suspicion.** A small green imp, all eyes, glowing jealous light.              | peeks and narrows its eyes / green glare beam / blinks out                     | ~3        | Cain (4), Philistines and the wells (26), Rachel and Leah |

Draft swaps (current name → new sheet):

- **shiverling:** Trembling Fear (gen-139), Night Fear (153), Old Fear (168), Fleeing Fear (143),
  Wall of Fear (147), Sinking Dread (146), Hollow Dread (119), Dread of the Hills (053).
- **murk:** Forgetful Fog (129), Puzzling Fog (133), Dusty Forgetting (131), Numb Disbelief (152),
  Troubled Mind (130), Muddled Order (161).
- **sorrow-drop:** Deep Grief (166), Father's Sorrow (148), Clinging Grief (140), Hidden Tears
  (144), Old Sorrow (136), Lonely Years (155), Faint Heart (152), Weeping Gloom (120), Old Ache
  (160), Homesick Ache (124).
- **swellhead:** Puffed-Up Pride (131), Grasping Pride (135), Stubborn Pride (161), Proud Whisper
  (118), Dizzy Heights (135).
- **grabsack:** Silver Greed (120), Gleaming Trap (145), Stingy Grip (151), Greedy Hoarder (136),
  Empty Purse (157), Greedy Grabber (026, was Greedy Ooze), Empty Basket (137), Tight Grip (139).
- **babble-imp:** Babble Gust (031), False Tongue (126), Robe of Lies (120), Doubting Murmur (134),
  Grumbling Doubt (158), Cruel Clamor (052), Scoffing Wisp (053), Quarrel Spark (151).
- **grudge-stone:** Old Grudge (168), Crushing Blame (146), Old Guilt (139), Broken Promise (166),
  Locked Doubt (138).
- **chain-crawler:** Unfair Chains (126), Dread of Chains (142), Prison Gloom (126).
- **green-eye:** Green Envy (118), Jealous Glare (118), Sharp Suspicion (138).

That moves about 56 fights to new art and drops the four overused sheets to roughly 8–10 fights
each.

## Tier 2: the wishlist and the arcs not built yet

| Sprite id         | Foe idea                                                                                        | Idle / attack / death                                                   | Where                                                                  |
| ----------------- | ----------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `brick-golem`     | **Stacked bricks** with a kiln glow inside, cracks of fire between bricks.                      | creaks, bricks shift / stomps / topples into a pile of bricks           | Babel boss (replaces Pride Brute), Exodus brick-making                 |
| `slogmire`        | **Mud.** A sleepy mud blob that leaves footprints and pulls at feet.                            | bubbles / glops onto the hero / dries and crumbles to dust              | Flood aftermath (gen-025 puddles), Heavy Toil (124), Weary Feet        |
| `doorcrouch`      | **"Sin is crouching at your door" (Gen 4:7).** Two eyes and claws in the dark gap of a doorway. | eyes blink in the gap / pounces out / door swings shut, gone            | Gen 4:1-7 boss; a general temptation foe after that                    |
| `snatching-swoop` | **A shadow bird spirit** (not a real vulture) that dives to steal.                              | hovers, wings beat / dives / scatters into feathers                     | Gen 15:11 birds Abram drives away; Pecking Flock (gen-129)             |
| `parchclod`       | **Famine and drought.** A cracked clod of dry earth with dead grass hair.                       | crumbles and puffs dust / dust blast / breaks apart, a sprout pokes out | Famines (12, 26, 41–47), Hagar's empty water (21), Barren Field (158)  |
| `fibber-mask`     | **Trickery.** A floating smiling mask that flips to show a frown behind it.                     | bobs, smiling / flips and strikes / cracks in two                       | Jacob arc: the stolen blessing (27), Laban's trick (29), the robe (37) |

## How to build it

Work in batches of two or three foes, one commit each.

1. **Paint.** Add a `<name>_frame(state, f)` painter to `scripts/art/paint_foes.py`, reusing the
   engine helpers (`poof`, `glare`, `cloud_body`, `debris`…), and register it. Run
   `python3 scripts/art/paint_foes.py <name> --preview` and look at the preview sheet.
2. **Wire up.** Add the id to `FOE_SPRITES` (`src/core/content/schema.ts`) and a layout entry in
   `src/scenes/battle/FoeSprite.ts` (`...PAINTED`, plus `GLIDE` for floaters, with `bodyHeight`,
   `shadow`, `front`).
3. **Check in the gallery.** `?scene=foes&encounter=<id>` shows the foe in its own backdrop through
   idle → attack → hurt → death. Take `&freeze=1` screenshots and look at them.
4. **Swap.** Change only the `sprite` field (and the name, where it helps) in the encounter JSON.
   HP and attack stay, so balance tests don't move. Run `npm run validate:content`.
5. **Docs.** Update DESIGN.md §2.4 (foe table and review note) and `art/README.md`.
6. **Checks.** `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`.

Suggested order (most swaps first): sorrow-drop, shiverling, grabsack → babble-imp, murk,
swellhead → grudge-stone, green-eye, chain-crawler → Tier 2 as those arcs are built.

## Open questions

1. **Tears as foes.** Joseph weeps for joy when he makes himself known (gen-149 _Bursting Tears_),
   and grief at a death is not wrong. Should those fights become a different obstacle (fear of
   being rejected, old shame) rather than the tears themselves?
2. Rename foes as they move to new art, or keep the current names?
3. Should bosses get a bigger or recoloured version of the same sheet (as the wisps do), or a
   sheet of their own?
