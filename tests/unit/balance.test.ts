import { afterEach, describe, expect, it } from 'vitest';
import { pickAction, simulateBattle, winRate } from '../../src/core/battle/simulate';
import type { BlockGrade } from '../../src/core/battle/block';
import { BattleEngine } from '../../src/core/battle/BattleEngine';
import type { SpecialId } from '../../src/core/battle/types';
import { createRng } from '../../src/core/rng';
import { avgHpLeft, oneWave, threeWaves } from './fixtures';
import { ENCOUNTERS } from '../../src/content';
import { HERO_BASE } from '../../src/core/battle/hero';

/**
 * Balance simulation (docs/DESIGN.md §8.4). Targets for a full 3-wave encounter:
 *   ~60% accuracy wins ≥ 80% of the time, 90% accuracy wins ~always,
 *   and struggling players (30%) still win sometimes. Specials must help, not be required.
 */
// The simulations never pause by themselves; without a breath between tests the worker cannot answer
// Vitest for over a minute, which fails the run although every test passes.
afterEach(() => new Promise<void>((done) => setTimeout(done, 0)));

const RUNS = 2_000;
const ALL: SpecialId[] = ['sword', 'shield', 'breastplate', 'sandals'];

describe('balance: 3-wave encounter', () => {
  const report: Record<string, string> = {};

  for (const [label, specials] of [
    ['no orbs', [] as SpecialId[]],
    ['all orbs', ALL],
  ] as const) {
    it(`meets win-rate targets with ${label}`, () => {
      const config = threeWaves({ unlockedSpecials: specials });
      const r30 = winRate(config, 0.3, RUNS);
      const r60 = winRate(config, 0.6, RUNS);
      const r90 = winRate(config, 0.9, RUNS);
      report[label] = `30%: ${pct(r30)}  60%: ${pct(r60)}  90%: ${pct(r90)}`;
      console.info(`[balance] ${label.padEnd(8)} ${report[label]}`);

      expect(r60).toBeGreaterThanOrEqual(0.8);
      expect(r90).toBeGreaterThanOrEqual(0.98);
      expect(r30).toBeGreaterThan(0.05);
    });
  }

  it('collecting orbs makes the fight easier at every accuracy', () => {
    // Win rates are near 100% either way now fights are short, so compare HP left at the end.
    for (const acc of [0.3, 0.6]) {
      const without = avgHpLeft(threeWaves(), acc, RUNS);
      const withAll = avgHpLeft(threeWaves({ unlockedSpecials: ALL }), acc, RUNS);
      expect(withAll).toBeGreaterThan(without);
    }
  });

  // A passage has 6 questions; a fight at 60% should end before they run out.
  it('fights stay short (median 3–6 hero turns at 60% accuracy)', () => {
    const turns = Array.from(
      { length: 501 },
      (_, i) => simulateBattle(threeWaves(), 0.6, i + 1).turns,
    ).sort((a, b) => a - b);
    const median = turns[250] as number;
    expect(median).toBeGreaterThanOrEqual(3);
    expect(median).toBeLessThanOrEqual(6);
  });
});

describe('balance: real encounters (no orbs)', () => {
  // `$id` names each test by its encounter; `%s` would also append the whole object to the name.
  it.each(ENCOUNTERS)('$id meets the 60% / 90% targets', (e) => {
    const config = { hero: HERO_BASE, waves: e.waves, unlockedSpecials: [] };
    const r60 = winRate(config, 0.6, RUNS);
    const r90 = winRate(config, 0.9, RUNS);
    console.info(`[balance] ${e.id} 60%: ${pct(r60)}  90%: ${pct(r90)}`);
    expect(r60).toBeGreaterThanOrEqual(0.8);
    expect(r90).toBeGreaterThanOrEqual(0.98);
  });
});

describe('balance: tap to block', () => {
  const average = (accuracy: number, guard: BlockGrade) =>
    ENCOUNTERS.reduce(
      (sum, e) =>
        sum +
        winRate({ hero: HERO_BASE, waves: e.waves, unlockedSpecials: [] }, accuracy, 200, guard),
      0,
    ) / ENCOUNTERS.length;

  it('helps a struggling player', () => {
    expect(average(0.3, 'good')).toBeGreaterThan(average(0.3, 'none'));
    expect(average(0.3, 'perfect')).toBeGreaterThan(average(0.3, 'good'));
  });

  it('never replaces the questions: perfect blocks with every answer wrong rarely win', () => {
    expect(average(0, 'perfect')).toBeLessThan(0.1);
  });
});

describe('balance: foes take 2–3 hits', () => {
  // Answering every question right with a plain attack: minions fall to 2 hits, bosses to 3
  // (a pair of foes to 1 each), so a passage averages 2–3 hits per foe.
  it.each(ENCOUNTERS)('$id', (e) => {
    for (let seed = 1; seed <= 50; seed++) {
      const r = simulateBattle({ hero: HERO_BASE, waves: e.waves, unlockedSpecials: [] }, 1, seed);
      expect(r.victory).toBe(true);
      const perFoe = r.turns / e.waves.length;
      expect(perFoe).toBeGreaterThanOrEqual(2);
      expect(perFoe).toBeLessThanOrEqual(3);
    }
  });
});

describe('balance: foe habits', () => {
  // The hardest case: the hero owns the armor that switches the habits on, but has no energy for it.
  const armed = (e: (typeof ENCOUNTERS)[number]) => ({
    hero: HERO_BASE,
    waves: e.waves,
    unlockedSpecials: ['sword', 'shield'] as SpecialId[],
  });
  const withHabits = ENCOUNTERS.filter((e) => e.waves.some((w) => w.habit || w.guard));

  it.each(withHabits)('$id meets the targets with habits on', (e) => {
    expect(winRate(armed(e), 0.6, RUNS)).toBeGreaterThanOrEqual(0.8);
    expect(winRate(armed(e), 0.9, RUNS)).toBeGreaterThanOrEqual(0.98);
    expect(winRate(armed(e), 0.3, RUNS)).toBeGreaterThan(0.05);
  });

  it('keeps the average difficulty where it was without habits', () => {
    const mean = (habitsOff: boolean) =>
      withHabits.reduce((sum, e) => sum + winRate({ ...armed(e), habitsOff }, 0.6, 500), 0) /
      withHabits.length;
    expect(Math.abs(mean(false) - mean(true))).toBeLessThan(0.05);
  }, 30_000);

  // Armor adds one Attack for a hero without energy for the Sword; a drain wins back about one.
  it('a charging foe takes 3 right answers, a boss with a habit 4–5, others 2–3', () => {
    for (const e of withHabits)
      for (const w of e.waves)
        for (let seed = 1; seed <= 30; seed++) {
          const { turns } = simulateBattle({ ...armed(e), waves: [w] }, 1, seed);
          if (w.partner) continue;
          const want =
            !w.habit && !w.guard
              ? [2, 3]
              : w.boss
                ? w.guard === 'armor' || w.habit === 'drain'
                  ? [4, 5]
                  : [4, 4]
                : w.habit === 'charge' || w.guard === 'armor'
                  ? [3, 3]
                  : w.habit === 'drain'
                    ? [2, 3]
                    : [2, 2];
          expect(turns, `${e.id} ${w.id}`).toBeGreaterThanOrEqual(want[0]!);
          expect(turns, `${e.id} ${w.id}`).toBeLessThanOrEqual(want[1]!);
        }
  });
});

describe('auto-play policy', () => {
  it('prefers ultimate, then shield, sword, attack', () => {
    const e = new BattleEngine(oneWave({ unlockedSpecials: ALL, startingFaith: 5 }), createRng(1));
    e.start();
    expect(pickAction(e)).toBe('ultimate');
    const f = new BattleEngine(
      oneWave({ unlockedSpecials: ['sword', 'shield'], startingEnergy: 5 }),
      createRng(1),
    );
    f.start();
    expect(pickAction(f)).toBe('shield');
    f.choose('shield');
    f.answer(true);
    f.enemyTurn(); // 3 energy left, one block still up: enough for the sword
    expect(pickAction(f)).toBe('sword');
    f.choose('sword');
    f.answer(true);
    f.enemyTurn(); // out of energy
    expect(pickAction(f)).toBe('attack');
  });

  it('keeps the Sword from thorns unless a block is up', () => {
    const thorny = { id: 't', name: 'T', maxHp: 500, attack: 10, guard: 'thorns' as const };
    const e = new BattleEngine(
      oneWave({ waves: [thorny], unlockedSpecials: ['sword'], startingEnergy: 10 }),
      createRng(1),
    );
    e.start();
    expect(pickAction(e)).toBe('attack');
    const blocked = new BattleEngine(
      oneWave({ waves: [thorny], unlockedSpecials: ['sword'], startingBlockChance: 1 }),
      createRng(1),
    );
    blocked.start();
    expect(pickAction(blocked)).toBe('sword');
  });

  it('simulateBattle is deterministic for a seed', () => {
    expect(simulateBattle(threeWaves(), 0.6, 42)).toEqual(simulateBattle(threeWaves(), 0.6, 42));
  });
});

const pct = (n: number) => `${Math.round(n * 100)}%`.padStart(4);
