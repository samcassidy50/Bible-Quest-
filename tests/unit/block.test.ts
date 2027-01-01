import { describe, expect, it } from 'vitest';
import { BattleEngine } from '../../src/core/battle/BattleEngine';
import { gradeBlock, softenDamage, timeRing, type BlockGrade } from '../../src/core/battle/block';
import { TUNING } from '../../src/core/battle/tuning';
import { createRng } from '../../src/core/rng';
import { oneWave } from './fixtures';

const { perfectMs, earlyMs, lateMs } = TUNING.block;

describe('gradeBlock', () => {
  it('is perfect close to the ring closing, on either side', () => {
    for (const t of [0, -perfectMs, perfectMs]) expect(gradeBlock(t)).toBe('perfect');
  });

  it('is good a little early, or late but before the blow lands', () => {
    expect(gradeBlock(-perfectMs - 1)).toBe('good');
    expect(gradeBlock(-earlyMs)).toBe('good');
    expect(gradeBlock(lateMs)).toBe('good');
  });

  it('is nothing when far too early or after the blow', () => {
    expect(gradeBlock(-earlyMs - 1)).toBe('none');
    expect(gradeBlock(lateMs + 1)).toBe('none');
  });

  it('easy blocking makes any tap before the blow at least good', () => {
    expect(gradeBlock(-1_400, true)).toBe('good');
    expect(gradeBlock(0, true)).toBe('perfect');
    expect(gradeBlock(lateMs + 1, true)).toBe('none');
  });
});

describe('timeRing', () => {
  const { ringMs, learnRingMs } = TUNING.block;

  it('closes at the same pace for quick and slow attacks, just before the blow', () => {
    for (const blowMs of [180, 810, ringMs, 1_400])
      for (const learning of [false, true]) {
        const t = timeRing(blowMs, learning);
        expect(t.leadMs).toBe((learning ? learnRingMs : ringMs) - lateMs);
        // Shown `delayMs` in, closed `leadMs` later: always `lateMs` before the blow lands.
        expect(t.holdMs + blowMs - (t.delayMs + t.leadMs)).toBe(lateMs);
      }
  });

  it('holds only a quick attack back, and waits only in a slow one', () => {
    expect(timeRing(300, false)).toMatchObject({ holdMs: ringMs - 300, delayMs: 0 });
    expect(timeRing(ringMs + 200, false)).toMatchObject({ holdMs: 0, delayMs: 200 });
  });
});

describe('softenDamage', () => {
  it('takes off more the better the block', () => {
    expect(softenDamage(100, 'none')).toBe(100);
    expect(softenDamage(100, 'good')).toBe(85);
    expect(softenDamage(100, 'perfect')).toBe(75);
  });

  it('never drops a blow below 1', () => {
    expect(softenDamage(1, 'perfect')).toBe(1);
  });
});

describe('BattleEngine.enemyTurn with a tapped block', () => {
  const hit = (guard?: BlockGrade, blockChance = 0) => {
    const e = new BattleEngine(oneWave({ startingBlockChance: blockChance }), createRng(5));
    e.start();
    e.choose('attack');
    e.answer(false);
    return { e, res: e.enemyTurn(guard) };
  };

  it('softens the same blow and reports the grade', () => {
    const full = hit().res;
    expect(full.guard).toBe('none');
    const { e, res } = hit('perfect');
    expect(res).toMatchObject({ guard: 'perfect', blocked: false });
    expect(res.damage).toBe(softenDamage(full.damage, 'perfect'));
    expect(e.heroHp).toBe(e.heroMaxHp - res.damage);
  });

  it('leaves an attack the Shield absorbs to the Shield', () => {
    expect(hit('perfect', 1).res).toMatchObject({ blocked: true, guard: 'none', damage: 0 });
  });

  it('says who attacks next: a pair takes turns', () => {
    const foe = { id: 'a', name: 'A', maxHp: 500, attack: 5 };
    const e = new BattleEngine(
      oneWave({ waves: [{ ...foe, partner: { ...foe, id: 'b' } }] }),
      createRng(1),
    );
    e.start();
    for (const side of ['front', 'back', 'front']) {
      e.choose('attack');
      e.answer(false);
      expect(e.nextAttacker).toBe(side);
      expect(e.enemyTurn().attacker).toBe(side);
    }
  });

  it('softens a charged blow, but there is nothing to soften while the foe charges', () => {
    const boss = { id: 'a', name: 'A', maxHp: 900, attack: 10, habit: 'charge' as const };
    const play = (guard: BlockGrade) => {
      const e = new BattleEngine(
        oneWave({ waves: [boss], unlockedSpecials: ['shield'] }),
        createRng(3),
      );
      e.start();
      const turns = [];
      for (let i = 0; i < 4; i++) {
        e.choose('attack');
        e.answer(false);
        turns.push(e.enemyTurn(guard));
      }
      return turns;
    };
    const plain = play('none');
    const tapped = play('perfect');
    expect(plain.map((t) => t.move)).toContain('strike');
    plain.forEach((t, i) => {
      if (t.move === 'charge') expect(tapped[i]).toMatchObject({ guard: 'none', damage: 0 });
      else expect(tapped[i]!.damage).toBe(softenDamage(t.damage, 'perfect'));
    });
  });
});
