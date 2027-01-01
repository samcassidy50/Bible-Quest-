import { describe, expect, it } from 'vitest';
import { ENCOUNTERS, RUNE_SOURCES, TRIALS } from '../../src/content';
import { playCampaign, setupFor, winPassage, type World } from '../../src/core/balance/campaign';
import {
  ACTIONS,
  playPassage,
  scoreOf,
  type PassageSetup,
  type Picker,
} from '../../src/core/balance/passage';
import { forkGame, plain, planner, sensible, tapper } from '../../src/core/balance/players';
import { BattleEngine } from '../../src/core/battle/BattleEngine';
import { runeLoadout, type BlessingKind } from '../../src/core/battle/runes';
import { newSave } from '../../src/core/progress/progress';
import { ownedRunes } from '../../src/core/progress/runes';
import { createRng } from '../../src/core/rng';
import { oneWave } from './fixtures';

/**
 * The balance bot (docs/DESIGN.md §8.4) and the guard rails it sets: nothing the hero earns may be
 * useless, and no one thing may be the only answer. The full report is scripts/balance/report.ts.
 */
const world: World = { encounters: ENCOUNTERS, sources: RUNE_SOURCES, trials: TRIALS };
const setups = (() => {
  let save = newSave();
  return ENCOUNTERS.map((e) => {
    const setup = setupFor(save, e, world);
    save = winPassage(save, e, world);
    return { id: e.id, setup };
  });
})();
const egypt = setups.filter((s) => s.setup.specials.includes('sling')).map((s) => s.setup);
const mean = (a: readonly number[]) => a.reduce((s, x) => s + x, 0) / a.length;
const play = (list: readonly PassageSetup[], accuracy: number, pick: Picker, n: number) =>
  list.flatMap((setup, i) =>
    Array.from({ length: n }, (_, k) =>
      playPassage(setup, { accuracy, orbRate: 0.8 }, pick, i * 7_001 + k * 13 + 1),
    ),
  );
const winShare = (rs: { victory: boolean }[]) => mean(rs.map((r) => (r.victory ? 1 : 0)));

describe('the balance bot', () => {
  it('plays the same passage the same way for a seed', () => {
    const s = egypt[0]!;
    const skill = { accuracy: 0.5, orbRate: 0.8 };
    for (const pick of [tapper, plain, sensible, planner(4)])
      expect(playPassage(s, skill, pick, 7)).toEqual(playPassage(s, skill, pick, 7));
  });

  it('imagines without touching the real fight', () => {
    const engine = new BattleEngine(oneWave({ unlockedSpecials: ['sword'] }), createRng(1));
    engine.start();
    const game = { engine, readings: [], thoughts: createRng(2) };
    const copy = forkGame(game, 3);
    copy.engine.choose('sword');
    copy.engine.answer(true);
    expect(copy.engine.foeHp).toBeLessThan(engine.foeHp);
    expect(engine.phase).toBe('HERO_CHOOSE');
    expect(engine.energy).toBe(10);
  });

  it('counts only what a player used, and leaves out what it was told to', () => {
    const rs = play(egypt.slice(0, 6), 0.6, planner(4, ['shield']), 2);
    for (const r of rs) {
      expect(r.used.shield).toBe(0);
      expect(ACTIONS.reduce((n, a) => n + r.used[a], 0)).toBe(r.turns);
    }
  });

  it('plays the whole campaign, earning, forging and wearing blessings', () => {
    const skill = { accuracy: 0.6, orbRate: 0.8 };
    const { logs, save } = playCampaign(world, skill, sensible, 1, (r) => r.tier);
    expect(logs.map((l) => l.id)).toEqual(ENCOUNTERS.map((e) => e.id));
    expect(logs.every((l) => l.tries.at(-1)!.victory)).toBe(true);
    const worn = ownedRunes(save, RUNE_SOURCES).filter((r) => r.slot);
    expect(worn).toHaveLength(8);
    expect(worn.some((r) => r.tier === 3)).toBe(true);
    expect(playCampaign(world, skill, sensible, 1).save.forged).toEqual([]);
  });
});

describe('balance: the real road', () => {
  it('starts gently: even at 30% the first passages are won more often than not', () => {
    for (const { id, setup } of setups.slice(0, 5))
      expect(winShare(play([setup], 0.3, sensible, 400)), id).toBeGreaterThan(0.6);
  });

  it('never blocks a player who gets 45% right', () => {
    for (const { id, setup } of setups)
      expect(winShare(play([setup], 0.45, sensible, 100)), id).toBeGreaterThan(0.85);
  });
});

describe('balance: every action has a use', () => {
  const rs = play(egypt, 0.6, planner(8), 3);
  it.each(ACTIONS)('a player who thinks ahead uses: %s', (action) => {
    const offered = rs.filter((r) => r.offered[action] > 0);
    const using = offered.filter((r) => r.used[action] > 0).length / offered.length;
    console.info(`[balance] ${action} used in ${Math.round(100 * using)}% of passages offering it`);
    expect(using).toBeGreaterThan(0.33);
  });
});

describe('balance: blessings are worth about the same', () => {
  it('no plain blessing is worth much more or less than the others', () => {
    const worth = (kind?: BlessingKind) => {
      const loadout = runeLoadout(kind ? [kind] : []);
      const list = egypt.map((s) => ({ ...s, loadout }));
      return mean([0.3, 0.45].map((a) => mean(play(list, a, sensible, 60).map(scoreOf))));
    };
    const none = worth();
    const kinds = [
      'might',
      'zeal',
      'life',
      'guard',
      'mending',
      'renewal',
      'haste',
      'peace',
    ] as const;
    const gains = kinds.map((k) => 100 * (worth(k) - none));
    console.info(`[balance] ${kinds.map((k, i) => `${k} ${gains[i]!.toFixed(1)}`).join('  ')}`);
    const typical = mean(gains);
    for (const [i, k] of kinds.entries()) {
      expect(gains[i], k).toBeGreaterThan(typical * 0.4);
      expect(gains[i], k).toBeLessThan(typical * 2);
    }
  });
});
