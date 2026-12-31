import { describe, expect, it } from 'vitest';
import { BattleEngine } from '../../src/core/battle/BattleEngine';
import { habitsShown } from '../../src/core/battle/habits';
import { TUNING } from '../../src/core/battle/tuning';
import type { BattleConfig, FoeSpec } from '../../src/core/battle/types';
import { FOE_FAMILY, guardFor, habitFor } from '../../src/core/content/foeFamilies';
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
function round(e: BattleEngine, action: 'attack' | 'shield' | 'sword' = 'attack', correct = true) {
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

describe('life drain', () => {
  // Attack 20 at three quarters: a hit of 15.
  const drainer = (patch: Partial<FoeSpec> = {}) =>
    foe({ habit: 'drain', maxHp: 100, attack: 20, ...patch });
  const hit = 20 * H.drainHit;

  it('heals the foe by all the damage its hit does', () => {
    const e = fight([drainer()]);
    expect(e.nextMove).toBe('drain');
    expect(round(e).foe).toMatchObject({ move: 'drain', damage: hit, healed: hit });
    expect(e.foeHp).toBe(70 + hit);
    expect(e.heroHp).toBe(100 - hit);
  });

  it('never heals above full health', () => {
    const e = fight([drainer()]);
    expect(round(e, 'attack', false).foe).toMatchObject({ damage: hit, healed: 10 });
    expect(e.foeHp).toBe(100);
  });

  it('a block stops the damage and the healing', () => {
    const e = fight([drainer()]);
    expect(round(e, 'shield').foe).toMatchObject({ blocked: true, damage: 0, healed: 0 });
    expect(e.foeHp).toBe(90); // only the Shield's own hit
  });

  it('heals the foe of a pair that did the draining', () => {
    const e = fight([foe({ attack: 1, partner: drainer({ id: 'b' }) })]);
    e.setTarget('back');
    round(e); // the front one hits
    expect(e.backFoeHp).toBe(70);
    e.setTarget('front');
    expect(round(e).foe).toMatchObject({ attacker: 'back', healed: hit });
    expect(e.backFoeHp).toBe(70 + hit);
  });

  it('a boss only drains: no charge, and no extra health', () => {
    const e = fight([foe({ habit: 'drain', boss: true, attack: 1 })]);
    expect(e.foe.maxHp).toBe(1000);
    expect([1, 2, 3].map(() => round(e).foe.move)).toEqual(['drain', 'drain', 'drain']);
  });
});

describe('armor', () => {
  const ARMED: Partial<BattleConfig> = { unlockedSpecials: ['sword', 'shield'] };
  const full = 10 * H.armor;
  const plated = (patch: Partial<FoeSpec> = {}) => foe({ guard: 'armor', maxHp: 100, ...patch });

  it('is worth one right-answer Attack, and is worn down before health', () => {
    const e = fight([plated()], ARMED);
    expect(e.foeArmor).toBe(full);
    expect(round(e).hero).toMatchObject({ damage: full, armorDamage: full });
    expect([e.foeArmor, e.foeHp]).toEqual([0, 100]);
    expect(round(e).hero).toMatchObject({ damage: 30, armorDamage: 0 });
    expect(e.foeHp).toBe(70);
  });

  it('wrong answers and the Shield wear it down too, and what is left over reaches health', () => {
    const e = fight([plated()], ARMED);
    expect(round(e, 'attack', false).hero.armorDamage).toBe(10);
    expect(round(e, 'shield').hero.armorDamage).toBe(10);
    expect([e.foeArmor, e.foeHp]).toEqual([10, 100]);
    expect(round(e).hero).toMatchObject({ damage: 30, armorDamage: 10 });
    expect([e.foeArmor, e.foeHp]).toEqual([0, 80]);
  });

  it('the Sword and the ultimate go past it and leave it as it was', () => {
    const e = fight([plated()], { ...ARMED, startingFaith: TUNING.faith.max });
    expect(e.choose('ultimate')).toMatchObject({ damage: 50, armorDamage: 0 });
    expect([e.foeArmor, e.foeHp]).toEqual([full, 50]);
    e.enemyTurn();
    expect(round(e, 'sword').hero).toMatchObject({ damage: 40, armorDamage: 0 });
    expect([e.foeArmor, e.foeHp]).toEqual([full, 10]);
    e.choose('sword');
    expect(e.answer(true)).toMatchObject({ victory: true }); // it fell with its armor on
  });

  it('comes with a habit, and gives no extra health', () => {
    const rhino = plated({ habit: 'charge', boss: true });
    const e = fight([rhino], ARMED);
    expect(e.foe).toMatchObject({ maxHp: 100, habit: 'charge', guard: 'armor' });
    expect([round(e).foe.move, round(e).foe.move]).toEqual(['charge', 'strike']);
    // Each waits for its own answer.
    expect(fight([rhino], { unlockedSpecials: ['sword'] }).nextMove).toBe('hit');
    const noSword = fight([rhino]);
    expect(noSword.foeArmor).toBe(0);
    expect(noSword.nextMove).toBe('charge');
    expect(fight([rhino], { ...ARMED, habitsOff: true }).foeArmor).toBe(0);
  });

  it('each foe of a pair, and each new wave, has its own', () => {
    const e = fight([foe({ maxHp: 30, partner: plated() }), plated({ id: 'next' })], ARMED);
    expect([e.foeArmor, e.backFoeArmor]).toEqual([0, full]);
    e.setTarget('back');
    expect(round(e, 'attack', false).hero).toMatchObject({ backDamage: 10, backArmorDamage: 10 });
    e.setTarget('front');
    e.choose('attack');
    expect(e.answer(true).steppedUp).toBe(true);
    expect([e.foeArmor, e.backFoeArmor]).toEqual([full - 10, 0]);
    e.enemyTurn();
    for (let i = 0; i < 3; i++) round(e);
    e.choose('attack');
    expect(e.answer(true).nextWave).toBe(1);
    expect(e.foeArmor).toBe(full);
  });

  it('one-shot hits defeat an armored foe', () => {
    const e = fight([plated()], { ...ARMED, oneShot: true });
    e.choose('attack');
    expect(e.answer(false).victory).toBe(true);
  });
});

describe('thorns', () => {
  const ARMED: Partial<BattleConfig> = { unlockedSpecials: ['sword', 'shield'] };
  const thorny = (patch: Partial<FoeSpec> = {}) => foe({ guard: 'thorns', ...patch });

  it('a Sword hit, right or wrong, hurts the hero by one full hit', () => {
    for (const correct of [true, false]) {
      const e = fight([thorny()], ARMED);
      expect(e.thorny).toBe(true);
      e.choose('sword');
      expect(e.answer(correct)).toMatchObject({ thornDamage: 10, thornsBlocked: false });
      expect(e.heroHp).toBe(90);
    }
  });

  it('the Attack, the Shield and the ultimate are safe', () => {
    const e = fight([thorny()], { ...ARMED, startingFaith: TUNING.faith.max });
    expect(e.choose('ultimate')!.thornDamage).toBe(0);
    e.enemyTurn();
    expect(round(e).hero.thornDamage).toBe(0);
    expect(round(e, 'shield').hero.thornDamage).toBe(0);
  });

  it('a block takes them and is used up', () => {
    const e = fight([thorny()], ARMED);
    round(e, 'shield'); // two blocks, one spent on the foe's hit
    expect(e.blocks).toBe(1);
    e.choose('sword');
    expect(e.answer(true)).toMatchObject({ thornDamage: 0, thornsBlocked: true });
    expect(e.blocks).toBe(0);
  });

  it('a finishing blow sets none off', () => {
    const e = fight([thorny({ maxHp: 40 })], ARMED);
    e.choose('sword');
    expect(e.answer(true)).toMatchObject({ victory: true, thornDamage: 0 });
  });

  it('can defeat the hero on their own action, who can then pray and rise', () => {
    const e = fight([thorny()], { ...ARMED, startingHp: 10 });
    expect(e.heroHp).toBe(10);
    e.choose('sword');
    expect(e.answer(true)).toMatchObject({ defeat: true, victory: false, thornDamage: 10 });
    expect(e.phase).toBe('DEFEAT');
    expect(e.isOver).toBe(true);
    e.revive();
    expect(e.heroHp).toBe(100);
  });

  it('a sweep sets off only the thorny foes of a pair it leaves standing', () => {
    const both = fight([thorny({ partner: thorny({ id: 'b', attack: 5 }) })], ARMED);
    both.choose('sword');
    expect(both.answer(true).thornDamage).toBe(15);
    const one = fight([thorny({ maxHp: 40, partner: foe({ id: 'b' }) })], ARMED);
    one.choose('sword');
    expect(one.answer(true)).toMatchObject({ steppedUp: true, thornDamage: 0 });
    expect(one.thorny).toBe(false);
  });

  it('wait for the Sword; a boss has them with the boss health and never charges', () => {
    expect(fight([thorny()]).thorny).toBe(false);
    const e = fight([thorny({ boss: true, attack: 1 })], ARMED);
    expect(e.foe.maxHp).toBe(1000 * H.bossHealth);
    expect([1, 2, 3].map(() => round(e).foe.move)).toEqual(['hit', 'hit', 'hit']);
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

  it('give looks their own drain, armor or thorns, unless the encounter names something', () => {
    expect(habitFor('slime-blue', undefined, true)).toBe('drain');
    for (const s of ['rock-rhino', 'stone-golem', 'leaf-wisp', 'chain-snarl'] as const)
      expect(guardFor(s), s).toBe('armor');
    expect(guardFor('thorn-plant')).toBe('thorns');
    expect(guardFor('gust')).toBeUndefined();
    expect(guardFor(undefined)).toBeUndefined();
    expect(guardFor('rock-rhino', 'none')).toBeUndefined();
    expect(guardFor('rock-rhino', 'charge')).toBeUndefined();
    expect(guardFor('gust', 'armor')).toBe('armor');
    expect(habitFor('gust', 'armor')).toBeUndefined();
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
    expect(shown({ habit: 'drain', boss: true })).toEqual(['drain']);
  });

  it('a guard has its own card, after the habit', () => {
    const e = fight([foe({ habit: 'charge', guard: 'armor' })], {
      unlockedSpecials: ['sword', 'shield'],
    });
    expect(habitsShown(e.foe)).toEqual(['charge', 'armor']);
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
