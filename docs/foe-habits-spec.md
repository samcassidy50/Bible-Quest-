# Spec: foe habits

Status: **draft for review** (2026-12-27). Release 1 (Storm and Fire) is built; Release 2 is not. Since 2026-12-28 the heaviest foes of other families **charge and strike** as well: rock rhino, stone golem, grain scarab, wave, deluge and surf wisp always, shade wisp and viper only as bosses. For those foes this replaces the heal, shell or steal planned below. All player-facing text is a draft until a human reviews it.

## Problem Statement

Every foe fights the same way: one hit per turn, for nearly the same damage. There are about 25 foe looks but only one behaviour, so meeting a new foe changes nothing about how the player plays. Attack is nearly always the right choice, the Shield and Sword rarely feel needed, and the same fight repeats across 68 passages.

## Solution

Each family of foes gets a **habit**: something it does every time you meet it, with a clear answer.

| Family           | Looks                                                          | Habit                                          | Beaten by                        | Active once the hero owns |
| ---------------- | -------------------------------------------------------------- | ---------------------------------------------- | -------------------------------- | ------------------------- |
| Storm            | gust, squall, whirlwind, thunder cloud, wind wisp, storm wisp  | **Charge**: gathers for a turn, then strikes   | Shield, or defeating it first    | Shield                    |
| Fire             | fire spirit, flame wisp, lava slime                            | **Burn**: its hit keeps hurting for two turns  | Shield                           | Shield                    |
| Greed and hunger | grabsack, grain scarab, pecking crow, famine cow, empty basket | **Steal**: its hit takes 1 energy              | Shield, or spending energy first | Shield                    |
| Water            | wave, deluge, surf wisp, blue slime                            | **Heal**: recovers a little and hits weakly    | Sword                            | Sword                     |
| Earth and nature | stone golem, rock rhino, thorn plant, leaf wisp                | **Shell**: halves the next Attack              | Sword, which ignores it          | Sword                     |
| Serpents         | hissling, viper                                                | **Venom**: each bite is stronger than the last | Sword, to end it quickly         | Sword                     |
| Shadow           | shade wisp                                                     | None: a plain hitter                           | Anything                         | –                         |

An icon over the foe shows its next move. A short card explains a habit the first time it is met. Bosses last longer and add a charged strike to their family's habit.

Fights stay turn-based and habits only touch combat. Verses, questions, answers and answer time are never affected.

**Release 1** is the whole system with Storm and Fire, including their bosses. **Release 2** adds the other families and bosses, after Release 1 has been played on a phone and approved.

## User Stories

### Playing

1. As a player, I want different foes to behave differently, so that each fight feels new.
2. As a player, I want every foe with the same look to share a habit, so that what I learn once keeps helping me.
3. As a player, I want to see what a foe will do next before I choose my action, so that I can plan.
4. As a player, I want the next move shown as a picture, so that I understand it without reading.
5. As a player, I want to tap the icon for a short explanation, so that I can check what it means.
6. As a player, I want a storm foe to charge visibly before it strikes, so that I have a turn to prepare.
7. As a player, I want one Shield block to stop a whole strike, so that preparing well pays off.
8. As a player, I want to defeat a charging foe before it strikes, so that attacking can also be the right choice.
9. As a player, I want fire hits to burn for two turns, so that blocking fire matters.
10. As a player, I want a blocked fire hit to cause no burn, so that Shield follows one simple rule.
11. As a player, I want to see that I am burning and for how long, so that the damage never surprises me.
12. As a player, I want burn never to defeat me by itself, so that I don't lose while answering well.
13. As a player, I want greedy foes to steal energy, so that I think about when to spend it.
14. As a player, I want a thief to take nothing extra when my energy is empty, so that spending first is a fair answer.
15. As a player, I want water foes to heal only a little, so that fights don't drag on.
16. As a player, I want Sword to ignore a shell, so that Sword has a clear purpose.
17. As a player without energy, I want Attack to still get through a shell at half damage, so that I am never stuck.
18. As a player, I want serpents to grow stronger each bite, so that I feel the need to finish quickly.
19. As a player, I want shadow foes to just hit, so that some fights are a rest.
20. As a player, I want bosses to last longer and strike hard, so that they feel special.
21. As a player, I want a boss to keep its family's habit, so that earlier lessons help me beat it.
22. As a player facing a pair, I want to see each foe's own next move, so that I can choose which to target.

### Learning and fairness

23. As a new player, I want habits to begin only once I own the item that beats them, so that I am never shown a problem I can't answer.
24. As a new player, I want my first fight to be simple, so that I can learn the basics.
25. As a player, I want a short card the first time I meet a habit, so that I know what it does and what beats it.
26. As a returning player, I want each card only once, so that it doesn't interrupt me again.
27. As a player replaying an early passage, I want its foes to use habits I can now answer, so that replays feel fresh.
28. As a player with an older save, I want my progress kept, so that the update costs me nothing.
29. As a struggling reader, I want no reflexes or time pressure, so that I can take my time.
30. As a player who answers wrongly, I want a fair chance of winning, so that I keep reading.
31. As a colour-blind player, I want icons that differ in shape as well as colour, so that I can tell them apart.
32. As a parent, I want habits never to change or hide Scripture or questions, so that learning stays first.

### Making the game

33. As the content author, I want habits to come from the foe's look, so that existing passages need no edits.
34. As the content author, I want to override a habit for one foe, so that a passage's meaning can come first.
35. As the content author, I want a misspelled habit rejected by content validation, so that mistakes don't reach players.
36. As the designer, I want every number in the tuning table, so that I can rebalance in one place.
37. As the designer, I want the balance simulation to cover habits, so that I know every passage is still winnable.
38. As a developer, I want a new foe look without a family to be caught by a test, so that none is forgotten.
39. As a tester, I want habits visible in the test state, so that tests don't rely on pixels.

## Implementation Decisions

### Rules

- **All habit rules live in the battle engine.** The scene only shows what the engine reports.
- **A family table** in the core rules maps each foe look to a family, and each family to a habit and the item that activates it. An encounter foe may name a different habit, or none, through one optional validated field. A foe without sprite art has no habit unless given one.
- **Activation** depends on the armor the hero owns when the fight begins, not on the passage number, because the map branches. Armor granted by debug parameters counts.
- **Boss** means the foe of a passage's last section. This is derived when the encounter is built, not written in each file.
- **Boss strike:** a boss's turns repeat as habit, charge, strike. It needs the Shield to be owned. A storm boss keeps its own charge and strike cycle but strikes harder. A shadow boss has a plain hit in place of the habit.
- **Health** is scaled when the fight begins, only for foes whose habit or boss strike is active. Encounter files keep their current numbers. A normal storm foe should need 3 right-answer Attacks, and a boss 4.
- **Each foe counts its own turns**, so a pair's foes keep separate cycles. The turn order for pairs is unchanged.
- **Blocks:** one block cancels one hit and its side effect. Charging is not a hit, so it uses no block. Shield's cost and block counts are unchanged.
- **Burn:** an unblocked fire hit sets burn to two ticks. One tick lands after each of the hero's next two actions, including the ultimate and an action that defeats the foe. Another fire hit resets it to two and never adds more. Remaining ticks carry into the passage's next fight. Burn can't take the hero below 1 HP and clears on victory or defeat.
- **Why burn ticks after hero actions:** a normal fire foe usually falls to the second hit, straight after its first attack. If burn ticked on the foe's own turn, the player would rarely see it.
- **Steal:** an unblocked hit removes 1 energy, never below zero.
- **Heal:** recovers a small fixed share of health, never above the maximum, alongside a weaker hit.
- **Shell:** goes up on the foe's turn, alongside its hit. The next Attack, or the Shield's own hit, does half damage and removes it. Sword and the ultimate do full damage and also remove it.
- **Venom:** each bite adds a fixed amount, up to a limit. It resets with each new foe.
- **Overall danger stays level:** a strike does 1.5 times a normal hit (1.8 for a storm boss) because the charging turn does none, and a burning hit is weaker up front. The first idea, twice a normal hit, made storm-heavy passages miss the win targets.

### Interfaces

- The battle setup already receives the hero's armor. Foe specs gain a resolved habit and a boss flag.
- The engine exposes each standing foe's **next move** and the hero's **burn ticks left**, readable at any time.
- The foe turn result says which move was made, plus any healing, energy stolen, shell raised or burn applied.
- The hero action result says whether a shell softened the hit, and any burn damage taken.
- The automatic player used for simulations learns two things: raise Shield when a strike is coming and no block is up, and prefer Sword against a shell.

### Screens

- The next-move icon sits by the foe's health bar and is hidden while a move is playing out. It must not overlap the target marker on pairs, and its tap area must not trigger foe targeting.
- Moves needing icons in Release 1: hit, charge, strike and burn. They come from the existing icon painter, are never edited by hand, and differ in shape as well as colour.
- Charging reuses the foe's current art with a code-drawn glow or shake. No new foe sheets are needed.
- New sound cues are synthesized like the existing ones and played through the sound service.
- The first-meeting card pauses the fight before the player's first choice. It shows the icon, one line on the habit, one line on what beats it, and a button to continue. Automatic play dismisses it.
- Card text is short and on screen only, with no recorded narration in this version.

### Saves and debugging

- The save gains a list of habits already explained, empty by default, so older saves load unchanged.
- A debug parameter turns habits off, so existing battle tests can stay focused on what they check.
- The design document gains a habits section, and its balance targets are updated.

## Testing Decisions

Good tests here drive the battle the way the scene does, with setup, choose, answer and foe turn, then check reported results and visible state. They don't check private counters or which helper was called.

Two existing seams are enough; no new ones are needed.

1. **The battle engine's public interface** (main seam, unit tests with seeded randomness). Prior art: the battle engine and balance tests.
   - Each habit's cycle, limits and Shield interaction.
   - The reported next move always matches the move then made.
   - Burn timing, reset, carry-over and the 1 HP floor.
   - Activation with and without the needed item.
   - Pairs keeping separate cycles.
   - A foe with no active habit behaving exactly as today.
2. **The browser test state** (Playwright). Prior art: the battle and armor tests. It gains the next move, burn ticks and the open habit card.
   - A storm foe shows its charge, then its strike, and Shield stops the strike.
   - A fire hit burns.
   - A card shows once and not again after a reload.

Smaller additions use the existing content, progress and debug parameter tests: every foe look has a family, a bad override is rejected, older saves load, and the new parameter parses.

**Balance changes:**

- The passage simulations currently give the hero no armor, so no habit would ever activate. Each passage must also be simulated with the armor a player would own by then.
- The win targets stay: at least 80% at 60% accuracy, at least 98% at 90%. At 30% accuracy, wins stay above 5%.
- "2–3 hits per foe" becomes 2–3 for normal foes and about 4 for bosses with an active strike.
- The longest passages must not run out of fresh questions noticeably sooner. Measure this before settling boss health.

Screens are also checked by eye in the browser, at phone size.

## Out of Scope

- Any effect on verses, questions, answers or answer time.
- Timed taps, dodges or other reflex play.
- New foe art or attack animations.
- Recorded narration for the cards, or the angel explaining habits.
- New hero actions, armor, blessings or recipes, and changes to Shield or Sword costs.
- A difficulty setting.
- The Cave Run and the first-launch intro, which don't use these foe turns.
- Water, Earth, Greed, Serpent and Shadow boss changes until Release 2.

## Further Notes

- Storm is the largest family, with about 50 foes, so its tuning matters most. That is why it is in Release 1.
- With the Shield earned in passage 5, burn is first met in passage 6 and the storm strike in passage 8.
- Serpents need a decision before Release 2. A normal serpent often falls after one bite, so its venom would rarely show. It either needs slightly more health or a stronger first bite.
- Water foes appear from passage 2, when the hero owns only the Sword, so their healing needs the gentlest numbers.
