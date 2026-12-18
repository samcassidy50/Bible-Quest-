import { describe, expect, it } from 'vitest';
import { BattleEngine } from '../../src/core/battle/BattleEngine';
import { HERO_BASE } from '../../src/core/battle/hero';
import {
  ITEM_IDS,
  ITEMS,
  RUNE_IDS,
  RUNE_SLOTS,
  RUNE_TIER2,
  RUNE_TUNING,
  RUNES,
  canMergeKind,
  runeLabel,
  runeLoadout,
} from '../../src/core/battle/runes';
import { simulateBattle } from '../../src/core/battle/simulate';
import { TUNING } from '../../src/core/battle/tuning';
import { createRng, type Rng } from '../../src/core/rng';
import {
  loadSave,
  newSave,
  recordTrialWin,
  recordVictory,
  type SaveData,
} from '../../src/core/progress/progress';
import {
  autoSetOnFirstWin,
  autoSetOnTrialWin,
  autoSetRune,
  earned,
  runeSources,
  trialRuneId,
  clearSlot,
  heroLoadout,
  itemOpen,
  mergePairs,
  mergeRunes,
  ownedRunes,
  runesToSet,
  setRune,
  setRuneKinds,
  validSlots,
} from '../../src/core/progress/runes';
import { ENCOUNTERS as REAL, RUNE_SOURCES, TRIALS } from '../../src/content';
import { avgHpLeft, oneWave, threeWaves } from './fixtures';

const ENC = [
  { id: 'a', rune: 'might' as const },
  { id: 'b', rune: 'zeal' as const },
  { id: 'c', rune: 'might' as const, unlocks: 'sword' as const },
  { id: 'd', rune: 'life' as const },
  { id: 'e', rune: 'guard' as const, unlocks: 'shield' as const },
  { id: 'f' },
];
const win = (s: SaveData, ...ids: string[]) =>
  ids.reduce((acc, id) => recordVictory(acc, id, 1, 1).save, s);
const flat: Rng = { ...createRng(1), next: () => 0.5 };
const big = { waves: [{ id: 'b', name: 'b', maxHp: 1000, attack: 20 }] };

describe('rune catalog', () => {
  it('every rune fits exactly one item, and every item has runes in its own colour', () => {
    for (const id of RUNE_IDS) expect(ITEM_IDS).toContain(RUNES[id].item);
    for (const item of ITEM_IDS)
      expect(RUNE_IDS.filter((r) => RUNES[r].item === item).length).toBeGreaterThanOrEqual(2);
    expect(new Set(ITEM_IDS.map((i) => ITEMS[i].color)).size).toBe(ITEM_IDS.length);
    expect(RUNE_SLOTS).toBe(2);
  });

  it('adds up the set runes, stacking two of a kind', () => {
    const none = runeLoadout([]);
    expect(none).toEqual({
      hero: HERO_BASE,
      poweredBonus: 0,
      startingBlocks: 0,
      healPower: 1,
      healOnCorrect: 0,
      bonusEnergy: 0,
      firstOrbEnergy: 0,
    });
    const l = runeLoadout([
      'might',
      'might',
      'zeal',
      'life',
      'guard',
      'mending',
      'renewal',
      'haste',
    ]);
    expect(l.hero).toEqual({
      maxHp: HERO_BASE.maxHp + RUNE_TUNING.life.maxHp,
      attack: HERO_BASE.attack + 2 * RUNE_TUNING.might.attack,
    });
    expect(l.poweredBonus).toBe(RUNE_TUNING.zeal.poweredBonus);
    expect(l.startingBlocks).toBe(1);
    expect(l.healPower).toBeCloseTo(1 + RUNE_TUNING.mending.healPower);
    expect(l.healOnCorrect).toBe(RUNE_TUNING.renewal.healOnCorrect);
    expect(l.bonusEnergy).toBe(RUNE_TUNING.haste.bonusEnergy);
    expect(runeLoadout(['peace']).firstOrbEnergy).toBe(1);
  });
});

describe('owning and setting runes', () => {
  it('a passage gives its rune once it is won', () => {
    const s = win(newSave(), 'a', 'b', 'f');
    expect(ownedRunes(s, ENC).map((r) => [r.id, r.kind, r.item, r.slot])).toEqual([
      ['a', 'might', 'sword', null],
      ['b', 'zeal', 'sword', null],
    ]);
  });

  it('the sword is open from the start; other items open with their armor', () => {
    expect(itemOpen(newSave(), ENC, 'sword')).toBe(true);
    expect(itemOpen(newSave(), ENC, 'shield')).toBe(false);
    expect(itemOpen(win(newSave(), 'e'), ENC, 'shield')).toBe(true);
  });

  it('sets a rune only into a free-or-filled slot of its own, open item', () => {
    let s = win(newSave(), 'a', 'b', 'c', 'd');
    expect(setRune(s, ENC, 'a', 'shield', 0)).toBe(s); // wrong item
    expect(setRune(s, ENC, 'd', 'shield', 0)).toBe(s); // shield not earned yet
    expect(setRune(s, ENC, 'zzz', 'sword', 0)).toBe(s); // not owned
    expect(setRune(s, ENC, 'a', 'sword', 2)).toBe(s); // no such slot
    expect(setRune(s, ENC, 'a', 'sword', -1)).toBe(s);
    s = setRune(s, ENC, 'a', 'sword', 0);
    s = setRune(s, ENC, 'b', 'sword', 1);
    expect(s.runes.sword).toEqual(['a', 'b']);
    // Setting into a filled slot sends the old blessing back to the bag.
    s = setRune(s, ENC, 'c', 'sword', 0);
    expect(s.runes.sword).toEqual(['c', 'b']);
    expect(ownedRunes(s, ENC).find((r) => r.id === 'a')!.slot).toBeNull();
    // Moving a set blessing to the other slot takes it out of the first.
    s = setRune(s, ENC, 'c', 'sword', 1);
    expect(s.runes.sword).toEqual([null, 'c']);
    expect(setRuneKinds(s, ENC)).toEqual(['might']);
  });

  it('clears a slot back to the bag', () => {
    let s = setRune(win(newSave(), 'a'), ENC, 'a', 'sword', 1);
    expect(clearSlot(s, ENC, 'sword', 0)).toBe(s); // already empty
    s = clearSlot(s, ENC, 'sword', 1);
    expect(s.runes.sword).toEqual([null, null]);
  });

  it('ignores slots a save should not have (unearned, wrong item, locked, duplicate)', () => {
    const s = loadSave(
      JSON.stringify({
        ...win(newSave(), 'a', 'd'),
        runes: { sword: ['a', 'a'], shield: ['d', null], breastplate: ['zz', 'a'], sandals: [] },
      }),
    );
    expect(validSlots(s, ENC)).toEqual({
      sword: ['a', null],
      shield: [null, null], // the Shield is not earned yet
      breastplate: [null, null],
      sandals: [null, null],
    });
    expect(heroLoadout(s, ENC).hero.attack).toBe(HERO_BASE.attack + RUNE_TUNING.might.attack);
  });

  it('counts runes waiting that could be set now', () => {
    let s = win(newSave(), 'a', 'b', 'c', 'd');
    expect(runesToSet(s, ENC)).toBe(2); // three sword blessings, two slots; the Life blessing waits
    s = setRune(setRune(s, ENC, 'a', 'sword', 0), ENC, 'b', 'sword', 1);
    expect(runesToSet(s, ENC)).toBe(0);
    s = win(s, 'e');
    expect(runesToSet(s, ENC)).toBe(2); // the shield opened: Life and Guarding
  });

  it('a first win sets its rune, and runes waiting for an item it opens', () => {
    let s = autoSetOnFirstWin(win(newSave(), 'a'), ENC, 'a');
    expect(s.runes.sword).toEqual(['a', null]);
    s = autoSetOnFirstWin(win(s, 'b'), ENC, 'b');
    s = autoSetOnFirstWin(win(s, 'c'), ENC, 'c');
    expect(s.runes.sword).toEqual(['a', 'b']); // full: the second Might waits in the bag
    s = autoSetOnFirstWin(win(s, 'd'), ENC, 'd');
    expect(s.runes.shield).toEqual([null, null]); // no shield yet
    s = autoSetOnFirstWin(win(s, 'e'), ENC, 'e');
    expect(s.runes.shield).toEqual(['d', 'e']);
    expect(autoSetOnFirstWin(s, ENC, 'f')).toBe(s);
    expect(autoSetRune(s, ENC, 'a')).toBe(s); // already set
    expect(autoSetRune(s, ENC, 'zzz')).toBe(s);
  });
});

describe('runes in battle', () => {
  it('Might and Life raise the hero; Zeal adds to every hit after a right answer', () => {
    const e = new BattleEngine(
      oneWave({ ...big, ...runeLoadout(['might', 'zeal', 'life']), unlockedSpecials: ['sword'] }),
      flat,
    );
    expect(e.heroMaxHp).toBe(120);
    e.start();
    e.choose('attack');
    expect(e.answer(true).damage).toBe(41); // 11 × 3 × 1.25 = 41.25
    e.enemyTurn();
    e.choose('attack');
    expect(e.answer(false).damage).toBe(11); // wrong answers get no Zeal
    e.enemyTurn();
    e.choose('sword');
    expect(e.answer(true).damage).toBe(55); // 11 × 4 × 1.25
  });

  it('Guarding starts the fight with a block; Haste adds energy (capped)', () => {
    const e = new BattleEngine(
      oneWave({ ...big, ...runeLoadout(['guard', 'haste']), startingEnergy: 3 }),
      flat,
    );
    expect(e.blocks).toBe(1);
    expect(e.energy).toBe(5);
    e.start();
    e.choose('attack');
    e.answer(true);
    expect(e.enemyTurn().blocked).toBe(true);
    const capped = new BattleEngine(oneWave({ bonusEnergy: 4, startingEnergy: 9 }), flat);
    expect(capped.energy).toBe(TUNING.energy.max);
  });

  it('Renewal heals on right answers', () => {
    const e = new BattleEngine(oneWave({ ...big, ...runeLoadout(['renewal']) }), flat);
    e.start();
    e.choose('attack');
    expect(e.answer(true).healed).toBe(0); // already full
    e.enemyTurn(); // 100 → 80
    e.choose('attack');
    expect(e.answer(true).healed).toBe(3);
    e.enemyTurn(); // 83 → 63
    e.choose('attack');
    expect(e.answer(false).healed).toBe(0); // no Renewal on a wrong answer
  });
});

describe('runes in the real content', () => {
  it('every passage awards a rune, and each item gets at least its two slots worth', () => {
    for (const e of REAL) expect(e.rune, e.id).toBeDefined();
    for (const item of ITEM_IDS)
      expect(
        REAL.filter((e) => e.rune && RUNES[e.rune].item === item).length,
      ).toBeGreaterThanOrEqual(RUNE_SLOTS);
  });

  it('winning every passage in order fills every slot automatically', () => {
    let s = newSave();
    for (const e of REAL) s = autoSetOnFirstWin(win(s, e.id), REAL, e.id);
    for (const item of ITEM_IDS) expect(validSlots(s, REAL)[item]).not.toContain(null);
  });
});

describe('merging blessings', () => {
  const MERGE_ENC = [
    { id: 'm1', rune: 'might' as const },
    { id: 'm2', rune: 'might' as const },
    { id: 'm3', rune: 'might' as const },
    { id: 'z1', rune: 'zeal' as const },
    { id: 'p1', rune: 'peace' as const, unlocks: 'sandals' as const },
    { id: 'p2', rune: 'peace' as const },
  ];
  const earned = () => win(newSave(), 'm1', 'm2', 'm3', 'z1', 'p1', 'p2');

  it('merges two of a kind into one tier-2 blessing and uses the other up', () => {
    const s = mergeRunes(earned(), MERGE_ENC, 'm1', 'm2');
    expect(s).not.toBe(earned());
    const owned = ownedRunes(s, MERGE_ENC);
    expect(owned.find((r) => r.id === 'm2')).toBeUndefined();
    expect(owned.find((r) => r.id === 'm1')).toMatchObject({ kind: 'might', tier: 2 });
    expect(owned.find((r) => r.id === 'm3')!.tier).toBe(1);
  });

  it('refuses merges the rules do not allow', () => {
    const s = earned();
    expect(mergeRunes(s, MERGE_ENC, 'm1', 'm1')).toBe(s); // itself
    expect(mergeRunes(s, MERGE_ENC, 'm1', 'z1')).toBe(s); // different kinds
    expect(mergeRunes(s, MERGE_ENC, 'p1', 'p2')).toBe(s); // Peace only stacks
    expect(mergeRunes(s, MERGE_ENC, 'm1', 'nope')).toBe(s); // not owned
    const merged = mergeRunes(s, MERGE_ENC, 'm1', 'm2');
    expect(mergeRunes(merged, MERGE_ENC, 'm1', 'm3')).toBe(merged); // no tier 3
    expect(mergeRunes(merged, MERGE_ENC, 'm2', 'm3')).toBe(merged); // m2 is already used up
  });

  it('takes the slot of whichever blessing was set, and frees the other slot', () => {
    let s = setRune(setRune(earned(), MERGE_ENC, 'm1', 'sword', 0), MERGE_ENC, 'm2', 'sword', 1);
    s = mergeRunes(s, MERGE_ENC, 'm1', 'm2');
    expect(s.runes.sword).toEqual(['m1', null]);
    // Merging a set blessing into a bagged one keeps the slot.
    s = setRune(earned(), MERGE_ENC, 'm2', 'sword', 1);
    s = mergeRunes(s, MERGE_ENC, 'm1', 'm2');
    expect(s.runes.sword).toEqual([null, 'm1']);
  });

  it('a tier-2 blessing is worth more than two stacked, and sits in one slot', () => {
    const stacked = runeLoadout(['might', 'might']).hero.attack - HERO_BASE.attack;
    const merged = runeLoadout([{ kind: 'might', tier: 2 }]).hero.attack - HERO_BASE.attack;
    expect(merged).toBeGreaterThan(stacked);
    expect(merged).toBeLessThanOrEqual(stacked * 2);
    expect(runeLoadout([{ kind: 'zeal', tier: 2 }]).poweredBonus).toBe(
      RUNE_TIER2.zeal.poweredBonus,
    );
    // Kinds that cannot merge ignore a tier.
    expect(runeLoadout([{ kind: 'peace', tier: 2 }]).firstOrbEnergy).toBe(
      RUNE_TUNING.peace.firstOrbEnergy,
    );
    const s = mergeRunes(setRune(earned(), MERGE_ENC, 'm1', 'sword', 0), MERGE_ENC, 'm1', 'm2');
    expect(heroLoadout(s, MERGE_ENC).hero.attack).toBe(HERO_BASE.attack + RUNE_TIER2.might.attack);
  });

  it('counts the pairs that could merge', () => {
    let s = earned();
    expect(mergePairs(s, MERGE_ENC)).toBe(1); // three Might make one pair; Peace never pairs
    s = mergeRunes(s, MERGE_ENC, 'm1', 'm2');
    expect(mergePairs(s, MERGE_ENC)).toBe(0);
  });

  it('every tier-2 value is at least two tier-1s and at most three', () => {
    for (const [kind, t2] of Object.entries(RUNE_TIER2)) {
      expect(canMergeKind(kind as keyof typeof RUNES)).toBe(true);
      const t1 = RUNE_TUNING[kind as keyof typeof RUNE_TUNING] as Record<string, number>;
      for (const [field, v] of Object.entries(t2 as Record<string, number>)) {
        expect(v).toBeGreaterThanOrEqual(2 * t1[field]!);
        expect(v).toBeLessThanOrEqual(3 * t1[field]!);
      }
    }
    expect(runeLabel('might', 2)).toEqual({ name: 'Blessing of Might II', effect: '+3 attack' });
    expect(runeLabel('might', 1).effect).toBe(RUNES.might.effect);
  });

  it('ignores merges in a save that the rules do not allow', () => {
    const s = loadSave(
      JSON.stringify({ ...earned(), merges: { m1: 'z1', p1: 'p2', m2: 'm2', m3: 'ghost' } }),
    );
    expect(ownedRunes(s, MERGE_ENC).every((r) => r.tier === 1)).toBe(true);
    expect(ownedRunes(s, MERGE_ENC)).toHaveLength(6);
  });

  it('the best merged loadout keeps fights a challenge (balance)', () => {
    const best = runeLoadout([
      { kind: 'might', tier: 2 },
      { kind: 'zeal', tier: 2 },
      { kind: 'life', tier: 2 },
      { kind: 'guard', tier: 2 },
      { kind: 'mending', tier: 1 },
      { kind: 'renewal', tier: 2 },
      { kind: 'haste', tier: 1 },
      { kind: 'peace', tier: 1 },
    ]);
    const all = ['sword', 'shield', 'breastplate', 'sandals'] as const;
    // Only two slots per item: pick the best pair each (the full list above is the ceiling).
    const ceiling = threeWaves({ ...best, unlockedSpecials: [...all] });
    const plain = threeWaves({ unlockedSpecials: [...all] });
    expect(avgHpLeft(ceiling, 0.3)).toBeGreaterThan(avgHpLeft(plain, 0.3));
    const turns = Array.from(
      { length: 301 },
      (_, i) => simulateBattle(ceiling, 0.6, i + 1).turns,
    ).sort((a, b) => a - b);
    expect(turns[150]).toBeGreaterThanOrEqual(4);
    // Somewhat challenging: a player getting 30% right still takes real damage.
    expect(avgHpLeft(ceiling, 0.3)).toBeLessThan(ceiling.hero!.maxHp * 0.9);
  });
});

describe('Cave Run blessings', () => {
  const TRIAL = { id: 'cave', passages: ['a', 'b'], blessings: ['zeal', 'guard'] as const };
  const SRC = runeSources(ENC, [TRIAL]);
  const caveWin = (s: SaveData) => recordTrialWin(s, 'cave').save;

  it('sit after the trial’s last passage, known by trial id and kind', () => {
    expect(SRC.map((e) => e.id)).toEqual(['a', 'b', 'cave#zeal', 'cave#guard', 'c', 'd', 'e', 'f']);
    expect(trialRuneId('cave', 'zeal')).toBe('cave#zeal');
    expect(runeSources(ENC, [])).toEqual(ENC);
  });

  it('are earned by winning the trial, not by winning a passage of that id', () => {
    const zeal = SRC.find((e) => e.id === 'cave#zeal')!;
    expect(earned(newSave(), zeal)).toBe(false);
    expect(earned(win(newSave(), 'cave#zeal'), zeal)).toBe(false);
    expect(earned(caveWin(newSave()), zeal)).toBe(true);
    expect(ownedRunes(caveWin(newSave()), SRC).map((r) => [r.id, r.kind, r.item])).toEqual([
      ['cave#zeal', 'zeal', 'sword'],
      ['cave#guard', 'guard', 'shield'],
    ]);
  });

  it('a first trial win sets what fits; a blessing for locked armor waits in the bag', () => {
    let s = autoSetOnTrialWin(caveWin(newSave()), SRC, 'cave');
    expect(s.runes.sword).toEqual(['cave#zeal', null]);
    expect(s.runes.shield).toEqual([null, null]);
    expect(ownedRunes(s, SRC).find((r) => r.id === 'cave#guard')!.slot).toBeNull();
    expect(autoSetOnTrialWin(s, SRC, 'cave')).toBe(s); // nothing more to set
    expect(autoSetOnTrialWin(s, SRC, 'other')).toBe(s);
    // Earning the shield later sets the waiting Guarding (with the passage's own Guarding).
    s = autoSetOnFirstWin(win(s, 'e'), SRC, 'e');
    expect(s.runes.shield).toEqual(['cave#guard', 'e']);
  });

  it('merge with a passage blessing of the same kind', () => {
    const s = caveWin(win(newSave(), 'b'));
    expect(mergePairs(s, SRC)).toBe(1); // Zeal from b + Zeal from the cave
    const merged = mergeRunes(s, SRC, 'b', 'cave#zeal');
    expect(ownedRunes(merged, SRC).find((r) => r.id === 'b')!.tier).toBe(2);
    expect(ownedRunes(merged, SRC).some((r) => r.id === 'cave#zeal')).toBe(false);
  });

  it('the real Cave of Creation gives Zeal and Guarding, a pair for each Creation blessing', () => {
    const t = TRIALS.find((x) => x.id === 'cave-creation')!;
    let s = newSave();
    for (const p of t.passages) s = win(s, p);
    const before = mergePairs(s, RUNE_SOURCES);
    s = recordTrialWin(s, t.id).save;
    expect(mergePairs(s, RUNE_SOURCES)).toBe(before + 2);
    expect(RUNE_SOURCES.length).toBe(REAL.length + 2);
  });
});
