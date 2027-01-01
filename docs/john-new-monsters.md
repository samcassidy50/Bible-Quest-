# New monsters for John: the final list

Status (2027-01-01): **all fourteen painted in code and approved, one to reuse.** John's 236 fights share 24 pictures; this list gives 90 of them, 45 of them bosses, a look of their own. Names, verses and questions stay as they are.

Each one is painted in code first, as a guide, in a file of its own (`scripts/art/foes/<name>.py`, the `/new-foe`
skill, step 1). The user approves the painted preview, and only then is it redrawn smooth and put in the game. No
fight changes its picture before that.

None of them stands for a person in the story, and beating one never suggests that the hero stops the cross.

| Monster         | Id                | Fights | Bosses | Batch              |
| --------------- | ----------------- | ------ | ------ | ------------------ |
| Lonely Blanket  | `lonely-blanket`  | 9      | 3      | 1                  |
| Creeping Dark   | `creeping-dark`   | 8      | 6      | 1                  |
| Puffer Toad     | `puffer-toad`     | 7      | 4      | 1                  |
| Tangled Knot    | `tangled-knot`    | 6      | 3      | 1                  |
| Slump           | `slump`           | 6      | 3      | 2                  |
| Slammed Door    | `slammed-door`    | 5      | 3      | 2                  |
| Lamp Moth       | `lamp-moth`       | 5      | 2      | 2                  |
| Stubborn Mule   | `stubborn-mule`   | 5      | 2      | 2                  |
| Painted Mask    | `painted-mask`    | 4      | 2      | 3                  |
| Crowned Serpent | `crowned-serpent` | 3      | 2      | 3                  |
| Many-Eyed Cloud | `many-eyed-cloud` | 3      | 2      | 3                  |
| Murk            | `murk`            | 10     | 5      | 4                  |
| Shiverling      | `shiverling`      | 6      | 4      | 4                  |
| Babble Imp      | `babble-imp`      | 6      | 2      | 4                  |
| Boulder-Heart   | `stone-golem`     | 7      | 2      | Reuse: no painting |

All fourteen painted guides, second attacks included, were **approved by the user on 2027-01-01** and wait for their smooth redraw.
The last three were added later (batch 4), first sketched in `docs/new-foes-plan.md`: Murk, Shiverling and Babble Imp.

Batch 1 is painted first, one session each: the most fights, and shapes unlike anything in the game. Batch 3 is worth
doing only if John still feels repetitive after the first two.

Two of these take the place of ideas in `docs/new-foes-plan.md`, so do not paint both: Puffer Toad is its
`swellhead`, and Painted Mask its `fibber-mask`. Slump is its `slump`.

All of them die the way every foe does (chosen by the user 2027-01-01): a wince, then a burst into bits of what they
are made of (cloth, rope, planks, pages…), which drift away. This replaces the endings some looks below describe.

## Second attacks

The game gives a monster a second attack in one way: it charges for a turn, then lands a heavy blow (docs/DESIGN.md,
`docs/foe-habits-spec.md`). Checked for all of them on 2027-01-01:

| Monster         | Second attack                                                                | Style   | When        |
| --------------- | ---------------------------------------------------------------------------- | ------- | ----------- |
| Creeping Dark   | Draws the light around it into its curl, then hurls a ball of night          | `blast` | Bosses only |
| Puffer Toad     | Swells up huge, then lets it all out in one giant croak of wind              | `gale`  | Always      |
| Slammed Door    | Bolts itself shut, then jumps and falls flat on its face like a toppled door | `leap`  | Always      |
| Stubborn Mule   | Paws the ground, then gallops head down                                      | `ram`   | Always      |
| Crowned Serpent | Coils tight as a spring, then launches its whole body                        | `leap`  | Bosses only |
| Shiverling      | Swells into a huge looming shadow, then pounces, no bigger than before       | `leap`  | Bosses only |

The others keep one attack, so that not every fight needs the Shield:

- **Lonely Blanket, Slump, Lamp Moth:** loneliness, despair and forgetting wear you down; they do not wind up.
- **Tangled Knot, Painted Mask:** quick tricksters, and most of the pictures they replace do not charge either.
- **Murk, Babble Imp:** fog and chatter muddle you a little at a time.
- **Many-Eyed Cloud:** its one attack, every eye glaring at once, is already its big moment.

Boulder-Heart's `stone-golem` already charges, but has no art of its own for it (it trembles in a golden light), and it
could get some later. Slump, Many-Eyed Cloud, Murk and Babble Imp take over fights from pictures that charge, so those fights
get easier: check the balance tests when the pictures are swapped.

## 1. Lonely Blanket (`lonely-blanket`)

- **Looks like:** A small, empty grey blanket that floats as if someone were hiding under it, with two sad eyes in the folds.
- **Attack:** Flaps open and throws a cold, dark puff.
- **Fights:** 9 (3 bosses): Nobody-Loves-Me (`jhn-013`), Hidden Hurt (`jhn-017`, boss), Sent-Away Shade (`jhn-031`), All-by-Yourself (`jhn-033`, boss), Nobody’s-Looking (`jhn-051`), All-Alone Shade (`jhn-074`), Forgotten Shade (`jhn-083`), Not-Welcome-Here (`jhn-100`, boss), Too-Ashamed (`jhn-101`)
- **Replaces:** `shade-wisp` ×9

## 2. Creeping Dark (`creeping-dark`)

- **Looks like:** A tall wave of living night with two pale eyes. Its edges fray into smoke, and small lights shine through it as it weakens.
- **Attack:** Rises up and folds over like a wave of darkness.
- **Fights:** 8 (6 bosses): The Great Dark (`jhn-001`, boss), Forever-Gone (`jhn-058`, boss), Chasing Dusk (`jhn-065`, boss), Night Outside (`jhn-070`, boss), Creeping Dark (`jhn-085`), The Heavy Dark (`jhn-091`), All-Is-Lost (`jhn-091`, boss), Love-Has-Lost (`jhn-092`, boss)
- **Replaces:** `shade-wisp` ×6, `thunder-cloud` ×2

## 3. Puffer Toad (`puffer-toad`)

- **Looks like:** A fat toad in a crooked paper crown that swells up bigger and bigger, then deflates with a squeak when it loses.
- **Attack:** Puffs up and belly-flops.
- **Fights:** 7 (4 bosses): Puffed-Up Pride (`jhn-004`, boss), Me-First Giant (`jhn-014`, boss), Need-No-Help (`jhn-044`), Too-Important (`jhn-068`), Climb-Over-You (`jhn-069`, boss), Big Bluster (`jhn-071`, boss), Puffed-Up Pride (`jhn-090`)
- **Replaces:** `whirlwind` ×5, `rock-rhino` ×2

## 4. Tangled Knot (`tangled-knot`)

- **Looks like:** A ball of rope tied in knots, with two loose ends for arms and cross eyes peering out of the middle.
- **Attack:** Whips out one rope end like a lasso.
- **Fights:** 6 (3 bosses): Doubting Tangle (`jhn-007`, boss), Know-It-All Knot (`jhn-012`), Knotted Quarrel (`jhn-033`), Sin’s Tight Grip (`jhn-044`, boss), The Grave’s Grip (`jhn-060`, boss), Twist-the-Truth (`jhn-087`)
- **Replaces:** `thorn-plant` ×4, `grabsack` ×2

## 5. Slump (`slump`)

- **Looks like:** A saggy grey blob, too heavy to hold itself up, with half-shut eyes and a tiny raincloud for
  a hat. When it is beaten it perks up into a small spark of light.
- **Attack:** Heaves itself up and flops forward with a thud.
- **Fights:** 6 (3 bosses): Worn-Out Sigh (`jhn-022`), No-Room Gloom (`jhn-072`), Goodbye-Forever (`jhn-079`, boss), Sad-Forever (`jhn-080`, boss), Far-from-Home (`jhn-084`, boss), Goodbye Gloom (`jhn-096`)
- **Replaces:** `thunder-cloud` ×6
- **Changed from the idea:** this was a crying cloud. Tears are never the foe (decided 2026-12-18), so it is
  now despair, the heaviness that says nothing will get better. It never cries.

## 6. Slammed Door (`slammed-door`)

- **Looks like:** A heavy wooden door with iron bands, a keyhole nose and a scowl, stomping on two stone feet.
- **Attack:** Swings open and slams shut.
- **Fights:** 5 (3 bosses): Shut-Door Shade (`jhn-002`, boss), No-Ears Wall (`jhn-040`, boss), Outcast Ogre (`jhn-050`, boss), Heavy Stone (`jhn-060`), Locked-Door Fear (`jhn-097`)
- **Replaces:** `rock-rhino` ×4, `shade-wisp` ×1

## 7. Lamp Moth (`lamp-moth`)

- **Looks like:** A big dusty moth with wings like old, blank pages. It flutters round lights to put them out.
- **Attack:** Beats its wings and blows a cloud of grey dust.
- **Fights:** 5 (2 bosses): Snuffer (`jhn-025`, boss), Missed-It Moth (`jhn-026`), Lamp-Snatcher (`jhn-042`), Rub-It-Out (`jhn-091`), Just-a-Story (`jhn-098`, boss)
- **Replaces:** `leaf-wisp` ×3, `fire-spirit` ×1, `shade-wisp` ×1

## 8. Stubborn Mule (`stubborn-mule`)

- **Looks like:** A shaggy grey mule with its ears back and its hooves dug in, made of dust and burrs.
- **Attack:** Turns round and kicks.
- **Fights:** 5 (2 bosses): Go-My-Own-Way (`jhn-015`, boss), My-Way Mule (`jhn-025`), War-Horse Boast (`jhn-063`), Never-Let-Him (`jhn-068`, boss), Give-Up Growler (`jhn-079`)
- **Replaces:** `rock-rhino` ×3, `whirlwind` ×1, `famine-cow` ×1

## 9. Painted Mask (`painted-mask`)

- **Looks like:** A floating theatre mask, smiling on one side and sneering on the other, trailing ribbons. Nothing is behind it.
- **Attack:** Spins round to its sneering side and spits a ribbon.
- **Fights:** 4 (2 bosses): Pretender’s Mask (`jhn-004`), Just-Pretending (`jhn-018`, boss), Two-Faced Gloom (`jhn-042`, boss), Mocking Laughter (`jhn-089`)
- **Replaces:** `grabsack` ×2, `thunder-cloud` ×1, `pecking-crow` ×1

## 10. Crowned Serpent (`crowned-serpent`)

- **Looks like:** A long, dark snake in a crown too big for it. The crown falls off when it is beaten.
- **Attack:** Rears up and strikes, crown wobbling.
- **Fights:** 3 (2 bosses): Dark-Prince Hiss (`jhn-065`), Dark Prince (`jhn-075`, boss), Evil One’s Snare (`jhn-083`, boss)
- **Replaces:** `viper` ×3

## 11. Many-Eyed Cloud (`many-eyed-cloud`)

- **Looks like:** A puffy purple cloud covered in eyes that all look in different directions.
- **Attack:** All its eyes glare at once and flash.
- **Fights:** 3 (2 bosses): Too-Sure Swirl (`jhn-038`), Know-All Eye (`jhn-051`, boss), Watching Eyes (`jhn-061`, boss)
- **Replaces:** `thunder-cloud` ×3

## 12. Murk (`murk`)

- **Looks like:** Confusion and forgetting: a low, rolling bank of grey-green fog with two round lantern eyes glowing inside it.
- **Attack:** Gathers itself up and rolls over the hero.
- **Fights:** 10 (5 bosses): Too-Far-Away Fog (`jhn-003`), Mixed-Up Muddle (`jhn-010`, boss), Lost-Trail Fog (`jhn-030`), Puzzled Prowler (`jhn-039`), Mix-Up Mist (`jhn-057`), Suspicion Smoke (`jhn-070`), Lost-the-Way (`jhn-072`, boss), Forget-It Fog (`jhn-082`, boss), Who-Cares Fog (`jhn-088`, boss), Forgetful Fog (`jhn-093`, boss)
- **Replaces:** `gust` ×10

## 13. Shiverling (`shiverling`)

- **Looks like:** Fear: a small, trembling shadow puppet with big white eyes that throws a shadow far bigger than itself.
- **Attack:** Stretches up tall and lunges.
- **Fights:** 6 (4 bosses): Night Nerves (`jhn-011`), Hush-Hush Fear (`jhn-049`), Road-of-Dread (`jhn-057`, boss), Scared-to-Say (`jhn-066`, boss), Shaking-Knees (`jhn-087`, boss), Tomorrow Fear (`jhn-101`, boss)
- **Replaces:** `shade-wisp` ×2, `hissling` ×2, `thunder-cloud` ×1, `gust` ×1

## 14. Babble Imp (`babble-imp`)

- **Looks like:** Lies, gossip and noise: a big mouth on two short legs, shouting scrambled letters that spell nothing.
- **Attack:** Shouts a burst of jumbled letter shapes.
- **Fights:** 6 (2 bosses): Market Racket (`jhn-009`, boss), Left-Alone Lie (`jhn-043`, boss), Stranger’s Call (`jhn-052`), Midnight Plot (`jhn-061`), Table Whisper (`jhn-068`), Pass-the-Blame (`jhn-088`)
- **Replaces:** `gust` ×2, `hissling` ×2, `whirlwind` ×1, `grabsack` ×1

## Reuse: Boulder-Heart (`stone-golem`)

- **Looks like:** The game’s `stone-golem`, a hunched boulder golem that slams its fist. Finished smooth art that no
  fight uses yet.
- **Fights:** 7 (2 bosses): Dry Stone Grump (`jhn-008`), Crumbling Crust (`jhn-032`, boss), Stone-Fist (`jhn-041`), Rattling Rubble (`jhn-046`, boss), Boulder-Heart (`jhn-055`), Stone-Cold Heart (`jhn-066`), Numb-Heart Frost (`jhn-093`)
- **Replaces:** `rock-rhino` ×7

## What changes for the most repeated pictures

| Picture         | Fights now | Fights after the whole list |
| --------------- | ---------- | --------------------------- |
| `shade-wisp`    | 30         | 11                          |
| `rock-rhino`    | 27         | 11                          |
| `thunder-cloud` | 23         | 10                          |
| `gust`          | 17         | 4                           |
| `grabsack`      | 15         | 10                          |
