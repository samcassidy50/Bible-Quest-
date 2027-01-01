# Balance report, first round (2027-01-01)

What the balance bot (docs/DESIGN.md §8.4) found, what was changed, and what is left to decide.
Before and after are the same bot, seeds and settings (`report.ts quick`, about 48,000 passages each).
All numbers are drafts until someone has played them.

The players get a fixed share of questions right and tap 80% of the orbs. "Score" is 0 for a loss and
0.9–1.5 for a win, higher with more health left; "worth" is score ×100 gained by having the thing.

## Changed

| What                         | Was                         | Now                      | Why                                                                                      |
| ---------------------------- | --------------------------- | ------------------------ | ---------------------------------------------------------------------------------------- |
| Shield cost                  | 2 ⚡                        | 3 ⚡                     | Far stronger than everything else: worth 15.2 at 30% accuracy, no other action over 1    |
| Sword cost                   | 3 ⚡                        | 2 ⚡                     | Worth nothing below 60% accuracy                                                         |
| Sling                        | 2 ⚡, 2× damage             | 1 ⚡, 3× damage          | Never used in 83% of the passages that offered it                                        |
| Guarding I / II / III        | 25 / 50 / 100%, first fight | 20 / 40 / 50%, any fight | The card says "each fight", but it was rolled once per passage; the weakest with Mending |
| Mending                      | +40%                        | +80%                     | The weakest blessing                                                                     |
| Renewal I / II / III         | 3 / 7 / 9 HP                | 4 / 8 / 10 HP            | Weak                                                                                     |
| Life I / II / III            | +20 / 50 / 60               | +15 / 35 / 45            | The strongest plain blessing once the Shield cost more                                   |
| Zeal III                     | +80%                        | +70%                     | Keeps the best forged loadout under the "still a challenge" limit in `runes.test.ts`     |
| Haste (text only)            | "each fight"                | "each passage"           | That is what it does                                                                     |
| gen-001 foes                 | attack 9, 12                | 8, 11                    | A gentler start                                                                          |
| gen-002 foes                 | attack 10, 11, 13           | 7, 8, 10                 | The hardest passage in the game, second on the map                                       |
| Thorn bosses (011, 125, 153) | attack 13, 12, 14           | 11, 10, 12               | Cost about four times as much health as the usual boss                                   |

## Before and after

| Measure                                            | Before     | After      |
| -------------------------------------------------- | ---------- | ---------- |
| gen-002, wins at 30% / 45% accuracy                | 35% / 69%  | 85% / 100% |
| Passages offering the Sling where it is never used | 83%        | 56%        |
| The same for the Sword                             | 27%        | 19%        |
| Shield, worth at 30% / 60% accuracy                | 15.2 / 4.1 | 6.7 / 2.0  |
| Plain blessings, weakest to strongest (mean worth) | 1.1–3.2    | 1.7–3.1    |
| Most tries at one passage, at 30% accuracy         | 5          | 3          |

## Not fixed

- **The Sling is still the least used action.** It is now a fair pick, but going without it costs a
  careful player almost nothing. Foes in Egypt rarely threaten enough for a stun to matter.
- **Thorn bosses still cost the most health** of any boss (20% at 60% accuracy; the usual boss 5–7%).
  The Shield change pushed all foes up, which hides most of the cut.
- **After Beginnings the game hardly pushes back.** At 60% accuracy the hero ends an Egypt passage with 94%
  health, and no passage past gen-011 was lost at 45%. Energy, blessings and the ultimate pile up while
  foe attack only goes from about 10 to 14.
- **gen-007 got harder for struggling players:** 92% to 83% wins at 30% accuracy, because the Shield costs
  more there. It is still 100% at 45%.

## To decide: should Egypt be harder?

The targets of 2026-12-18 test a hero with no energy, no blessings and no ultimate, who must still win
80% at 60% accuracy. Five late passages sit at 83–84%, so foes there cannot hit harder without changing the
target. Raising the others as far as the target allows (+1 to +3) was tried and dropped: together
with the Guarding fix it moved the health left by only about a point.

With a hero as players really reach Egypt (sensible player: win rate · health left after a win):

| Foe attack in Egypt | 30%       | 45%        | 60%        |
| ------------------- | --------- | ---------- | ---------- |
| ×1 (now)            | 99% · 74% | 100% · 86% | 100% · 94% |
| ×1.3                | 96% · 67% | 99% · 82%  | 100% · 91% |
| ×1.6                | 89% · 62% | 97% · 78%  | 100% · 89% |
| ×2                  | 77% · 59% | 93% · 74%  | 99% · 86%  |

Testing late passages with the blessings a player always has by then, instead of a bare hero, would leave
room for ×1.3 to ×1.6.
