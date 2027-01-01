import { RECIPE_IDS, RECIPES } from '../battle/recipes';
import { ITEM_IDS, RUNE_SLOTS, type SetRune } from '../battle/runes';
import type { Encounter } from '../content/types';
import {
  newSave,
  ownedArmor,
  recordTrialWin,
  recordVictory,
  type SaveData,
} from '../progress/progress';
import {
  autoSetOnFirstWin,
  autoSetOnTrialWin,
  canForge,
  forge,
  heroLoadout,
  ownedRunes,
  setRune,
  type OwnedRune,
  type RuneSource,
} from '../progress/runes';
import {
  playPassage,
  type PassageResult,
  type PassageSetup,
  type Picker,
  type Skill,
} from './passage';

/** A whole playthrough, passage by passage, with the real rewards, blessings and Forge. */

export interface World {
  encounters: readonly Encounter[];
  sources: readonly RuneSource[];
  /** Cave Runs: won right after their last passage. */
  trials: readonly { id: string; passages: readonly string[] }[];
}

/**
 * What the player does with blessings. `auto`: never opens the Equipment screen. Otherwise forges
 * whatever it can, then wears the two blessings per item that `worth` rates highest.
 */
export type Outfitter = 'auto' | ((rune: SetRune) => number);

export function setupFor(save: SaveData, e: Encounter, world: World): PassageSetup {
  const armor = ownedArmor(save, world.sources);
  return {
    waves: e.waves,
    orbs: e.sections.map((s) => s.orbs.length),
    loadout: heroLoadout(save, world.sources),
    specials: armor.specials,
    ultimate: armor.ultimate,
  };
}

/** The save after winning `e` for the first time, with its rewards put on. */
export function winPassage(
  save: SaveData,
  e: Encounter,
  world: World,
  outfit: Outfitter = 'auto',
): SaveData {
  let next = autoSetOnFirstWin(recordVictory(save, e.id, 1, 1).save, world.sources, e.id);
  for (const t of world.trials)
    if (t.passages.at(-1) === e.id)
      next = autoSetOnTrialWin(recordTrialWin(next, t.id).save, world.sources, t.id);
  return outfit === 'auto' ? next : dress(next, world.sources, outfit);
}

function dress(
  save: SaveData,
  sources: readonly RuneSource[],
  worth: (rune: SetRune) => number,
): SaveData {
  let next = save;
  // Top tiers first, then tier IIs, then mixes.
  const order = [...RECIPE_IDS].sort((a, b) => RECIPES[b].output.tier - RECIPES[a].output.tier);
  for (let again = true; again;) {
    again = false;
    for (const id of order)
      while (canForge(next, sources, id)) {
        next = forge(next, sources, id);
        again = true;
      }
  }
  for (const item of ITEM_IDS) {
    const best = ownedRunes(next, sources)
      .filter((r) => r.item === item)
      .sort((a: OwnedRune, b: OwnedRune) => worth(b) - worth(a))
      .slice(0, RUNE_SLOTS);
    best.forEach((r, i) => (next = setRune(next, sources, r.id, item, i)));
  }
  return next;
}

export interface PassageLog {
  id: string;
  /** Every try at the passage; the last one is the win (unless it was given up on). */
  tries: PassageResult[];
}

/** Plays every passage in map order, trying each again after a loss, up to `maxTries` times. */
export function playCampaign(
  world: World,
  skill: Skill,
  pick: Picker,
  seed: number,
  outfit: Outfitter = 'auto',
  maxTries = 50,
): { logs: PassageLog[]; save: SaveData } {
  let save = newSave();
  const logs = world.encounters.map((e, i) => {
    const setup = setupFor(save, e, world);
    const tries: PassageResult[] = [];
    do {
      tries.push(playPassage(setup, skill, pick, seed * 100_003 + i * 1_009 + tries.length));
    } while (!tries.at(-1)!.victory && tries.length < maxTries);
    save = winPassage(save, e, world, outfit);
    return { id: e.id, tries };
  });
  return { logs, save };
}
