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
  /**
   * Shepherd's Sling: a right answer hits like an Attack and makes the foe miss its next turn.
   * A boss is only shaken: its next hit lands at `bossWeaken` of its strength.
   */
  sling: { powered: 3, base: 1, bossWeaken: 0.5 },
  /** Breastplate: a heal orb appears in each reading between fights; it heals this fraction of max HP. */
  breastplate: { orbHeal: 0.25 },
  /** Sandals: every energy orb collected gives this much extra energy. */
  sandals: { extraEnergyPerOrb: 1 },

  ultimate: { damage: 5, heal: 0.2 },

  faith: { max: 5, perCorrect: 1, streakLength: 3, streakBonus: 1 },

  /**
   * Energy from reading orbs; each special costs some (docs/DESIGN.md §2.6). The Shield costs the
   * most because it saves the most; at 2 it was the only special worth using.
   */
  energy: { max: 10, cost: { sword: 2, shield: 3, sling: 1 } },

  /**
   * Foe habits (core/battle/habits.ts). A strike lands hard because the turn spent charging
   * does nothing; a burning hit is weaker, and its ticks make up the rest. Set so win rates stay
   * where they were without habits. Health is a multiple of the foe's own: enough that a normal charging foe takes 3 right answers and a boss
   * with a strike 4, so the player sees what they do.
   */
  habits: {
    strike: 1.5,
    stormBossStrike: 1.8,
    burnHit: 0.6,
    burnTick: 0.2,
    burnTicks: 2,
    chargeHealth: 1.45,
    bossHealth: 1.3,
    /** A drain heals by all it does, so it hits a little softer. */
    drainHit: 0.75,
    /** A foe's armor, as a multiple of the hero's attack: one right-answer Attack. */
    armor: 3,
  },

  /**
   * Tap to block (core/battle/block.ts). `softens`: share of a blow each grade takes off, kept
   * small so perfect blocks can't win a fight whose questions are all missed (balance.test.ts). A tap
   * within `perfectMs` of the ring closing is perfect, one up to `earlyMs` before it is good, and
   * the blow lands `lateMs` after. `ringMs`: how long before the blow the ring appears, the same
   * for every kind of attack (a foe whose attack is quicker holds still first); longer
   * (`learnRingMs`) until the player's first block, with a "Tap to block!" hint.
   */
  block: {
    softens: { good: 0.15, perfect: 0.25 },
    perfectMs: 110,
    earlyMs: 300,
    lateMs: 130,
    ringMs: 1_050,
    learnRingMs: 1_850,
  },

  /**
   * Cave Run trial (core/caveRun): right answers needed to reach the treasure; how long each
   * question may take (the time bar); how long the hero runs up to each obstacle; and how long a
   * clear or a miss plays. One miss ends the run (a free retry follows). `stones`: what the
   * treasure chamber holds on the first win (the trial's treasure plus its blessings).
   */
  caveRun: {
    correctToWin: 5,
    stones: 3,
    questionMs: 11_000,
    approachMs: 2_000,
    clearMs: 1_400,
    missMs: 1_400,
  },
} as const;

export type Tuning = typeof TUNING;
