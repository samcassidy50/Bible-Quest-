# Spec: foe habits

Status: **draft for review** (2026-12-28). Release 1 (Storm and Fire) is built, and so is **charge and strike** for the heaviest foes of other families: rock rhino, stone golem, grain scarab, wave, deluge and surf wisp always, shade wisp and viper only as bosses. **Release 2 (armor, thorns and life drain) is built** (2026-12-28). Steal and venom wait for a later release. All player-facing text is a draft until a human reviews it.

## Problem Statement

Every foe fights the same way: one hit per turn, for nearly the same damage. There are about 25 foe looks but only one behaviour, so meeting a new foe changes nothing about how the player plays. Attack is nearly always the right choice, the Shield and Sword rarely feel needed, and the same fight repeats across 68 passages.

## Solution

Each family of foes gets a **habit**: something it does every time you meet it, with a clear answer.

| Habit          | Looks                                                                                                          | What it does                                                     | Beaten by                              | Active once the hero owns | Release  |
| -------------- | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- | -------------------------------------- | ------------------------- | -------- |
| **Charge**     | all storm foes; rock rhino, stone golem, grain scarab, wave, deluge, surf wisp; shade wisp and viper as bosses | Gathers for a turn, then strikes                                 | Shield, or defeating it first          | Shield                    | 1, built |
| **Burn**       | fire spirit, flame wisp, lava slime                                                                            | Its hit keeps hurting for two turns                              | Shield                                 | Shield                    | 1, built |
| **Armor**      | rock rhino and stone golem (as well as charge), leaf wisp, chain snarl                                         | Starts with a second bar that ordinary hits must wear down first | Sword or the ultimate, which bypass it | Sword                     | 2, built |
| **Thorns**     | thorn plant                                                                                                    | Hitting it with the Sword hurts the hero back                    | Attack                                 | Sword                     | 2, built |
| **Life drain** | blue slime                                                                                                     | Its hit heals it by the damage it deals                          | Shield                                 | Shield                    | 2, built |
| **Steal**      | grabsack, pecking crow, famine cow, empty basket                                                               | Its hit takes 1 energy                                           | Shield, or spending energy first       | Shield                    | Later    |
| **Venom**      | hissling, viper                                                                                                | Each bite is stronger than the last                              | Sword, to end it quickly               | Sword                     | Later    |
| None           | shade wisp                                                                                                     | A plain hitter                                                   | Anything                               | –                         | –        |

Foes whose habit is not built yet are plain hitters.

An icon over the foe shows its next move. A short card explains a habit the first time it is met. Bosses last longer, and fire bosses add a charged strike to their habit.

Fights stay turn-based and habits only touch combat. Verses, questions, answers and answer time are never affected.

**Release 1** is the whole system with Storm and Fire, including their bosses. **Release 2** adds armor, thorns and life drain together, without waiting for Release 1 to be played on a phone. Fights stay about as long as before, so Release 2 habits work from the first turn instead of building up.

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
15. As a player, I want a blue slime to heal only by the damage it deals, so that blocking its hit also stops the healing.
16. As a player, I want the Sword and the ultimate to bypass armor, so that saving up for them has a clear purpose.
17. As a player without energy, I want ordinary hits to wear armor down, even after a wrong answer, so that I am never stuck.
18. As a player, I want serpents to grow stronger each bite, so that I feel the need to finish quickly.
19. As a player, I want shadow foes to just hit, so that some fights are a rest.
20. As a player, I want bosses to last longer and strike hard, so that they feel special.
21. As a player, I want a boss to keep its look's habit, so that earlier lessons help me beat it.
22. As a player facing a pair, I want to see each foe's own next move, so that I can choose which to target.
23. As a player, I want the Sword to be the wrong choice against thorns, so that it isn't the answer to everything.
24. As a player, I want to see armor and thorns before I choose my action, so that they never feel like a trap.

### Learning and fairness

25. As a new player, I want habits to begin only once I own the item that beats them, so that I am never shown a problem I can't answer.
26. As a new player, I want my first fight to be simple, so that I can learn the basics.
27. As a player, I want a short card the first time I meet a habit, so that I know what it does and what beats it.
28. As a returning player, I want each card only once, so that it doesn't interrupt me again.
29. As a player replaying an early passage, I want its foes to use habits I can now answer, so that replays feel fresh.
30. As a player with an older save, I want my progress kept, so that the update costs me nothing.
31. As a struggling reader, I want no reflexes or time pressure, so that I can take my time.
32. As a player who answers wrongly, I want a fair chance of winning, so that I keep reading.
33. As a colour-blind player, I want icons that differ in shape as well as colour, so that I can tell them apart.
34. As a parent, I want habits never to change or hide Scripture or questions, so that learning stays first.

### Making the game

35. As the content author, I want habits to come from the foe's look, so that existing passages need no edits.
36. As the content author, I want to override a habit for one foe, so that a passage's meaning can come first.
37. As the content author, I want a misspelled habit rejected by content validation, so that mistakes don't reach players.
38. As the designer, I want every number in the tuning table, so that I can rebalance in one place.
39. As the designer, I want the balance simulation to cover habits, so that I know every passage is still winnable.
40. As a developer, I want a new foe look without a family to be caught by a test, so that none is forgotten.
41. As a tester, I want habits visible in the test state, so that tests don't rely on pixels.

## Implementation Decisions

### Rules

- **All habit rules live in the battle engine.** The scene only shows what the engine reports.
- **A family table** in the core rules maps each foe look to a family, and each family to a habit and the item that activates it. Release 2 habits go by look, not family. A foe may have armor and charge together, each switched on by its own item. An encounter foe may name a different habit, or none, through one optional validated field. A foe without sprite art has no habit unless given one.
- **Activation** depends on the armor the hero owns when the fight begins, not on the passage number, because the map branches. Armor granted by debug parameters counts.
- **Boss** means the foe of a passage's last section. This is derived when the encounter is built, not written in each file.
- **Boss strike:** a fire boss's turns repeat as burn, charge, strike. It needs the Shield to be owned. A storm boss keeps its own charge and strike cycle but strikes harder. Rock rhino has armor on top of its charge. Blue slime and thorn plant bosses don't charge: they keep only their own habit. A thorn plant boss has the boss's extra health; a blue slime boss doesn't, because its drain already makes it last 4–5 right answers.
- **Health** is scaled when the fight begins, only for foes whose habit or boss strike is active. Encounter files keep their current numbers. A normal storm foe should need 3 right-answer Attacks, and a boss 4. Armored foes, rock rhino included, get no extra health: their armor takes its place.
- **Each foe counts its own turns**, so a pair's foes keep separate cycles. The turn order for pairs is unchanged.
- **Blocks:** one block cancels one hit and its side effect, including the damage from thorns. Charging is not a hit, so it uses no block. Shield's cost and block counts are unchanged.
- **Burn:** an unblocked fire hit sets burn to two ticks. One tick lands after each of the hero's next two actions, including the ultimate and an action that defeats the foe. Another fire hit resets it to two and never adds more. Remaining ticks carry into the passage's next fight. Burn can't take the hero below 1 HP and clears on victory or defeat.
- **Why burn ticks after hero actions:** a normal fire foe usually falls to the second hit, straight after its first attack. If burn ticked on the foe's own turn, the player would rarely see it.
- **Steal:** an unblocked hit removes 1 energy, never below zero.
- **Life drain:** a hit at three quarters of the usual strength that heals the foe by all the damage it deals, never above its maximum. A blocked hit heals nothing. At full strength, two passages missed their win targets. Healing only half would rarely buy the slime another turn.
- **Armor:** a second bar, there from the start of the fight, worth about one right-answer Attack (3 times the hero's attack). Attack and the Shield's own hit wear it down first, after a right or wrong answer, and leftover damage carries into health. The Sword and the ultimate go straight to health and leave the armor as it is, so a foe can fall with armor still on. It doesn't grow back.
- **Thorns:** always up. A Sword hit that doesn't defeat the thorny foe does the hero one full foe hit, whether the answer was right or wrong. It can defeat the hero. One block absorbs it. Attack, the Shield's own hit and the ultimate don't set thorns off. In a pair, the Sword's sweep sets off the thorns of every thorny foe it hits and doesn't defeat.
- **Venom:** each bite adds a fixed amount, up to a limit. It resets with each new foe.
- **Overall danger stays level:** a strike does 1.5 times a normal hit (1.8 for a storm boss) because the charging turn does none, and a burning hit is weaker up front. The first idea, twice a normal hit, made storm-heavy passages miss the win targets.

### Interfaces

- The battle setup already receives the hero's armor. Foe specs gain a resolved habit and a boss flag.
- The engine exposes each standing foe's **next move**, **armor left** and whether it has **thorns**, and the hero's **burn ticks left**, readable at any time.
- The foe turn result says which move was made, plus any healing or burn applied (and energy stolen, once steal is built).
- The hero action result says how much damage armor took, any thorn damage and whether it was blocked, any burn damage taken, and whether the hero was defeated. Thorns make it possible to lose on the hero's own action, as well as on the foe's turn.
- The automatic player used for simulations raises Shield when a strike is coming and no block is up. It also learns to prefer the Sword against armor and avoid it against thorns, unless a block is up.

### Screens

- The next-move icon sits by the foe's health bar and is hidden while a move is playing out. It must not overlap the target marker on pairs, and its tap area must not trigger foe targeting.
- Moves needing icons in Release 1: hit, charge, strike and burn. Release 2 adds life drain and a thorn badge. They come from the existing icon painter, are never edited by hand, and differ in shape as well as colour.
- Armor shows as a grey segment on the foe's health bar that visibly wears away.
- Thorns show as a small badge beside the health bar, and the Sword button carries a warning mark while a thorny foe stands.
- Fifteen foes have their own charging and heavy-attack art. Any other charging foe trembles in a golden light. Release 2 needs no new foe art.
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
   - Armor wearing down, leftover damage, and the Sword and ultimate bypassing it.
   - Thorns: blocked, on a finishing blow, in a pair, and defeating the hero.
   - Life drain healing by the damage dealt, its limit, and nothing when blocked.
   - Activation with and without the needed item.
   - Pairs keeping separate cycles.
   - A foe with no active habit behaving exactly as today.
2. **The browser test state** (Playwright). Prior art: the battle and armor tests. It gains the next move, burn ticks and the open habit card.
   - A storm foe shows its charge, then its strike, and Shield stops the strike.
   - A fire hit burns.
   - Armor wears down, the Sword is hurt by thorns, and Shield stops a drain.
   - A card shows once and not again after a reload.

Smaller additions use the existing content, progress and debug parameter tests: every foe look has a family, a bad override is rejected, older saves load, and the new parameter parses.

**Balance changes:**

- The passage simulations currently give the hero no armor, so no habit would ever activate. Each passage must also be simulated with the armor a player would own by then.
- The win targets stay: at least 80% at 60% accuracy, at least 98% at 90%. At 30% accuracy, wins stay above 5%.
- "2–3 hits per foe" becomes 2–3 for normal foes and about 4 for bosses with an active strike. Armor may add one Attack for a player who doesn't use the Sword.
- If a passage misses its win target, change the numbers, not the rules.
- The longest passages must not run out of fresh questions noticeably sooner. Measure this before settling boss health.

Screens are also checked by eye in the browser, at phone size.

## Out of Scope

- Any effect on verses, questions, answers or answer time.
- Timed taps, dodges or other reflex play.
- New foe art or attack animations for Release 2.
- Recorded narration for the cards, or the angel explaining habits.
- New hero actions, armor, blessings or recipes, and changes to Shield or Sword costs.
- A difficulty setting.
- The Cave Run and the first-launch intro, which don't use these foe turns.
- Steal and venom, until a later release.
- Enrage (hitting harder below half health) and changing stance: considered on 2026-12-28 and set aside.

## Further Notes

- Storm is the largest family, with about 50 foes, so its tuning matters most. That is why it is in Release 1.
- With the Shield earned in passage 5, burn is first met in passage 6 and the storm strike in passage 8.
- Serpents need a decision before venom is built. A normal serpent often falls after one bite, so its venom would rarely show. It either needs slightly more health or a stronger first bite.
- Blue slimes are first met in passage 5, which awards the Shield, so life drain first shows in passage 7, or on a replay of passage 5.
- Rock rhino is always a passage's last foe (13 passages), so its armor and charge need the most balance testing.
