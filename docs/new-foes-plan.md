# New foes (plan)

Status (2026-12-14): **grabsack built** (AI-drafted, needs review; see `art/README.md`) and swapped
into the eight greed fights listed below (Greedy Ooze renamed Greedy Grabber). The other foes are
still plan only. Foe names, looks and the swaps below are drafts for review.

## Why

The 66 passages built when this plan was written (68 now) use 21 sprite sheets, and four of them do most of the work: Shade Wisp and
Storm Cloud (17 fights each), Blue Slime and Gust (15 each). The Joseph arc is the main problem.
Its foes are feelings (fear, grief, pride, greed, lies, guilt), but they are drawn with weather
and slime sheets: _Clinging Fear_ is a sea wave, _Old Grudge_ is a stone golem, _False Tongue_ is
a viper, _Pecking Flock_ is a squall. DESIGN.md §2.4 already lists purpose-made art as a later
step (brick golems, a babble imp, fog, mud).

This plan adds **14 original foes** in two tiers. Tier 1 gives the feelings in the built content
their own look. Tier 2 covers the DESIGN.md wishlist and the arcs not built yet (Gen 4–11 gaps,
Abraham, Jacob).

## Rules every new foe follows

- Personified obstacle, chaos or temptation. **Never a biblical person**, and never an angel or a
  sign of God (no cherubim or flaming sword at Eden, no smoking firepot from Gen 15).
- **Never tears or grief themselves (decided 2026-12-18).** Crying for joy or at a death is not
  wrong, so the foe is the obstacle around it: despair, fear, bitterness, loneliness. The eight
  Joseph fights that had tear or grief foes were recast (gen-120 Hopeless Gloom, 136 Bitter Memory,
  140 Clinging Fear, 144 Jealous Glance, 148 Dread of Loss, 149 Frozen Fright, 166 Lonely Dark, 167
  Weary Wind; drafts for review).
- Fits the verses read before the fight: no thorns or wild beasts before Gen 3:17, no storms after
  the rain stops (DESIGN.md §2.4 foe review).
- Cute-scary, bright, smooth hand-painted cartoon art of our own, in the same style as the smooth
  hissling and gust.
- Painted by `scripts/art/paint_foes.py` as a guide in the shared `PAINTED` layout (128px cells, 8
  columns, rows idle / attack / hurt / death, facing left), then redrawn smooth for the game.
- Each has a clear **death that reads as defeat but not gore**: it pops, melts, crumbles, fades or
  shrinks away.

## Tier 1: feelings for the Joseph arc (and beyond)

Swap counts are the current fights that would move to the new sheet.

| Sprite id       | Foe idea                                                                                 | Idle / attack / death                                                          | Swaps now | Later uses                                                   |
| --------------- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ | --------- | ------------------------------------------------------------ |
| `shiverling`    | **Fear.** A tall, wobbly shadow-puppet with big white eyes that looms larger than it is. | trembles and flickers / lunges and stretches tall / shrinks to a tiny puff     | ~11       | Abram (15:1 "do not be afraid"), Jacob before Esau (32)      |
| `murk`          | **Confusion and forgetting.** A low rolling fog bank with two lantern eyes.              | drifts and thins / rolls over the hero / burns off in sunlight                 | ~6        | Gen 15:12 great darkness, any "didn't understand"            |
| `slump`         | **Heaviness and despair** (not tears). A droopy grey blob with a raincloud hat.          | sags lower and sighs / flops onto the hero / perks up into a small sparkle     | ~6        | Hagar in the desert (21), Jacob's "everything is against me" |
| `swellhead`     | **Pride.** A puffed-up balloon toad, nose in the air, a little crown of air.             | swells and shrinks / belly-bumps / pops and flies off deflating                | ~5        | Babel, Laban, Joseph's brothers bowing                       |
| `grabsack`      | **Greed.** A coin pouch with grabby little hands and coin teeth.                         | jingles, eyes darting / snatches / spills its coins and goes flat              | ~8        | Lot chooses the best land (13), Laban's wages (29–31)        |
| `babble-imp`    | **Lies, gossip, grumbling.** A big mouth on legs that shouts scrambled letters.          | chatters / spits jumbled letter shapes / its words fall apart, mouth zips shut | ~8        | Babel (11), Laban's sons grumbling (31), Esau's threats      |
| `grudge-stone`  | **Guilt, blame, old grudges.** A mossy boulder with a heavy frown, arms crossed.         | grumbles, pebbles fall / rolls and slams / cracks open, moss turns to flowers  | ~6        | Esau's grudge (27:41), Joseph's brothers (50:15)             |
| `chain-crawler` | **Captivity and despair.** A caterpillar made of iron links with a padlock head.         | clinks and coils / lashes out / links break apart and fall                     | ~3        | Lot captured (14), all of Exodus (slavery)                   |
| `green-eye`     | **Envy and suspicion.** A small green imp, all eyes, glowing jealous light.              | peeks and narrows its eyes / green glare beam / blinks out                     | ~4        | Cain (4), Philistines and the wells (26), Rachel and Leah    |

Draft swaps (current name → new sheet):

- **shiverling:** Trembling Fear (gen-139), Night Fear (153), Old Fear (168), Fleeing Fear (143),
  Wall of Fear (147), Sinking Dread (146), Hollow Dread (119), Dread of the Hills (053), Clinging
  Fear (140), Dread of Loss (148), Frozen Fright (149).
- **murk:** Forgetful Fog (129), Puzzling Fog (133), Dusty Forgetting (131), Numb Disbelief (152),
  Troubled Mind (130), Muddled Order (161).
- **slump:** Hopeless Gloom (120), Lonely Dark (166), Lonely Years (155), Faint Heart (152), Old
  Ache (160), Homesick Ache (124).
- **swellhead:** Puffed-Up Pride (131), Grasping Pride (135), Stubborn Pride (161), Proud Whisper
  (118), Dizzy Heights (135).
- **grabsack:** Silver Greed (120), Gleaming Trap (145), Stingy Grip (151), Greedy Hoarder (136),
  Empty Purse (157), Greedy Grabber (026, was Greedy Ooze), Empty Basket (137), Tight Grip (139).
- **babble-imp:** Babble Gust (031), False Tongue (126), Robe of Lies (120), Doubting Murmur (134),
  Grumbling Doubt (158), Cruel Clamor (052), Scoffing Wisp (053), Quarrel Spark (151).
- **grudge-stone:** Old Grudge (168), Crushing Blame (146), Old Guilt (139), Broken Promise (166),
  Locked Doubt (138), Bitter Memory (136).
- **chain-crawler:** Unfair Chains (126), Dread of Chains (142), Prison Gloom (126).
- **green-eye:** Green Envy (118), Jealous Glare (118), Sharp Suspicion (138), Jealous Glance (144).

That moves about 57 fights to new art and drops the four overused sheets to roughly 8–10 fights
each.

## Tier 2: the wishlist and the arcs not built yet

Genesis stays at its 68 passages and Exodus is not planned (decided 2027-01-01, `docs/big-projects-plan.md`),
so only the ideas that fit a built passage still apply, here and in tier 1.

| Sprite id         | Foe idea                                                                                        | Idle / attack / death                                                   | Where                                                                  |
| ----------------- | ----------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `brick-golem`     | **Stacked bricks** with a kiln glow inside, cracks of fire between bricks.                      | creaks, bricks shift / stomps / topples into a pile of bricks           | Babel boss (replaces Pride Brute), Exodus brick-making                 |
| `slogmire`        | **Mud.** A sleepy mud blob that leaves footprints and pulls at feet.                            | bubbles / glops onto the hero / dries and crumbles to dust              | Flood aftermath (gen-025 puddles), Heavy Toil (124), Weary Feet        |
| `doorcrouch`      | **"Sin is crouching at your door" (Gen 4:7).** Two eyes and claws in the dark gap of a doorway. | eyes blink in the gap / pounces out / door swings shut, gone            | Gen 4:1-7 boss; a general temptation foe after that                    |
| `snatching-swoop` | **A shadow bird spirit** (not a real vulture) that dives to steal.                              | hovers, wings beat / dives / scatters into feathers                     | Gen 15:11 birds Abram drives away; Pecking Flock (gen-129)             |
| `parchclod`       | **Famine and drought.** A cracked clod of dry earth with dead grass hair.                       | crumbles and puffs dust / dust blast / breaks apart, a sprout pokes out | Famines (12, 26, 41–47), Hagar's empty water (21), Barren Field (158)  |
| `fibber-mask`     | **Trickery.** A floating smiling mask that flips to show a frown behind it.                     | bobs, smiling / flips and strikes / cracks in two                       | Jacob arc: the stolen blessing (27), Laban's trick (29), the robe (37) |

## Batch 5: shared by Genesis and John (2027-01-01)

Status: **painted in code; guides approved by the user on 2027-01-01**, waiting for their smooth redraw. Six feelings that both books still draw with weather and slime sheets. The
swaps are drafts too; nothing changes in the game yet. Grudge Snail takes the place of `grudge-stone` above and Envy
Chameleon that of `green-eye`: do not paint both. Murk, Babble Imp, Slump, Puffer Toad (`swellhead`), Shiverling and
Painted Mask (`fibber-mask`) are in `docs/john-new-monsters.md`.

| Foe                               | Attack                                   | Move                                                     | Guard                                                    | Trick                                         | Heavy attack                                           |
| --------------------------------- | ---------------------------------------- | -------------------------------------------------------- | -------------------------------------------------------- | --------------------------------------------- | ------------------------------------------------------ |
| Fret Hare (`fret-hare`)           | Dashes in zigzags and kicks              | Skitters low in quick bounds                             | Dodges: springs aside and leaves a puff of loose threads | Drums its feet so fast that the ground shakes | –                                                      |
| Grudge Snail (`grudge-snail`)     | Heaves forward and drops its heavy shell | Drags itself along, shell swaying, stones clicking       | Pulls into its shell and shuts the door                  | Flicks a stone off its pile                   | –                                                      |
| Boiling Pot (`boiling-pot`)       | Tips and splashes scalding stew          | Hops from leg to leg, slopping over                      | Claps its lid down tight and sits                        | Pops its lid off at the hero                  | Clamps shut until it shakes, then boils over (`blast`) |
| Yawning Sloth (`yawning-sloth`)   | Falls over on the hero, pillow first     | Drags itself along by its long arms, stopping to nod off | Rolls up behind its pillow                               | Yawns a slow, sleepy cloud                    | –                                                      |
| Frost Hedgehog (`frost-hedgehog`) | Shakes a spray of icicles loose          | Trots along on a trail of frost                          | Curls into a ball of ice spikes                          | Breathes a puff of frost                      | Curls up and rolls at the hero (`ram`)                 |
| Envy Chameleon (`envy-chameleon`) | Shoots out its long, sticky tongue       | Rocks to and fro with each careful step                  | Changes colour and almost disappears                     | Whips round with its curled tail              | –                                                      |

- **Fret Hare:** Worry and rush: a skinny, frazzled hare made of wound, fraying thread, all ears and wide eyes. 9 fights: Anxious Road (`gen-142`), Nervous Stammer (`gen-143`), Rushing Worry (`gen-150`), Run-Out Worry (`jhn-008`), What-If Wind (`jhn-021`, boss), Right-Now Rush (`jhn-035`, boss), Tick-Tock Worry (`jhn-056`), Jumpy Jitters (`jhn-075`), When-When Wisp (`jhn-080`).
- **Grudge Snail:** Grudges, blame and old guilt: a grumpy snail dragging a shell piled up with stones it will not put down. 11 fights: Bitter Memory (`gen-136`), Old Guilt (`gen-139`), Crushing Blame (`gen-146`, boss), Old Ache (`gen-160`), Broken Promise (`gen-166`, boss), Old Grudge (`gen-168`, boss), Heavy Wrongs (`jhn-005`), Old-Me Shell (`jhn-011`, boss), Never-Forgiven (`jhn-041`, boss), Blame Cloud (`jhn-067`, boss), Hold-a-Grudge (`jhn-097`, boss).
- **Boiling Pot:** Anger: a round clay cooking pot on three stubby legs, lid rattling, face glowing hotter and hotter. 7 fights: Anger Shade (`gen-026`, boss), Quarrel Spark (`gen-151`, boss), Boiling Anger (`jhn-023`, boss), Too-Hard Huff (`jhn-034`), Insult Spitter (`jhn-046`), No-Reason Rage (`jhn-078`), Hit-Back Fury (`jhn-085`, boss).
- **Yawning Sloth:** Laziness and not caring: a shaggy sloth hugging a pillow, one eye open at most. 7 fights: Careless Waste (`gen-134`), Weary Feet (`gen-154`), Stay-Put Slump (`jhn-006`), Shrugging Blob (`jhn-020`), Will-Not-Look (`jhn-049`), Not-My-Job (`jhn-069`), Give-In Slump (`jhn-090`, boss).
- **Frost Hedgehog:** Coldness and shutting people out: a round hedgehog with icicles for spines and its nose in the air. 7 fights: Frozen Fright (`gen-149`), Cold Distance (`gen-150`, boss), Numb Disbelief (`gen-152`), Not-Our-Kind (`jhn-016`, boss), Winter Whisper (`jhn-054`), Keep-Out Fence (`jhn-064`), Cold-Shoulder (`jhn-071`).
- **Envy Chameleon:** Envy: a green chameleon whose two eyes roll separately, always fixed on what someone else has. 6 fights: Green Envy (`gen-118`), Jealous Glare (`gen-118`, boss), Jealous Glance (`gen-144`, boss), Jealous Grumble (`jhn-014`), Jealous Simmer (`jhn-063`), One-More-Look (`jhn-073`).

### Extra moves

`scripts/art/paint_foes.py` paints a foe's extra moves into a third sheet, `<name>-extra.png`. **The game can play them
since 2027-01-01** (`extra` in `FoeSprite.ts`, rules in `src/core/anim/foeMoves.ts`), once a foe with its smooth art is
in it. No number changes:

- **Move** replaces the bouncing idle that other foes walk with.
- **Guard** shows armor at work: the foe puts it up when its armor takes the whole blow, so only a foe with armor ever
  uses it. Which of these get armor is still to be decided with the fights.
- **Trick** is a second look for an ordinary hit, for the same damage. The first hit is always the main attack, and the
  trick never comes twice running.

Watch the pixel guides move with `npm run dev`: `?scene=foes&guide=all`, or in a fight with
`?scene=battle&encounter=jhn-005&specials=sword&guide=dither-crab` (any passage; the fight keeps its own foe's rules).

## Batch 6: shared by Genesis and John (2027-01-01)

Status: **painted in code; guides approved by the user on 2027-01-01**, like batch 5. Dazzle Trap is only for passages that come after plants are made.

| Foe                               | Attack                                        | Move                                                  | Guard                                              | Trick                                | Heavy attack                                                 |
| --------------------------------- | --------------------------------------------- | ----------------------------------------------------- | -------------------------------------------------- | ------------------------------------ | ------------------------------------------------------------ |
| Dither Crab (`dither-crab`)       | Dithers left and right, then snaps both claws | Scuttles one way, then back, then on                  | Shuts both claws in front of its face like a gate  | Kicks up a spray of sand             | –                                                            |
| Hollow Pelican (`hollow-pelican`) | Scoops at the hero with its great beak        | Waddles, tripping over its own pouch                  | Folds its wings round itself and pulls its beak in | Claps its beak in a hungry clatter   | Gulps its pouch full of air, then spits it all out (`blast`) |
| Cling Octopus (`cling-octopus`)   | Flings out two arms and squeezes              | Hauls itself along, arm over arm, dragging its things | Wraps itself up in all its arms                    | Slaps the ground with one long arm   | –                                                            |
| Dazzle Trap (`dazzle-trap`)       | Snaps its trap shut on the hero               | Pulls itself along on its roots, bait bobbing         | Folds its leaves shut round the bait               | Flashes its bait in a dazzling burst | –                                                            |

- **Dither Crab:** Doubt: a crab that cannot make up its mind, its two big claws always pointing opposite ways. 10 fights: Tangled Doubt (`gen-128`), Doubting Murmur (`gen-134`, boss), Locked Doubt (`gen-138`, boss), Wavering Heart (`gen-141`, boss), Grumbling Doubt (`gen-158`, boss), Guessing Gloom (`jhn-003`, boss), Not-Sure Swirl (`jhn-005`, boss), Prove-It Prickle (`jhn-010`), Won't-Believe-It (`jhn-098`), The Last Doubt (`jhn-102`, boss).
- **Hollow Pelican:** Hunger and never having enough: a scrawny pelican whose huge, empty beak pouch drags on the ground. 11 fights: Lean Hunger (`gen-130`), Gnawing Want (`gen-132`), Great Famine (`gen-136`, boss), Hungry Ache (`gen-141`), Gnawing Famine (`gen-156`, boss), Hollow Hunger (`gen-157`, boss), Endless Thirst (`jhn-017`), Growly Tummy (`jhn-019`), Not-Enough Bug (`jhn-027`), Grumbling Hunger (`jhn-028`), Tummy Troll (`jhn-030`, boss).
- **Cling Octopus:** Holding on too tight: a pouting octopus that hugs odds and ends in every arm and will not let go. 11 fights: Tight Grip (`gen-139`), Clinging Fear (`gen-140`, boss), Holding Back (`gen-144`), Selfish Pull (`gen-148`, boss), Stingy Grip (`gen-151`), Clinging Home (`gen-153`, boss), Mine-Mine Magpie (`jhn-014`), Clutching Shadow (`jhn-038`, boss), Snatch-Claw (`jhn-054`, boss), Hold-It-Back (`jhn-062`), Clenched-Tight (`jhn-064`, boss).
- **Dazzle Trap:** Temptation: a plant with a glittering golden bait over a wide, leafy snapping trap. 6 fights: Clinging Lure (`gen-125`, boss), Sly Temptation (`gen-125`), Gleaming Trap (`gen-145`), Look-at-Me Flame (`jhn-002`), Show-Me-More (`jhn-031`), Show-Off Sprite (`jhn-035`).

## Batch 7: Babel's boss, and more moves (2027-01-01)

Status: **painted in code as DRAFTS; waiting for the user to approve the guides.** Nothing changes in the game yet.

- **Brick Golem** (`brick-golem`): the pride of Babel: a half-built brick tower with tar for mortar (Gen 11:3), window
  eyes, a kiln for a mouth and a pennant on its unfinished top. It would take the place of the rhino picture for Pride
  Brute (`gen-031`, boss). Attack: slams both brick fists down. Move: a rocking stomp. Guard: sinks into itself behind
  its fists. Trick: topples its top storey onto the hero. Heavy attack: stokes the kiln until the tar glows, then blasts
  the fire out (`blast`). It bursts into bricks.
- **Moves and tricks for three guides that had none** (no guard yet):

| Foe           | Move                                                      | Trick                                                     |
| ------------- | --------------------------------------------------------- | --------------------------------------------------------- |
| Murk          | Its layers of fog slide out ahead in turn, and catch up   | Flicks one long curl of fog, then forgets why             |
| Shiverling    | Creeps on tiptoe, hands at its mouth, looking behind it   | Shuts its eyes and slaps wildly with both hands           |
| Creeping Dark | Its foot spreads ahead, and the rest of it flows up after | Sends a long arm of dark along the ground, which snatches |

Eleven approved guides still have no moves of their own: Babble Imp, Lonely Blanket, Puffer Toad, Tangled Knot, Slump,
Slammed Door, Lamp Moth, Stubborn Mule, Painted Mask, Crowned Serpent and Many-Eyed Cloud.

## How to build it

Work in batches of two or three foes, one commit each.

1. **Paint.** Add a `<name>_frame(state, f)` painter to `scripts/art/paint_foes.py`, reusing the
   engine helpers (`poof`, `glare`, `cloud_body`, `debris`…), and register it. Run
   `python scripts/art/paint_foes.py <name> --preview` and look at the preview sheet.
2. **Redraw.** Turn the guide into a smooth sheet with the `/smooth-foe` skill.
3. **Wire up.** Add the id to `FOE_SPRITES` (`src/core/content/schema.ts`) and a layout entry in
   `src/scenes/battle/FoeSprite.ts` (`smooth(…)`, plus `GLIDE` for floaters).
4. **Check in the gallery.** `?scene=foes&encounter=<id>` shows the foe in its own backdrop through
   idle → attack → hurt → death. Take `&freeze=1` screenshots and look at them.
5. **Swap.** Change only the `sprite` field (and the name, where it helps) in the encounter JSON.
   HP and attack stay, so balance tests don't move. Run `npm run validate:content`.
6. **Docs.** Update DESIGN.md §2.4 (foe table and review note) and `art/README.md`.
7. **Checks.** `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`.

Suggested order (most swaps first): shiverling, grabsack, slump → babble-imp, murk,
swellhead → grudge-stone, green-eye, chain-crawler → Tier 2 as those arcs are built.

## Decisions (2026-12-18)

1. ~~Tears as foes~~: **no.** Fights with tear or grief foes become the obstacle around them (fear,
   despair, bitterness, loneliness); see the rules above.
2. ~~Rename foes as they move to new art?~~ **Only when the new look suggests a better name**;
   otherwise keep the current name.
3. ~~Bosses: own sheet or a bigger, recoloured version?~~ **A bigger or recoloured version of the
   same sheet** for now (as the wisps do); bosses can get their own art later.
