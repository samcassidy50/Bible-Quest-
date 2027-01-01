import { describe, expect, it } from 'vitest';
import { ENCOUNTERS, loadContent } from '../../src/content';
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
import { forge, knownRecipes } from '../../src/core/progress/runes';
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
