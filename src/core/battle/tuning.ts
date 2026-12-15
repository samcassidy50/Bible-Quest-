/**
 * Battle numbers (docs/DESIGN.md §2.2, §2.6). Every value is a draft, tuned by the balance
 * simulation in tests/unit/balance.test.ts. Change numbers here, never inline in the engine.
 */
export const TUNING = {
  /** ±fraction of random variance applied to all damage. */
  damageVariance: 0.1,

  /** Right answers hit hard (was 2×) so a fight ends within a passage's questions; wrong stays 1×. */
  attack: { powered: 3, base: 1 },

  sword: { powered: 4, base: 1.5 },
  /** Shield also lands a normal (1×) hit when powered. */
  shield: { poweredBlocks: 2, baseBlocks: 1, poweredHit: 1 },
  /** Breastplate: a heal orb appears in each reading between fights; it heals this fraction of max HP. */
  breastplate: { orbHeal: 0.25 },
  /** Sandals: every energy orb collected gives this much extra energy. */
  sandals: { extraEnergyPerOrb: 1 },

  ultimate: { damage: 5, heal: 0.2 },

  faith: { max: 5, perCorrect: 1, streakLength: 3, streakBonus: 1 },

  /** Energy from reading orbs; each special costs some (docs/DESIGN.md §2.6). */
  energy: { max: 10, cost: { sword: 3, shield: 2 } },

  /**
   * Cave Run trial (core/caveRun): hearts at the start, right answers needed to reach the
   * treasure, and how long each obstacle takes to reach the hero (the question's time). The gap
   * is the free run before the next obstacle; clear and hit are how long each outcome plays.
   */
  caveRun: {
    /** One miss and the run is over (a free retry follows). */
    hearts: 1,
    correctToWin: 5,
    questionMs: 11_000,
    gapMs: 1_400,
    clearMs: 1_000,
    hitMs: 1_200,
  },
} as const;

export type Tuning = typeof TUNING;
