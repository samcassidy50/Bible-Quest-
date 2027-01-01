import { describe, expect, it } from 'vitest';
import { BattleEngine } from '../../src/core/battle/BattleEngine';
import { HERO_BASE } from '../../src/core/battle/hero';
import {
  ITEM_IDS,
  ITEMS,
  RUNE_IDS,
  RUNE_SLOTS,
  RUNE_TIER2,
  RUNE_TIER3,
  RUNE_TUNING,
  RUNES,
  TIERED_RUNES,
  hasTiers,
  runeLabel,
  runeLoadout,
} from '../../src/core/battle/runes';
import { simulateBattle } from '../../src/core/battle/simulate';
import { plainNeeded, previousTier, RECIPE_IDS, RECIPES } from '../../src/core/battle/recipes';
import { alwaysBefore } from '../../src/core/map/worldMap';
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
  trialRecipeId,
  trialRuneId,
  clearSlot,
  heroLoadout,
  itemOpen,
  canForge,
  forge,
  forgeIngredients,
  forgeableCount,
  forgePreview,
  ingredientCounts,
  knownRecipes,
  markRecipesSeen,
  newRecipes,
  recipeErrors,
  ownedRunes,
  readingGear,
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
      startingBlockChance: 0,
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
    expect(l.startingBlockChance).toBe(RUNE_TUNING.guard.blockChance);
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

describe('reading gear', () => {
  const GEAR = [
    { id: 'p', rune: 'mending' as const, unlocks: 'breastplate' as const },
    { id: 's', rune: 'peace' as const, unlocks: 'sandals' as const },
  ];

  it('starts with neither the Breastplate nor the Sandals, and no bonuses', () => {
    expect(readingGear(newSave(), GEAR)).toEqual({
      sandals: false,
      breastplate: false,
      firstOrbEnergy: 0,
      healPower: 1,
    });
  });

  it('wears the armor won on the map, with the blessings set on it', () => {
    let s = win(newSave(), 'p', 's');
    expect(readingGear(s, GEAR)).toEqual({
      sandals: true,
      breastplate: true,
      firstOrbEnergy: 0,
      healPower: 1,
    });
    s = setRune(setRune(s, GEAR, 'p', 'breastplate', 0), GEAR, 's', 'sandals', 0);
    expect(readingGear(s, GEAR)).toEqual({
      sandals: true,
      breastplate: true,
      firstOrbEnergy: RUNE_TUNING.peace.firstOrbEnergy,
      healPower: 1 + RUNE_TUNING.mending.healPower,
    });
  });

  it('?specials= decides the armor worn, whatever was won', () => {
    const s = win(newSave(), 'p', 's');
    expect(readingGear(s, GEAR, [])).toMatchObject({ sandals: false, breastplate: false });
    expect(readingGear(newSave(), GEAR, ['sandals'])).toMatchObject({
      sandals: true,
      breastplate: false,
    });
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

  it('Guarding is a chance to start with a block (sure at tier III); Haste adds energy (capped)', () => {
    const roll = (v: number): Rng => ({ ...createRng(1), next: () => v });
    const guard = (set: Parameters<typeof runeLoadout>[0], v: number) =>
      new BattleEngine(oneWave({ ...big, ...runeLoadout(set) }), roll(v)).blocks;
    expect(guard(['guard'], 0.2)).toBe(1); // 25%: a low roll blocks
    expect(guard(['guard'], 0.3)).toBe(0);
    expect(guard([{ kind: 'guard', tier: 2 }], 0.45)).toBe(1); // 50%
    expect(guard(['guard', 'guard'], 0.45)).toBe(1); // two plain ones add up to 50%
    expect(guard([{ kind: 'guard', tier: 3 }], 0.99)).toBe(1); // 100%: always
    expect(
      guard(
        [
          { kind: 'guard', tier: 3 },
          { kind: 'guard', tier: 2 },
        ],
        0.99,
      ),
    ).toBe(1);
    expect(guard([], 0)).toBe(0);
    const e = new BattleEngine(
      oneWave({ ...big, ...runeLoadout([{ kind: 'guard', tier: 3 }, 'haste']), startingEnergy: 3 }),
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
  it('every passage awards a rune or a recipe, and each item gets at least its two slots worth', () => {
    for (const e of REAL) expect(e.rune ?? e.recipe, e.id).toBeDefined();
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

describe('the Forge', () => {
  const FORGE_ENC = [
    { id: 'm1', rune: 'might' as const },
    { id: 'm2', rune: 'might' as const },
    { id: 'm3', rune: 'might' as const },
    { id: 'm4', rune: 'might' as const },
    { id: 'z1', rune: 'zeal' as const },
    { id: 'p1', rune: 'peace' as const, unlocks: 'sandals' as const },
    { id: 'h1', rune: 'haste' as const },
    { id: 'r2', recipe: 'might-2' as const },
    { id: 'r3', recipe: 'might-3' as const },
    { id: 'rv', recipe: 'valor' as const },
    { id: 'rr', recipe: 'readiness' as const },
  ];
  const ALL = ['m1', 'm2', 'm3', 'm4', 'z1', 'p1', 'h1'];
  const earned = (...recipes: string[]) => win(newSave(), ...ALL, ...recipes);

  it('knows a recipe once its passage is won, and remembers which are new', () => {
    expect(knownRecipes(earned(), FORGE_ENC)).toEqual([]);
    const s = earned('rv', 'r2');
    expect(knownRecipes(s, FORGE_ENC)).toEqual(['might-2', 'valor']); // award order
    expect(newRecipes(s, FORGE_ENC)).toEqual(['might-2', 'valor']);
    const seen = markRecipesSeen(s, FORGE_ENC);
    expect(newRecipes(seen, FORGE_ENC)).toEqual([]);
    expect(markRecipesSeen(seen, FORGE_ENC)).toBe(seen);
    // A passage with a recipe gives no blessing.
    expect(ownedRunes(s, FORGE_ENC)).toHaveLength(ALL.length);
  });

  it('forges two of a kind into one tier II and uses both up', () => {
    const s = forge(earned('r2'), FORGE_ENC, 'might-2');
    const owned = ownedRunes(s, FORGE_ENC);
    expect(owned.filter((r) => r.kind === 'might').map((r) => [r.id, r.tier])).toEqual([
      ['m3', 1],
      ['m4', 1],
      ['forge-1', 2],
    ]);
    expect(s.forged).toEqual([{ id: 'forge-1', recipe: 'might-2', from: ['m1', 'm2'] }]);
  });

  it('forges two tier IIs into a tier III, the top tier', () => {
    let s = earned('r2', 'r3');
    expect(canForge(s, FORGE_ENC, 'might-3')).toBe(false); // no tier IIs yet
    s = forge(forge(s, FORGE_ENC, 'might-2'), FORGE_ENC, 'might-2');
    expect(canForge(s, FORGE_ENC, 'might-3')).toBe(true);
    s = forge(s, FORGE_ENC, 'might-3');
    const might = ownedRunes(s, FORGE_ENC).filter((r) => r.kind === 'might');
    expect(might).toEqual([expect.objectContaining({ id: 'forge-3', tier: 3 })]);
    expect(heroLoadout(setRune(s, FORGE_ENC, 'forge-3', 'sword', 0), FORGE_ENC).hero.attack).toBe(
      HERO_BASE.attack + RUNE_TIER3.might.attack,
    );
  });

  it('forges a mix that carries both blessings in one slot', () => {
    let s = forge(earned('rv'), FORGE_ENC, 'valor');
    const valor = ownedRunes(s, FORGE_ENC).find((r) => r.kind === 'valor')!;
    expect(valor).toMatchObject({ item: 'sword', tier: 1 });
    expect(ownedRunes(s, FORGE_ENC).some((r) => r.id === 'z1')).toBe(false);
    s = setRune(s, FORGE_ENC, valor.id, 'sword', 0);
    const l = heroLoadout(s, FORGE_ENC);
    expect(l.hero.attack).toBe(HERO_BASE.attack + RUNE_TUNING.might.attack);
    expect(l.poweredBonus).toBe(RUNE_TUNING.zeal.poweredBonus);
    expect(setRuneKinds(s, FORGE_ENC)).toEqual(['valor']);
    expect(RUNES.valor.name).toBe('Blessing of Valor');
    expect(runeLabel('valor', 3).name).toBe('Blessing of Valor'); // mixes have no tiers
    expect(runeLabel('readiness', 1).effect).toBe(`${RUNES.haste.effect} · ${RUNES.peace.effect}`);
  });

  it('refuses what the rules do not allow', () => {
    const s = earned('r2');
    expect(forge(s, FORGE_ENC, 'valor')).toBe(s); // recipe not found
    expect(forge(s, FORGE_ENC, 'might-3')).toBe(s); // not found, and no tier IIs
    const lone = win(newSave(), 'm1', 'r2');
    expect(forge(lone, FORGE_ENC, 'might-2')).toBe(lone); // only one Might
    expect(forgeIngredients(lone, FORGE_ENC, 'might-2')).toBeNull();
    expect(canForge(lone, FORGE_ENC, 'might-2')).toBe(false);
  });

  it('uses blessings from the bag first, and the result takes a set one’s slot', () => {
    let s = setRune(earned('r2'), FORGE_ENC, 'm1', 'sword', 0);
    s = setRune(s, FORGE_ENC, 'z1', 'sword', 1);
    const used = forgeIngredients(s, FORGE_ENC, 'might-2')!.map((r) => r.id);
    expect(used).toEqual(['m2', 'm3']); // m1 stays set
    s = forge(s, FORGE_ENC, 'might-2');
    expect(s.runes.sword).toEqual(['m1', 'z1']);
    // With no bagged pair left, set ones are used, and the result takes the first one's slot.
    s = setRune(s, FORGE_ENC, 'm4', 'sword', 1);
    s = forge(s, FORGE_ENC, 'might-2');
    // The slot that leaves empty is filled from the bag, with the highest tier waiting there.
    expect(validSlots(s, FORGE_ENC).sword).toEqual(['forge-2', 'forge-1']);
  });

  it('fills the slot a forging empties with another kind first, or leaves it when the bag is bare', () => {
    let s = win(newSave(), 'm1', 'm2', 'm3', 'z1', 'r2');
    s = setRune(setRune(s, FORGE_ENC, 'm1', 'sword', 0), FORGE_ENC, 'm2', 'sword', 1);
    // One Might in the bag is used first, so only one slot changes and nothing is moved in.
    expect(validSlots(forge(s, FORGE_ENC, 'might-2'), FORGE_ENC).sword).toEqual(['forge-1', 'm2']);
    s = win(newSave(), 'm1', 'm2', 'z1', 'r2');
    s = setRune(setRune(s, FORGE_ENC, 'm1', 'sword', 0), FORGE_ENC, 'm2', 'sword', 1);
    expect(validSlots(forge(s, FORGE_ENC, 'might-2'), FORGE_ENC).sword).toEqual(['forge-1', 'z1']);
    s = win(newSave(), 'm1', 'm2', 'r2');
    s = setRune(setRune(s, FORGE_ENC, 'm1', 'sword', 0), FORGE_ENC, 'm2', 'sword', 1);
    expect(validSlots(forge(s, FORGE_ENC, 'might-2'), FORGE_ENC).sword).toEqual(['forge-1', null]);
  });

  it('counts what the hero holds of each ingredient', () => {
    const s = win(newSave(), 'm1', 'r2', 'rv');
    expect(ingredientCounts(s, FORGE_ENC, 'might-2')).toEqual([
      { kind: 'might', tier: 1, have: 1, need: 2 },
    ]);
    expect(ingredientCounts(s, FORGE_ENC, 'valor')).toEqual([
      { kind: 'might', tier: 1, have: 1, need: 1 },
      { kind: 'zeal', tier: 1, have: 0, need: 1 },
    ]);
    // Never more than the recipe needs.
    expect(ingredientCounts(earned('r2'), FORGE_ENC, 'might-2')[0]!.have).toBe(2);
  });

  it('previews what a forging changes, better or worse, without changing the save', () => {
    let s = win(newSave(), 'm1', 'm2', 'r2');
    expect(forgePreview(win(newSave(), 'm1', 'r2'), FORGE_ENC, 'might-2')).toBeNull();
    expect(forgePreview(s, FORGE_ENC, 'valor')).toBeNull(); // recipe not found
    // Both in the bag: the result waits there too.
    expect(forgePreview(s, FORGE_ENC, 'might-2')).toEqual({ changes: [], toBag: true });
    s = setRune(s, FORGE_ENC, 'm1', 'sword', 0);
    expect(forgePreview(s, FORGE_ENC, 'might-2')).toEqual({
      changes: [
        { label: 'Attack', before: '11', after: '13', better: true },
        { label: 'Right-answer hit', before: '33', after: '39', better: true },
      ],
      toBag: false,
    });
    expect(s.forged).toEqual([]);
    // Two set tier IIs into one tier III, with nothing to fill the gap: honestly shown as less.
    let t = earned('r2', 'r3');
    t = forge(forge(t, FORGE_ENC, 'might-2'), FORGE_ENC, 'might-2');
    t = setRune(setRune(t, FORGE_ENC, 'forge-1', 'sword', 0), FORGE_ENC, 'forge-2', 'sword', 1);
    t = {
      ...t,
      completed: Object.fromEntries(Object.entries(t.completed).filter(([k]) => k !== 'z1')),
    };
    expect(forgePreview(t, FORGE_ENC, 'might-3')!.changes[0]).toEqual({
      label: 'Attack',
      before: '16',
      after: '14',
      better: false,
    });
  });

  it('counts the recipes ready to forge', () => {
    let s = earned('r2', 'r3', 'rv', 'rr');
    expect(forgeableCount(s, FORGE_ENC)).toBe(3); // might-2, valor, readiness (not might-3)
    s = forge(s, FORGE_ENC, 'valor');
    expect(forgeableCount(s, FORGE_ENC)).toBe(2); // might-2 (three Might left), readiness
  });

  it('ignores forgings in a save that the rules do not allow', () => {
    const s = loadSave(
      JSON.stringify({
        ...earned('r2'),
        forged: [
          { id: 'forge-1', recipe: 'valor', from: ['m1', 'z1'] }, // recipe not found
          { id: 'forge-2', recipe: 'might-2', from: ['m1', 'm1'] }, // the same one twice
          { id: 'forge-3', recipe: 'might-2', from: ['m1', 'z1'] }, // wrong ingredient
          { id: 'x', recipe: 'might-2', from: ['m1', 'm2'] }, // not a forge id
          { id: 'forge-5', recipe: 'might-2', from: ['m1', 'ghost'] }, // not held
        ],
      }),
    );
    expect(ownedRunes(s, FORGE_ENC).every((r) => r.tier === 1)).toBe(true);
    expect(ownedRunes(s, FORGE_ENC)).toHaveLength(ALL.length);
    // A broken list falls back to nothing forged.
    expect(loadSave(JSON.stringify({ ...earned(), forged: 'nope' })).forged).toEqual([]);
  });

  it('tier II is worth two plain ones or more; tier III a step up from tier II', () => {
    for (const kind of TIERED_RUNES) {
      const t1 = RUNE_TUNING[kind] as Record<string, number>;
      const t2 = RUNE_TIER2[kind] as Record<string, number>;
      const t3 = RUNE_TIER3[kind] as Record<string, number>;
      for (const field of Object.keys(t1)) {
        expect(t2[field]).toBeGreaterThanOrEqual(2 * t1[field]!);
        expect(t2[field]).toBeLessThanOrEqual(3 * t1[field]!);
        expect(t3[field]).toBeGreaterThan(t2[field]!);
        expect(t3[field]).toBeLessThanOrEqual(2 * t2[field]!);
      }
    }
    expect(runeLabel('might', 2)).toEqual({ name: 'Blessing of Might II', effect: '+3 attack' });
    expect(runeLabel('might', 3).name).toBe('Blessing of Might III');
    expect(runeLabel('might', 1).effect).toBe(RUNES.might.effect);
    // Kinds without tiers ignore a tier.
    expect(hasTiers('peace')).toBe(false);
    expect(runeLoadout([{ kind: 'peace', tier: 2 }]).firstOrbEnergy).toBe(
      RUNE_TUNING.peace.firstOrbEnergy,
    );
  });

  it('builds every recipe from its kind: tiers, and same-item mixes', () => {
    expect(RECIPE_IDS).toHaveLength(14);
    for (const id of RECIPE_IDS) {
      const r = RECIPES[id];
      const items = r.inputs.map((i) => RUNES[i.kind].item);
      expect(items[0]).toBe(items[1]);
      expect(RUNES[r.output.kind].item).toBe(items[0]);
    }
    expect(plainNeeded('might-3')).toEqual({ might: 4 });
    expect(plainNeeded('valor')).toEqual({ might: 1, zeal: 1 });
    expect(previousTier('might-3')).toBe('might-2');
    expect(previousTier('might-2')).toBeNull();
    expect(previousTier('valor')).toBeNull();
  });

  it('places recipes only where their ingredients always come first', () => {
    const SRC = [
      { id: 'a', rune: 'might' as const },
      { id: 'b', rune: 'might' as const },
      { id: 'c', recipe: 'might-2' as const },
      { id: 'd', recipe: 'might-3' as const },
      { id: 'e', recipe: 'valor' as const, rune: 'zeal' as const },
      { id: 'f', recipe: 'might-2' as const },
      { id: 'g', recipe: 'fortress' as const },
    ];
    const before = (id: string) =>
      id === 'g'
        ? null
        : SRC.slice(
            0,
            SRC.findIndex((s) => s.id === id),
          ).map((s) => s.id);
    expect(recipeErrors(SRC, before)).toEqual([
      'd: recipe "might-3" needs 4 might blessing(s) before it, only 2 always come first',
      'e: give a rune or a recipe, not both',
      'e: recipe "valor" needs 1 zeal blessing(s) before it, only 0 always come first',
      'f: recipe "might-2" is awarded twice',
      'g: recipe "fortress" is not on the map',
    ]);
    const noTwo = [
      ...SRC.slice(0, 2),
      { id: 'a2', rune: 'might' as const },
      { id: 'a3', rune: 'might' as const },
      { id: 'x', recipe: 'might-3' as const },
    ];
    const before2 = (id: string) =>
      noTwo
        .slice(
          0,
          noTwo.findIndex((s) => s.id === id),
        )
        .map((s) => s.id);
    expect(recipeErrors(noTwo, before2)).toEqual([
      'x: recipe "might-3" needs recipe "might-2" found before it',
    ]);
    // The real content: every recipe is placed where the map guarantees its ingredients.
    expect(recipeErrors(RUNE_SOURCES, alwaysBefore)).toEqual([]);
    expect(RUNE_SOURCES.filter((s) => s.recipe)).toHaveLength(14);
  });

  it('the best forged loadout keeps fights a challenge (balance)', () => {
    const best = runeLoadout([
      { kind: 'might', tier: 3 },
      { kind: 'zeal', tier: 3 },
      { kind: 'life', tier: 3 },
      { kind: 'guard', tier: 3 },
      { kind: 'renewal', tier: 3 },
      { kind: 'restoration', tier: 1 },
      { kind: 'readiness', tier: 1 },
      { kind: 'haste', tier: 1 },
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

  it('forge with a passage blessing of the same kind', () => {
    const src = runeSources([...ENC, { id: 'r', recipe: 'zeal-2' as const }], [TRIAL]);
    const s = forge(caveWin(win(newSave(), 'b', 'r')), src, 'zeal-2');
    const zeal = ownedRunes(s, src).filter((r) => r.kind === 'zeal');
    expect(zeal).toEqual([expect.objectContaining({ tier: 2 })]);
    expect(s.forged[0]!.from).toEqual(['b', 'cave#zeal']);
  });

  it('a trial’s recipe sits after its blessings and is known once the trial is won', () => {
    const src = runeSources(ENC, [{ ...TRIAL, blessings: ['zeal'], recipe: 'valor' }]);
    expect(src.map((e) => e.id)).toEqual([
      'a',
      'b',
      'cave#zeal',
      'cave#recipe',
      'c',
      'd',
      'e',
      'f',
    ]);
    expect(trialRecipeId('cave')).toBe('cave#recipe');
    expect(knownRecipes(newSave(), src)).toEqual([]);
    expect(knownRecipes(caveWin(newSave()), src)).toEqual(['valor']);
  });

  it('the real Cave of Creation gives Zeal and the Valor recipe', () => {
    const t = TRIALS.find((x) => x.id === 'cave-creation')!;
    let s = newSave();
    for (const p of t.passages) s = win(s, p);
    expect(canForge(s, RUNE_SOURCES, 'valor')).toBe(false);
    s = recordTrialWin(s, t.id).save;
    expect(canForge(s, RUNE_SOURCES, 'valor')).toBe(true); // Might and Zeal from Creation
    expect(ownedRunes(s, RUNE_SOURCES).filter((r) => r.id.startsWith('cave'))).toHaveLength(1);
    expect(RUNE_SOURCES.length).toBe(REAL.length + 2);
  });
});
