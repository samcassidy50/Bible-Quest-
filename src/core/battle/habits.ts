import { TUNING } from './tuning';
import type { FoeSpec, SpecialId } from './types';

/**
 * Foe habits (docs/DESIGN.md §2.4, docs/foe-habits-spec.md): what a foe does every time it is met.
 * A habit only switches on once the hero owns the armor that answers it, and it only ever touches
 * the fight, never the verses or the questions.
 */
export const HABIT_IDS = ['charge', 'burn', 'drain'] as const;
export type HabitId = (typeof HABIT_IDS)[number];

/**
 * A guard is always up instead of taking a turn, so a foe can have one as well as a habit.
 * `armor`: a second bar that the Attack and the Shield's hit must wear down before they reach its
 * health; the Sword and the ultimate go past it. `thorns`: a Sword hit that does not defeat the
 * foe hurts the hero back.
 */
export const GUARD_IDS = ['armor', 'thorns'] as const;
export type GuardId = (typeof GUARD_IDS)[number];

/**
 * One foe turn. `charge` gathers strength without attacking; the `strike` after it lands hard;
 * a `drain` heals the foe by the damage it does; `stunned` is a turn lost to the Sling.
 */
export type MoveId = 'hit' | 'burn' | 'drain' | 'charge' | 'strike' | 'stunned';

/** The armor a hero must own before a habit is used against them. */
const HABIT_NEEDS: Record<HabitId | GuardId, SpecialId> = {
  charge: 'shield',
  burn: 'shield',
  drain: 'shield',
  armor: 'sword',
  thorns: 'sword',
};

/** Boss habits that take turns with a charge and a strike; the others keep to their own move. */
const BOSS_CHARGES: ReadonlySet<HabitId> = new Set<HabitId>(['burn']);

/**
 * The foe as it fights this hero: its habit (and a boss's strike) and guard, with the health to go
 * with them, or, without the armor that answers them, a plain hitter. A boss stays a boss either
 * way: the Sling only weakens it.
 */
export function readyFoe<F extends FoeSpec>(foe: F, owned: ReadonlySet<SpecialId>): F {
  const partner = foe.partner ? { partner: readyFoe(foe.partner, owned) } : {};
  const on = <T extends HabitId | GuardId>(id: T | undefined): T | undefined =>
    id && owned.has(HABIT_NEEDS[id]) ? id : undefined;
  const habit = on(foe.habit);
  const guard = on(foe.guard);
  const maxHp = Math.round(foe.maxHp * healthOf(habit, guard, Boolean(foe.boss)));
  return { ...foe, ...partner, habit, guard, maxHp };
}

/** How much more health a foe gets, so that what it does is seen but its fight does not drag. */
function healthOf(habit: HabitId | undefined, guard: GuardId | undefined, boss: boolean): number {
  // A plain hitter gets none; armor and draining already make a fight longer.
  if ((!habit && !guard) || guard === 'armor' || habit === 'drain') return 1;
  if (boss) return TUNING.habits.bossHealth;
  return habit === 'charge' ? TUNING.habits.chargeHealth : 1;
}

/** What a foe (from `readyFoe`) does on its nth turn, counting from 0. */
export function moveOf(foe: FoeSpec, turn: number): MoveId {
  if (!foe.habit) return 'hit';
  const cycle: readonly MoveId[] =
    foe.habit === 'charge'
      ? ['charge', 'strike']
      : foe.boss && BOSS_CHARGES.has(foe.habit)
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
    case 'drain':
      return t.drainHit;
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

/** What to explain when this foe is first met: its habit, the charge a boss adds, and its guard. */
export function habitsShown(foe: FoeSpec): (HabitId | GuardId)[] {
  const habits: HabitId[] = !foe.habit
    ? []
    : foe.boss && BOSS_CHARGES.has(foe.habit)
      ? [foe.habit, 'charge']
      : [foe.habit];
  return foe.guard ? [...habits, foe.guard] : habits;
}
