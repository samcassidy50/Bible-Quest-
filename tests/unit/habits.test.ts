import { describe, expect, it } from 'vitest';
import { BattleEngine } from '../../src/core/battle/BattleEngine';
import { habitsShown } from '../../src/core/battle/habits';
import { TUNING } from '../../src/core/battle/tuning';
import type { BattleConfig, FoeSpec } from '../../src/core/battle/types';
import { FOE_FAMILY, habitFor } from '../../src/core/content/foeFamilies';
import { FOE_SPRITES } from '../../src/core/content/schema';
import { loadSave, markHabitsSeen, newSave } from '../../src/core/progress/progress';
import { createRng, type Rng } from '../../src/core/rng';
import { ENCOUNTERS } from '../../src/content';
import { oneWave } from './fixtures';

/** next() = 0.5 ⇒ no damage variance, so numbers are exact. */
const flat: Rng = { ...createRng(1), next: () => 0.5 };
const H = TUNING.habits;

const foe = (patch: Partial<FoeSpec>): FoeSpec => ({
  id: 'foe',
  name: 'Foe',
  maxHp: 1000,
  attack: 10,
  ...patch,
});

function fight(waves: FoeSpec[], patch: Partial<BattleConfig> = {}): BattleEngine {
  const e = new BattleEngine(oneWave({ waves, unlockedSpecials: ['shield'], ...patch }), flat);
  e.start();
  return e;
}

/** One round: the hero attacks (rightly by default), then the foe's turn. */
function round(e: BattleEngine, action: 'attack' | 'shield' = 'attack', correct = true) {
  e.choose(action);
  const hero = e.answer(correct);
  return { hero, foe: e.enemyTurn() };
}

describe('charge, then strike', () => {
  it('gathers for a turn, then lands a big hit, and shows each move beforehand', () => {
    const e = fight([foe({ habit: 'charge' })]);
    expect(e.nextMove).toBe('charge');
    expect(round(e).foe).toMatchObject({ move: 'charge', damage: 0, blocked: false });
    expect(e.nextMove).toBe('strike');
    expect(round(e).foe).toMatchObject({ move: 'strike', damage: 10 * H.strike });
    expect(e.nextMove).toBe('charge');
  });

  it('one block stops the whole strike, and charging uses none', () => {
    const e = fight([foe({ habit: 'charge' })]);
    expect(round(e, 'shield', false).foe.move).toBe('charge');
    expect(e.blocks).toBe(1);
    expect(round(e).foe).toMatchObject({ move: 'strike', damage: 0, blocked: true });
    expect(e.heroHp).toBe(100);
  });
});

describe('burn', () => {
  const tick = 10 * H.burnTick;

  it('a hit burns after each of the next two hero actions, then stops', () => {
    // The second foe only hits, so nothing sets the burn again.
    const e = fight([foe({ habit: 'burn', maxHp: 60 }), foe({ id: 'next' })]);
    const first = round(e);
    expect(first.hero.burned).toBe(0);
    expect(first.foe).toMatchObject({ move: 'burn', damage: 10 * H.burnHit, burning: true });
    expect(e.burnTicks).toBe(2);

    // The action that defeats the foe burns too, and the rest carries into the next fight.
    e.choose('attack');
    expect(e.answer(true)).toMatchObject({ foeDefeated: true, nextWave: 1, burned: tick });
    expect(e.burnTicks).toBe(1);
    expect(round(e).hero.burned).toBe(tick);
    expect(e.burnTicks).toBe(0);
    expect(round(e).hero.burned).toBe(0);
  });

  it('another burning hit starts it again rather than adding up', () => {
    const e = fight([foe({ habit: 'burn' })]);
    round(e);
    expect(round(e).hero.burned).toBe(tick);
    expect(e.burnTicks).toBe(H.burnTicks);
    expect(round(e).hero.burned).toBe(tick);
  });

  it('a blocked hit does not burn', () => {
    const e = fight([foe({ habit: 'burn' })]);
    expect(round(e, 'shield').foe).toMatchObject({ blocked: true, burning: false });
    expect(e.burnTicks).toBe(0);
  });

  it('never takes the last health, and ends with the battle', () => {
    const hero = { maxHp: 10 * H.burnHit + 1, attack: 10 };
    const low = fight([foe({ habit: 'burn' })], { hero });
    round(low);
    expect(low.heroHp).toBe(1);
    low.choose('attack');
    expect(low.answer(true).burned).toBe(0);
    expect(low.heroHp).toBe(1);
    expect(low.enemyTurn().defeat).toBe(true);
    expect(low.burnTicks).toBe(0);

    const won = fight([foe({ habit: 'burn', maxHp: 60 })]);
    round(won);
    won.choose('attack');
    expect(won.answer(true)).toMatchObject({ victory: true, burned: 0 });
    expect(won.burnTicks).toBe(0);
  });

  it('burns after the ultimate as well', () => {
    const e = fight([foe({ habit: 'burn' })], { startingFaith: TUNING.faith.max });
    round(e);
    expect(e.choose('ultimate')!.burned).toBe(tick);
  });
});

describe('bosses', () => {
  const moves = (e: BattleEngine, n: number) => Array.from({ length: n }, () => round(e).foe.move);

  it('add a charge and a strike to the family habit', () => {
    const e = fight([foe({ habit: 'burn', boss: true, attack: 1 })]);
    expect(moves(e, 6)).toEqual(['burn', 'charge', 'strike', 'burn', 'charge', 'strike']);
  });

  it('a storm boss keeps its own cycle but strikes harder', () => {
    const e = fight([foe({ habit: 'charge', boss: true })]);
    expect(round(e).foe.move).toBe('charge');
    expect(round(e).foe.damage).toBe(10 * H.stormBossStrike);
  });

  it('is the last foe of every passage, and only that one', () => {
    for (const e of ENCOUNTERS)
      expect(
        e.waves.map((w) => Boolean(w.boss)),
        e.id,
      ).toEqual(e.waves.map((_, i) => i === e.waves.length - 1));
  });
});

describe('switching habits on', () => {
  const stormy = [foe({ habit: 'charge', boss: true, maxHp: 80 })];

  it('waits until the hero owns the Shield: until then the foe is a plain hitter', () => {
    const e = fight(stormy, { unlockedSpecials: ['sword'] });
    expect(e.nextMove).toBe('hit');
    expect(e.foe.maxHp).toBe(80);
    expect(round(e).foe).toMatchObject({ move: 'hit', damage: 10 });
    expect(habitsShown(e.foe)).toEqual([]);
  });

  it('gives the foe the health to show its habit', () => {
    expect(fight(stormy).foe.maxHp).toBe(Math.round(80 * H.bossHealth));
    expect(fight([foe({ habit: 'charge', maxHp: 50 })]).foeHp).toBe(
      Math.round(50 * H.chargeHealth),
    );
    expect(fight([foe({ habit: 'burn', maxHp: 50 })]).foeHp).toBe(50);
  });

  it('can be turned off, and a foe without a habit is never changed', () => {
    expect(fight(stormy, { habitsOff: true }).nextMove).toBe('hit');
    expect(fight([foe({ boss: true, maxHp: 80 })]).foe.maxHp).toBe(80);
  });
});

describe('pairs', () => {
  it('each foe keeps its own cycle, also when the back one steps up', () => {
    const e = fight([foe({ habit: 'charge', maxHp: 200, partner: foe({ habit: 'burn' }) })], {
      hero: { maxHp: 500, attack: 10 },
    });
    expect([e.nextMove, e.backNextMove]).toEqual(['charge', 'burn']);
    expect(round(e).foe).toMatchObject({ attacker: 'front', move: 'charge' });
    expect([e.nextMove, e.backNextMove]).toEqual(['strike', 'burn']);
    expect(round(e).foe).toMatchObject({ attacker: 'back', move: 'burn' });
    expect(e.nextMove).toBe('strike');
  });

  it('the foe that steps up goes on with its own next move', () => {
    const e = fight([foe({ maxHp: 60, partner: foe({ id: 'b', habit: 'charge' }) })]);
    round(e); // front
    e.setTarget('back');
    round(e); // back charges
    expect(e.backNextMove).toBe('strike');
    e.setTarget('front');
    e.choose('attack');
    expect(e.answer(true).steppedUp).toBe(true);
    expect(e.backNextMove).toBeNull();
    expect(e.enemyTurn().move).toBe('strike');
  });
});

describe('families', () => {
  it('every foe look has one', () => {
    for (const s of FOE_SPRITES) expect(FOE_FAMILY[s], s).toBeTruthy();
  });

  it('decide the habit unless the encounter names one', () => {
    expect(habitFor('gust')).toBe('charge');
    expect(habitFor('slime-lava')).toBe('burn');
    expect(habitFor('shade-wisp')).toBeUndefined();
    expect(habitFor(undefined)).toBeUndefined();
    expect(habitFor('gust', 'none')).toBeUndefined();
    expect(habitFor('shade-wisp', 'burn')).toBe('burn');
  });

  it('make the big bruisers charge, and shadows and vipers only as bosses', () => {
    for (const s of ['rock-rhino', 'grain-scarab', 'wave', 'deluge', 'surf-wisp'] as const)
      expect(habitFor(s), s).toBe('charge');
    for (const s of ['shade-wisp', 'viper'] as const) {
      expect(habitFor(s), s).toBeUndefined();
      expect(habitFor(s, undefined, true), s).toBe('charge');
    }
    expect(habitFor('hissling', undefined, true)).toBeUndefined();
  });
});

describe('habit cards', () => {
  it('a boss also shows the charge it adds, but not twice', () => {
    const shown = (f: Partial<FoeSpec>) => habitsShown(fight([foe(f)]).foe);
    expect(shown({ habit: 'burn' })).toEqual(['burn']);
    expect(shown({ habit: 'burn', boss: true })).toEqual(['burn', 'charge']);
    expect(shown({ habit: 'charge', boss: true })).toEqual(['charge']);
  });

  it('are remembered in the save, and older saves load without them', () => {
    const seen = markHabitsSeen(newSave(), ['burn']);
    expect(seen.habitsSeen).toEqual(['burn']);
    expect(markHabitsSeen(seen, ['burn'])).toBe(seen);
    const old: Record<string, unknown> = { ...newSave(), introSeen: true };
    delete old.habitsSeen;
    expect(loadSave(JSON.stringify(old))).toMatchObject({ introSeen: true, habitsSeen: [] });
  });
});
