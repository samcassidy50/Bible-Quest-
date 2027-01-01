import { describe, expect, it } from 'vitest';
import { ENCOUNTERS, RUNE_SOURCES, loadContent } from '../../src/content';
import { RECIPE_IDS, previousTier, type RecipeId } from '../../src/core/battle/recipes';
import { HIDDEN_BOOKS, leftOutBooks } from '../../src/core/content/hiddenBooks';
import {
  mapUnlocked,
  newlyRevealed,
  nodeStates,
  signpostsOn,
  startMap,
  trialStates,
  unlockedMaps,
} from '../../src/core/map/worldMap';
import { characterSheet } from '../../src/core/progress/characterSheet';
import {
  loadSave,
  markSeenOnMap,
  newSave,
  recordTrialWin,
  recordVictory,
  totalStars,
} from '../../src/core/progress/progress';
import {
  autoSetOnFirstWin,
  autoSetOnTrialWin,
  clearSlot,
  forge,
  freeSlot,
  heroLoadout,
  knownRecipes,
  ownedRunes,
  setRune,
  validSlots,
} from '../../src/core/progress/runes';
import { cardPages, newCards, storyGroups } from '../../src/core/progress/storyCards';

/** What an ordinary build leaves out: nothing set, so every hidden book. */
const LEFT_OUT = leftOutBooks(undefined);
const genesis = loadContent(LEFT_OUT);
const IDS = genesis.ENCOUNTERS.map((e) => e.id);

const win = (save: ReturnType<typeof newSave>, ...ids: string[]) =>
  ids.reduce((s, id) => recordVictory(s, id, 1, 1).save, save);
/** Every Genesis passage won, Joseph's last one included. */
const genesisWon = win(newSave(), ...IDS);
/** A save from a build with John: Genesis and the first two John passages won. */
const johnWon = markSeenOnMap(win(genesisWon, 'jhn-001', 'jhn-002'), ['jhn-001', 'jhn-002']);
const isJohn = (id: string) => id.startsWith('j');

describe('hidden books: the setting', () => {
  it('leaves out every hidden book unless the build names it', () => {
    expect([...leftOutBooks(undefined)]).toEqual(['JHN']);
    expect([...leftOutBooks('')]).toEqual(['JHN']);
    expect([...leftOutBooks('JHN')]).toEqual([]);
    expect([...leftOutBooks(HIDDEN_BOOKS.join(', '))]).toEqual([]);
  });

  it('refuses a name that is not a hidden book, so a typing mistake is noticed', () => {
    expect(() => leftOutBooks('JOHN')).toThrow(/JOHN/);
  });
});

describe('the game with John hidden: content', () => {
  it('has only the 68 Genesis passages, verses and plans', () => {
    expect(genesis.ENCOUNTERS).toHaveLength(68);
    expect(new Set(genesis.ENCOUNTERS.map((e) => e.book))).toEqual(new Set(['GEN']));
    expect([...genesis.BIBLE.keys()]).toEqual(['GEN']);
    expect(genesis.PLANS).toEqual([]);
    expect(genesis.TRIALS.map((t) => t.id)).toEqual(['cave-creation']);
    expect(ENCOUNTERS).toHaveLength(170); // the tests themselves run with John included
  });

  it('ends the story with Joseph, and falls back to Genesis when asked for a John passage', () => {
    expect(genesis.nextEncounter('gen-168')).toBeNull();
    expect(genesis.nextEncounter('jhn-001')).toBeNull();
    expect(genesis.isBuilt('jhn-001')).toBe(false);
    expect(genesis.getEncounter('jhn-001').id).toBe('gen-001');
  });

  it('gives enough to forge every recipe', () => {
    const save = recordTrialWin(genesisWon, 'cave-creation').save;
    expect([...knownRecipes(save, genesis.RUNE_SOURCES)].sort()).toEqual([...RECIPE_IDS].sort());
    for (const id of RECIPE_IDS) {
      const lower = previousTier(id);
      const steps: RecipeId[] = lower ? [lower, lower, id] : [id];
      const after = steps.reduce((s, r) => forge(s, genesis.RUNE_SOURCES, r), save);
      expect(
        after.forged.map((f) => f.recipe),
        id,
      ).toEqual(steps);
    }
  });
});

describe('the game with John hidden: maps', () => {
  it('opens only the Genesis maps, even with everything unlocked', () => {
    for (const save of [genesisWon, johnWon])
      for (const unlockAll of [false, true]) {
        expect(unlockedMaps(save, unlockAll, LEFT_OUT)).toEqual(['genesis', 'egypt']);
        expect(mapUnlocked(save, 'john-1', unlockAll, LEFT_OUT)).toBe(false);
      }
  });

  it('puts no signpost to John on the map Joseph ends on', () => {
    expect(signpostsOn(genesisWon, 'egypt').map((m) => m.id)).toEqual(['john-1']);
    expect(signpostsOn(genesisWon, 'egypt', false, LEFT_OUT)).toEqual([]);
    expect(signpostsOn(genesisWon, 'egypt', true, LEFT_OUT)).toEqual([]);
    expect(signpostsOn(genesisWon, 'genesis', false, LEFT_OUT).map((m) => m.id)).toEqual(['egypt']);
  });

  it('has no John place in any state, and reveals none', () => {
    for (const save of [genesisWon, johnWon])
      for (const unlockAll of [false, true]) {
        const states = nodeStates(save, unlockAll, genesis.isBuilt, LEFT_OUT);
        expect(states.map((n) => n.id)).toEqual(IDS);
        expect(states.every((n) => n.state === 'done')).toBe(true);
        expect(newlyRevealed(save, unlockAll, genesis.isBuilt, LEFT_OUT)).toEqual(IDS);
      }
    expect(trialStates(genesisWon, false, LEFT_OUT)).toEqual([
      { id: 'cave-creation', state: 'open' },
    ]);
  });

  it('starts on the Joseph map, whatever was won in John', () => {
    expect(startMap(johnWon)).toBe('john-1');
    expect(startMap(genesisWon, false, genesis.isBuilt, LEFT_OUT)).toBe('egypt');
    expect(startMap(johnWon, false, genesis.isBuilt, LEFT_OUT)).toBe('egypt');
    expect(startMap(win(newSave(), 'jhn-034'), true, genesis.isBuilt, LEFT_OUT)).toBe('genesis');
  });
});

describe('the game with John hidden: Story Cards and progress', () => {
  it('groups and counts only Genesis windows', () => {
    expect(storyGroups(IDS).map((g) => g.name)).toEqual([
      'Beginnings',
      'Noah and the Flood',
      'The Tower of Babel',
      'Escape from Sodom',
      'Joseph in Egypt',
    ]);
    const cards = cardPages(johnWon, IDS, 10).flatMap((p) => p.cards);
    expect(cards).toHaveLength(68);
    expect(cards.filter((c) => isJohn(c.id))).toEqual([]);
    expect(newCards(johnWon, IDS).filter(isJohn)).toEqual([]);
  });

  it('counts only Genesis stars and passages on the map and the Character screen', () => {
    expect(totalStars(johnWon, genesis.ENCOUNTERS)).toBe(68 * 3);
    expect(characterSheet(johnWon, genesis.RUNE_SOURCES)).toMatchObject({
      stars: 68 * 3,
      passagesDone: 68,
    });
  });

  it('keeps John wins in the save while Genesis is played', () => {
    let save = loadSave(JSON.stringify(johnWon));
    save = markSeenOnMap(
      save,
      newlyRevealed(save, false, genesis.isBuilt, LEFT_OUT), // what opening the map does
    );
    save = loadSave(JSON.stringify(win(save, 'gen-001')));
    expect(save.completed['jhn-001']).toEqual({ stars: 3, bestAccuracy: 1 });
    expect(save.completed['jhn-002']).toEqual({ stars: 3, bestAccuracy: 1 });
    expect(save.seenOnMap).toContain('jhn-002');
    // Back in a build with John, the player carries on where they were.
    expect(startMap(save)).toBe('john-1');
    expect(nodeStates(save).find((n) => n.id === 'jhn-003')!.state).toBe('open');
  });
});

describe('the game with John hidden: blessings', () => {
  const HIDDEN = genesis.RUNE_SOURCES;
  const EMPTY = { sword: [null, null], shield: [null, null] };
  /** Two of John's blessings in every item. */
  const JOHN_SLOTS = {
    sword: ['jhn-001', 'jhn-004'], // Might, Zeal
    shield: ['jhn-002', 'jhn-006'],
    breastplate: ['jhn-005', 'jhn-008'],
    sandals: ['jhn-003', 'jhn-007'],
  };
  const JOHN_IDS = Object.values(JOHN_SLOTS).flat();
  const johnSet = { ...win(genesisWon, ...JOHN_IDS), runes: JOHN_SLOTS };

  it('has no John blessing in the bag, in a slot or in a fight', () => {
    expect(ownedRunes(johnSet, HIDDEN).filter((r) => isJohn(r.id))).toEqual([]);
    expect(validSlots(johnSet, HIDDEN)).toMatchObject(EMPTY);
    expect(heroLoadout(johnSet, HIDDEN)).toEqual(heroLoadout(genesisWon, HIDDEN));
  });

  it('keeps every John blessing in its slot when new ones are won meanwhile', () => {
    let s = recordTrialWin(johnSet, 'cave-creation').save;
    s = autoSetOnTrialWin(s, HIDDEN, 'cave-creation');
    s = autoSetOnFirstWin(s, HIDDEN, 'gen-005'); // opened the Shield
    s = loadSave(JSON.stringify(s));
    expect(validSlots(s, RUNE_SOURCES)).toEqual(JOHN_SLOTS);
  });

  it('sets a blessing won meanwhile into a slot that is really empty', () => {
    const s = { ...johnSet, runes: { ...JOHN_SLOTS, sword: ['jhn-001', null] } };
    expect(autoSetOnFirstWin(s, HIDDEN, 'gen-001').runes).toEqual({
      ...JOHN_SLOTS,
      sword: ['jhn-001', 'gen-001'],
    });
  });

  it('lets the player use a slot, and changes no other one', () => {
    let s = setRune(johnSet, HIDDEN, 'gen-001', 'sword', 1);
    expect(validSlots(s, HIDDEN).sword).toEqual([null, 'gen-001']);
    expect(validSlots(s, RUNE_SOURCES)).toEqual({ ...JOHN_SLOTS, sword: ['jhn-001', 'gen-001'] });
    // Taken out again, the slot stays empty: the player chose that.
    s = clearSlot(s, HIDDEN, 'sword', 1);
    expect(validSlots(s, RUNE_SOURCES)).toEqual({ ...JOHN_SLOTS, sword: ['jhn-001', null] });
    // The John blessing it took the place of is still owned.
    expect(ownedRunes(s, RUNE_SOURCES).find((r) => r.id === 'jhn-004')!.slot).toBeNull();
    // A slot that looks empty has nothing to take out.
    expect(clearSlot(johnSet, HIDDEN, 'sword', 0)).toBe(johnSet);
  });

  it('offers a really empty slot before one that a John blessing holds', () => {
    const s = { ...johnSet, runes: { ...JOHN_SLOTS, sword: ['jhn-001', null] } };
    expect(freeSlot(s, HIDDEN, 'sword')).toBe(1);
    expect(freeSlot(johnSet, HIDDEN, 'sword')).toBe(0);
    expect(freeSlot(johnSet, RUNE_SOURCES, 'sword')).toBeNull();
  });

  it('keeps John slots when something is forged meanwhile', () => {
    const s = forge(johnSet, HIDDEN, 'might-2');
    expect(s.forged).toHaveLength(1);
    expect(validSlots(s, RUNE_SOURCES)).toEqual(JOHN_SLOTS);
  });

  it('still drops John ids from a save that never won them, or has them twice', () => {
    const runes = { ...JOHN_SLOTS, sword: ['jhn-001', 'jhn-001'], shield: ['jhn-050', 'jhn-999'] };
    const s = setRune({ ...johnSet, runes }, HIDDEN, 'gen-007', 'breastplate', 0);
    expect(s.runes).toEqual({
      ...JOHN_SLOTS,
      sword: ['jhn-001', null],
      shield: [null, null],
      breastplate: ['gen-007', 'jhn-008'],
    });
  });

  describe('forged with a John blessing', () => {
    const forged = (id: string, recipe: RecipeId, ...from: [string, string]) => ({
      id,
      recipe,
      from,
    });
    /** One Might II from Genesis and John, and one from John alone. */
    const made = {
      ...win(johnSet, 'jhn-027', 'jhn-033'),
      runes: newSave().runes,
      forged: [
        forged('forge-1', 'might-2', 'gen-001', 'jhn-001'),
        forged('forge-2', 'might-2', 'jhn-027', 'jhn-033'),
      ],
    };
    const might = (s: typeof made, sources: typeof HIDDEN) =>
      ownedRunes(s, sources)
        .filter((r) => r.kind === 'might' && !isJohn(r.id))
        .map((r) => `${r.id} ${r.tier}`);

    it('stays forged and set, and its ingredients stay used up', () => {
      const s = setRune(made, RUNE_SOURCES, 'forge-1', 'sword', 1);
      expect(might(s, HIDDEN)).toEqual(might(s, RUNE_SOURCES));
      expect(might(s, HIDDEN)).toContain('forge-1 2');
      expect(might(s, HIDDEN)).not.toContain('gen-001 1');
      expect(validSlots(s, HIDDEN).sword).toEqual([null, 'forge-1']);
    });

    it('can be forged further, and nothing is lost or doubled when John is back', () => {
      let s = forge(made, HIDDEN, 'might-2');
      expect(s.forged[2]!.from).toEqual(['gen-003', 'gen-118']); // not gen-001
      s = forge(s, HIDDEN, 'might-3');
      expect(s.forged[3]!.from).toEqual(['forge-1', 'forge-2']);
      const now = might(s, HIDDEN);
      expect(now.slice(-2)).toEqual(['forge-3 2', 'forge-4 3']);
      expect(might(loadSave(JSON.stringify(s)), RUNE_SOURCES)).toEqual(now);
    });

    it('still ignores forgings the rules do not allow', () => {
      for (const from of [
        ['gen-001', 'jhn-050'], // never won
        ['gen-002', 'jhn-001'], // gen-002 is Zeal
        ['jhn-001', 'jhn-001'], // one blessing twice
        ['gen-001', 'gen-999'], // no such passage
      ] as [string, string][]) {
        const s = { ...johnSet, forged: [forged('forge-1', 'might-2', ...from)] };
        expect(might(s, HIDDEN), String(from)).toEqual(might({ ...s, forged: [] }, HIDDEN));
      }
      // A John blessing already used up can't be used again, nor be set.
      const twice = {
        ...made,
        forged: [...made.forged, forged('forge-3', 'might-2', 'gen-003', 'jhn-001')],
        runes: JOHN_SLOTS,
      };
      expect(might(twice, HIDDEN)).toEqual(might(made, HIDDEN));
      expect(setRune(twice, HIDDEN, 'gen-007', 'breastplate', 0).runes.sword).toEqual([
        null,
        'jhn-004',
      ]);
    });
  });
});
