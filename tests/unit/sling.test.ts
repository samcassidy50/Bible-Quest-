import { describe, expect, it } from 'vitest';
import { BattleEngine } from '../../src/core/battle/BattleEngine';
import { HERO_BASE } from '../../src/core/battle/hero';
import { ITEM_IDS } from '../../src/core/battle/runes';
import { pickAction, simulateBattle, winRate } from '../../src/core/battle/simulate';
import { TUNING } from '../../src/core/battle/tuning';
import type { ActionId, BattleConfig, FoeSpec, SpecialId } from '../../src/core/battle/types';
import { ownedArmor, newSave } from '../../src/core/progress/progress';
import { createRng, type Rng } from '../../src/core/rng';
import { ENCOUNTERS } from '../../src/content';
import { oneWave } from './fixtures';

/** next() = 0.5 ⇒ no damage variance, so numbers are exact. */
const flat: Rng = { ...createRng(1), next: () => 0.5 };
const H = TUNING.habits;
const S = TUNING.sling;

const foe = (patch: Partial<FoeSpec> = {}): FoeSpec => ({
  id: 'foe',
  name: 'Foe',
  maxHp: 1000,
  attack: 10,
  ...patch,
});

function fight(waves: FoeSpec[], patch: Partial<BattleConfig> = {}): BattleEngine {
  const e = new BattleEngine(
    oneWave({
      waves,
      hero: { maxHp: 500, attack: 10 },
      unlockedSpecials: ['shield', 'sling'],
      ...patch,
    }),
    flat,
  );
  e.start();
  return e;
}

function act(e: BattleEngine, action: Exclude<ActionId, 'ultimate'>, correct = true) {
  e.choose(action);
  return e.answer(correct);
}

function round(e: BattleEngine, action: Exclude<ActionId, 'ultimate'> = 'attack', correct = true) {
  const hero = act(e, action, correct);
  return { hero, foe: e.enemyTurn() };
}

describe('the Sling', () => {
  it('a right answer hits, costs energy and makes the foe miss its next turn', () => {
    const e = fight([foe()]);
    const hero = act(e, 'sling');
    expect(hero).toMatchObject({ damage: 10 * S.powered, stun: 'stunned' });
    expect(e.energy).toBe(10 - TUNING.energy.cost.sling);
    expect(e.nextMove).toBe('stunned');
    expect(e.enemyTurn()).toMatchObject({ move: 'stunned', damage: 0, blocked: false });
    expect(e.heroHp).toBe(500);
    expect(e.nextMove).toBe('hit');
  });

  it('a wrong answer only does a small hit, and still costs the energy', () => {
    const e = fight([foe()]);
    const { hero, foe: turn } = round(e, 'sling', false);
    expect(hero).toMatchObject({ damage: 10 * S.base, stun: null });
    expect(turn).toMatchObject({ move: 'hit', damage: 10 });
    expect(e.energy).toBe(10 - TUNING.energy.cost.sling);
  });

  it('cannot stun the same foe twice in a row: it must take a turn first', () => {
    const e = fight([foe()]);
    round(e, 'sling');
    expect(e.stun).toBe('guarded');
    expect(e.slingReady).toBe(false);
    expect(e.availableActions()).not.toContain('sling');
    expect(() => e.choose('sling')).toThrow(/not available/);
    expect(round(e).foe.damage).toBe(10);
    expect(e.stun).toBe('none');
    expect(e.availableActions()).toContain('sling');
  });

  it('breaks a charge: the foe has to gather its strength again', () => {
    const e = fight([foe({ habit: 'charge' })]);
    expect(round(e).foe.move).toBe('charge');
    expect(e.nextMove).toBe('strike');
    expect(round(e, 'sling').foe.move).toBe('stunned');
    expect(e.nextMove).toBe('charge');
    expect(round(e).foe.move).toBe('charge');
    expect(round(e).foe.move).toBe('strike');
  });

  it('used before the charge, it only puts it off', () => {
    const e = fight([foe({ habit: 'charge' })]);
    expect(round(e, 'sling').foe.move).toBe('stunned');
    expect(round(e).foe.move).toBe('charge');
  });

  it('a stunned turn uses no block', () => {
    const e = fight([foe()]);
    act(e, 'shield');
    e.enemyTurn();
    expect(e.blocks).toBe(1);
    round(e, 'sling');
    expect(e.blocks).toBe(1);
  });

  it('does not stun a foe it defeats, nor the one that comes next', () => {
    const e = fight([foe({ maxHp: 10 }), foe({ id: 'next' })]);
    expect(act(e, 'sling')).toMatchObject({ foeDefeated: true, nextWave: 1, stun: null });
    expect(e.stun).toBe('none');
    expect(e.slingReady).toBe(true);
  });
});

describe('the Sling against a boss', () => {
  it('only weakens its next hit', () => {
    const e = fight([foe({ boss: true })]);
    const { hero, foe: turn } = round(e, 'sling');
    expect(hero.stun).toBe('weakened');
    expect(turn).toMatchObject({ move: 'hit', weakened: true, damage: 10 * S.bossWeaken });
    expect(e.slingReady).toBe(false);
    expect(round(e).foe).toMatchObject({ weakened: false, damage: 10 });
    expect(e.slingReady).toBe(true);
  });

  it('a boss still charges, and it is the strike that is softened', () => {
    const e = fight([foe({ boss: true, habit: 'charge' })]);
    expect(round(e, 'sling').foe).toMatchObject({ move: 'charge', weakened: false });
    expect(e.stun).toBe('weakened');
    expect(e.nextMove).toBe('strike');
    expect(round(e).foe).toMatchObject({
      move: 'strike',
      weakened: true,
      damage: 10 * H.stormBossStrike * S.bossWeaken,
    });
  });

  it('holds with habits off, and before the Shield is owned', () => {
    for (const patch of [{ habitsOff: true }, { unlockedSpecials: ['sling'] as SpecialId[] }]) {
      const e = fight([foe({ boss: true, habit: 'charge' })], patch);
      expect(e.nextMove).toBe('hit');
      expect(act(e, 'sling').stun).toBe('weakened');
    }
  });
});

describe('the Sling against a pair', () => {
  const pair = (maxHp = 60) => fight([foe({ maxHp, partner: foe({ id: 'b' }) })]);

  it('stuns only the foe it is aimed at, on that foe’s own turn', () => {
    const e = pair();
    e.setTarget('back');
    expect(act(e, 'sling')).toMatchObject({
      damage: 0,
      backDamage: 10 * S.powered,
      stun: 'stunned',
    });
    expect([e.nextMove, e.backNextMove]).toEqual(['hit', 'stunned']);
    expect(e.enemyTurn()).toMatchObject({ attacker: 'front', move: 'hit' });
    expect(e.slingReady).toBe(false); // the back foe is still seeing stars
    e.setTarget('front');
    expect(e.slingReady).toBe(true);
    act(e, 'shield');
    expect(e.enemyTurn()).toMatchObject({ attacker: 'back', move: 'stunned' });
  });

  it('a stunned back foe that steps up is still stunned', () => {
    const e = pair(30);
    e.setTarget('back');
    round(e, 'sling'); // the front foe's turn
    e.setTarget('front');
    expect(act(e, 'attack').steppedUp).toBe(true);
    expect([e.stun, e.backStun]).toEqual(['stunned', 'none']);
    expect(e.enemyTurn()).toMatchObject({ foeId: 'b', move: 'stunned' });
  });
});

describe('earning the Sling', () => {
  it('comes with Joseph’s Dreams, and takes no blessings', () => {
    const save = newSave();
    save.completed['gen-118'] = { stars: 3, bestAccuracy: 1 };
    expect(ownedArmor(save, ENCOUNTERS).specials).toEqual(['sling']);
    expect(ITEM_IDS).not.toContain('sling');
  });
});

describe('the Sling in balance', () => {
  const egypt = ENCOUNTERS.filter((e) => Number(e.id.slice(4)) >= 118);
  const config = (e: (typeof ENCOUNTERS)[number]): BattleConfig => ({
    hero: HERO_BASE,
    waves: e.waves,
    unlockedSpecials: ['sword', 'shield', 'sling'],
    startingEnergy: 6,
  });

  it('auto-play answers a coming strike with it', () => {
    const e = fight([foe({ habit: 'charge' })]);
    expect(pickAction(e)).toBe('shield');
    round(e);
    expect(pickAction(e)).toBe('sling');
  });

  it.each(egypt)('$id still meets the targets', (e) => {
    expect(winRate(config(e), 0.6, 500)).toBeGreaterThanOrEqual(0.8);
    expect(winRate(config(e), 0.9, 500)).toBeGreaterThanOrEqual(0.98);
    expect(winRate(config(e), 0.3, 500)).toBeGreaterThan(0.05);
  });

  it('is worth its energy, but guards less well than the Shield', () => {
    // Players who lean on one thing all fight long, at 60% accuracy.
    const leanOn = (id: ActionId) => (e: BattleEngine) => {
      const can = e.availableActions();
      if (can.includes('ultimate')) return 'ultimate';
      return can.includes(id) && (id !== 'shield' || e.blocks === 0) ? id : 'attack';
    };
    const RUNS = 60;
    const hpLeft = (id: ActionId) => {
      let sum = 0;
      for (const e of egypt)
        for (let seed = 1; seed <= RUNS; seed++)
          sum += simulateBattle(config(e), 0.6, seed, leanOn(id)).heroHpLeft;
      return sum / (egypt.length * RUNS);
    };
    const [attack, sling, shield] = [hpLeft('attack'), hpLeft('sling'), hpLeft('shield')];
    console.info(`[balance] HP left: attack ${attack}, sling ${sling}, shield ${shield}`);
    expect(sling).toBeGreaterThan(attack + 5);
    expect(sling).toBeLessThan(shield);
  });
});
