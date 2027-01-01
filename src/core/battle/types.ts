import type { BlockGrade } from './block';
import type { GuardId, HabitId, MoveId } from './habits';

/** The four pieces of armor the hero earns along the map; blessings are set into these. */
export const ARMOR_IDS = ['sword', 'shield', 'breastplate', 'sandals'] as const;
export type ArmorId = (typeof ARMOR_IDS)[number];

/** Everything earned along the map: the armor, and the Shepherd's Sling (no blessing slots). */
export const SPECIAL_IDS = [...ARMOR_IDS, 'sling'] as const;
export type SpecialId = (typeof SPECIAL_IDS)[number];

/**
 * What is used in battle (spends energy). The Breastplate and Sandals work while the
 * verses are read instead: see core/scripture/reading.ts.
 */
export const BATTLE_SPECIAL_IDS = ['sword', 'shield', 'sling'] as const;
export type BattleSpecialId = (typeof BATTLE_SPECIAL_IDS)[number];

export type ActionId = 'attack' | BattleSpecialId | 'ultimate';

/**
 * What the Sling has done to a foe: `stunned` misses its next turn; `weakened` (a boss) lands its
 * next hit at part strength; `guarded` has just come round, and must take a turn before the Sling
 * can be used on it again.
 */
export type StunState = 'none' | 'stunned' | 'weakened' | 'guarded';

export interface HeroStats {
  maxHp: number;
  attack: number;
}

export interface FoeSpec {
  id: string;
  name: string;
  maxHp: number;
  attack: number;
  /** What this foe does every time it is met (core/battle/habits.ts); none = it just hits. */
  habit?: HabitId;
  /** Armor or thorns, up for the whole fight; none = nothing in the way of the hero's hits. */
  guard?: GuardId;
  /** The passage's last foe: lasts longer and adds a charged strike to its habit. */
  boss?: boolean;
  /**
   * A second foe fought in the same wave, standing behind this one. Hits land on the front foe
   * (the Sword and the ultimate sweep both); the two take turns attacking; when the front foe
   * falls, the other steps up.
   */
  partner?: FoeSpec;
}

export interface BattleConfig {
  hero: HeroStats;
  /** One foe per wave, fought in order (1–4 waves: one per reading section). */
  waves: readonly FoeSpec[];
  /** Armor the hero owns (earned along the map, or `?specials=` in debug builds). */
  unlockedSpecials: readonly SpecialId[];
  /** Energy collected from orbs during the reading; specials spend it. Defaults to 0. */
  startingEnergy?: number;
  /** Whether the Full Armor of God ultimate has been earned yet (default true). */
  ultimateUnlocked?: boolean;
  /** Faith meter at the start of the fight (debug `?faith=`); defaults to 0. */
  startingFaith?: number;
  /** Debug `?hp=`: health at the start of the fight, up to the maximum (default: full). */
  startingHp?: number;
  /** Debug `?habits=off`: every foe just hits. */
  habitsOff?: boolean;
  /** Debug `?oneShot=1`: any hit that deals damage defeats the foe outright. */
  oneShot?: boolean;
  /** Blessings (core/battle/runes.ts), all optional: extra multiplier on hits after a right answer. */
  poweredBonus?: number;
  /**
   * Blessing of Guarding: the chance the hero starts each fight (wave) with a block ready (0.25 = 25%).
   * Chances add up; each whole 100% is one sure block.
   */
  startingBlockChance?: number;
  /** Runes: HP healed on each right answer. */
  healOnCorrect?: number;
  /** Runes: energy added on top of startingEnergy (still capped at the max). */
  bonusEnergy?: number;
}

export type BattlePhase =
  'INTRO' | 'HERO_CHOOSE' | 'HERO_QUESTION' | 'ENEMY_TURN' | 'VICTORY' | 'DEFEAT';

/** What happened on the hero's action, for the scene to animate. */
export interface HeroActionResult {
  action: ActionId;
  /** null for the ultimate, which needs no question. */
  correct: boolean | null;
  /** Damage dealt to the front foe, counting what its armor took. */
  damage: number;
  /** The part of `damage` that only wore down the front foe's armor, and the same for the back. */
  armorDamage: number;
  backArmorDamage: number;
  /** A Sword hit on thorns: the damage that came back, and whether a block took (any of) it. */
  thornDamage: number;
  thornsBlocked: boolean;
  healed: number;
  blocksAdded: number;
  /** What a right-answer Sling did to the foe it hit, if that foe still stands. */
  stun: 'stunned' | 'weakened' | null;
  faithGained: number;
  foeDefeated: boolean;
  /** Damage the sweep dealt to the back foe of a pair (Sword, ultimate). */
  backDamage: number;
  /** The back foe of a pair fell (to a sweep) while the front one stands. */
  backDefeated: boolean;
  /** The front foe of a pair fell and the back one stepped up; the wave goes on. */
  steppedUp: boolean;
  /** Damage the hero took from burning, after this action. */
  burned: number;
  /** Set when the defeated foe was followed by a new wave. */
  nextWave: number | null;
  victory: boolean;
  /** Thorns took the hero's last health. */
  defeat: boolean;
}

export interface EnemyTurnResult {
  foeId: string;
  /** Which foe of a pair attacked (always 'front' for a single foe). */
  attacker: 'front' | 'back';
  /** What the foe did: a `charge` or `stunned` turn is no attack: no damage, and no block used. */
  move: MoveId;
  /** A boss's hit, softened by the Sling. */
  weakened: boolean;
  /** The hit set the hero burning. */
  burning: boolean;
  /** Damage dealt to the hero after blocks (Shield or a well-timed tap). */
  damage: number;
  blocked: boolean;
  /** How well the player's tap softened the blow; 'none' when there was nothing to soften. */
  guard: BlockGrade;
  /** Health the foe drained back from its hit. */
  healed: number;
  defeat: boolean;
}
