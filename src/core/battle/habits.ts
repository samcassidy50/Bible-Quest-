import { TUNING } from './tuning';
import type { FoeSpec, SpecialId } from './types';

/**
 * Foe habits (docs/DESIGN.md §2.4, docs/foe-habits-spec.md): what a foe does every time it is met.
 * A habit only switches on once the hero owns the armor that answers it, and it only ever touches
 * the fight, never the verses or the questions.
 */
export const HABIT_IDS = ['charge', 'burn'] as const;
export type HabitId = (typeof HABIT_IDS)[number];

/**
 * One foe turn. `charge` gathers strength without attacking; the `strike` after it lands hard;
 * `stunned` is a turn lost to the Sling.
 */
export type MoveId = 'hit' | 'burn' | 'charge' | 'strike' | 'stunned';

/** The armor a hero must own before a habit is used against them. */
const HABIT_NEEDS: Record<HabitId, SpecialId> = { charge: 'shield', burn: 'shield' };

/**
 * The foe as it fights this hero: its habit (and a boss's strike) with the health to go with it,
 * or, without the armor that answers the habit, a plain hitter. A boss stays a boss either way:
 * the Sling only weakens it.
 */
export function readyFoe<F extends FoeSpec>(foe: F, owned: ReadonlySet<SpecialId>): F {
  const partner = foe.partner ? { partner: readyFoe(foe.partner, owned) } : {};
  if (!foe.habit || !owned.has(HABIT_NEEDS[foe.habit]))
    return { ...foe, ...partner, habit: undefined };
  const health = foe.boss
    ? TUNING.habits.bossHealth
    : foe.habit === 'charge'
      ? TUNING.habits.chargeHealth
      : 1;
  return { ...foe, ...partner, maxHp: Math.round(foe.maxHp * health) };
}

/** What a foe (from `readyFoe`) does on its nth turn, counting from 0. */
export function moveOf(foe: FoeSpec, turn: number): MoveId {
  if (!foe.habit) return 'hit';
  const cycle: readonly MoveId[] =
    foe.habit === 'charge'
      ? ['charge', 'strike']
      : foe.boss
        ? [foe.habit, 'charge', 'strike']
        : [foe.habit];
  return cycle[turn % cycle.length] as MoveId;
}

/** How hard a move hits, as a multiple of the foe's attack. */
export function movePower(foe: FoeSpec, move: MoveId): number {
  const t = TUNING.habits;
  switch (move) {
    case 'hit':
      return 1;
    case 'burn':
      return t.burnHit;
    case 'charge':
    case 'stunned':
      return 0;
    case 'strike':
      return foe.boss && foe.habit === 'charge' ? t.stormBossStrike : t.strike;
  }
}

/** Damage each burn tick does after a hit from this foe. */
export const burnTick = (foe: FoeSpec): number =>
  Math.max(1, Math.round(foe.attack * TUNING.habits.burnTick));

/** The habits to explain when this foe is first met: its own, and the charge a boss adds. */
export function habitsShown(foe: FoeSpec): HabitId[] {
  if (!foe.habit) return [];
  return foe.boss && foe.habit !== 'charge' ? [foe.habit, 'charge'] : [foe.habit];
}
