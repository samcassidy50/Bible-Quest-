import { TUNING } from '../battle/tuning';

/**
 * What the Breastplate and the Sandals do while the verses are read (docs/DESIGN.md §2.6): the
 * Sandals make every energy orb worth more, and the Breastplate adds a heal orb to each reading
 * between two fights of the same passage (the hero's health carries between those fights).
 */

export interface ReadingGear {
  /** The hero owns the Sandals of Peace. */
  sandals: boolean;
  /** The hero owns the Breastplate of Righteousness. */
  breastplate: boolean;
  /** Blessing of Peace: extra energy from the first orb collected (0 without it). */
  firstOrbEnergy: number;
  /** Blessing of Mending: multiplier on heal orb healing (1 = normal). */
  healPower: number;
}

export const NO_GEAR: ReadingGear = {
  sandals: false,
  breastplate: false,
  firstOrbEnergy: 0,
  healPower: 1,
};

/** Energy gained from collecting `orbs` energy orbs in one reading. */
export function orbEnergy(orbs: number, gear: ReadingGear): number {
  if (orbs <= 0) return 0;
  const each = 1 + (gear.sandals ? TUNING.sandals.extraEnergyPerOrb : 0);
  return orbs * each + gear.firstOrbEnergy;
}

/** Heal orbs in a reading: one per reading between fights, and only for the Breastplate. */
export function healOrbCount(gear: ReadingGear, midBattle: boolean): number {
  return gear.breastplate && midBattle ? 1 : 0;
}

/** Fraction of max HP one heal orb restores. */
export function healOrbFraction(gear: ReadingGear): number {
  return TUNING.breastplate.orbHeal * gear.healPower;
}
