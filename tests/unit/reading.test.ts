import { describe, expect, it } from 'vitest';
import { TUNING } from '../../src/core/battle/tuning';
import {
  healOrbCount,
  healOrbFraction,
  NO_GEAR,
  orbEnergy,
  type ReadingGear,
} from '../../src/core/scripture/reading';

const gear = (g: Partial<ReadingGear>): ReadingGear => ({ ...NO_GEAR, ...g });

describe('orbEnergy', () => {
  it('is one energy per orb with no armor', () => {
    expect(orbEnergy(0, NO_GEAR)).toBe(0);
    expect(orbEnergy(3, NO_GEAR)).toBe(3);
  });

  it('the Sandals give an extra energy per orb', () => {
    expect(orbEnergy(3, gear({ sandals: true }))).toBe(3 * (1 + TUNING.sandals.extraEnergyPerOrb));
  });

  it('Peace adds energy once, and only when an orb was collected', () => {
    expect(orbEnergy(0, gear({ firstOrbEnergy: 1 }))).toBe(0);
    expect(orbEnergy(1, gear({ firstOrbEnergy: 1 }))).toBe(2);
    expect(orbEnergy(3, gear({ sandals: true, firstOrbEnergy: 1 }))).toBe(7);
  });
});

describe('heal orb', () => {
  it('only appears with the Breastplate, in readings between fights', () => {
    expect(healOrbCount(gear({ breastplate: true }), true)).toBe(1);
    expect(healOrbCount(gear({ breastplate: true }), false)).toBe(0); // first reading: full health
    expect(healOrbCount(NO_GEAR, true)).toBe(0);
  });

  it('heals a share of max HP, boosted by Mending', () => {
    expect(healOrbFraction(NO_GEAR)).toBe(TUNING.breastplate.orbHeal);
    expect(healOrbFraction(gear({ healPower: 1.4 }))).toBeCloseTo(TUNING.breastplate.orbHeal * 1.4);
  });
});
