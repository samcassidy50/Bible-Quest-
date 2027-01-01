import { LEFT_OUT_BOOKS } from '../config';
import { buildTrial, validateTrials, type Trial } from '../core/caveRun/trial';
import { BOOK_ORDER, parseVpl, type Bible } from '../core/content/bible';
import { buildEncounter, canonicalOrder, validateCollection } from '../core/content/build';
import type { LeftOutBooks } from '../core/content/hiddenBooks';
import { buildPlan, orderPlans, type Plan } from '../core/content/plan';
import type { Encounter } from '../core/content/types';
import { alwaysBefore, nextOnMap, trialNode, worldMap } from '../core/map/worldMap';
import { recipeErrors, runeSources, type RuneSource } from '../core/progress/runes';

/**
 * ContentService (docs/DESIGN.md §3.1): loads every encounter file, resolves its verses from the
 * kid-friendly retelling in content/source/retelling/, and validates it. Any content mistake throws at startup (and in CI).
 */
export { BOOK_ORDER };

const files = import.meta.glob('../../content/encounters/**/*.json', {
  eager: true,
  import: 'default',
}) as Record<string, { passage?: string }>;

/** Every book retold so far: one file per book, content/source/retelling/<CODE>.txt. */
const sources = import.meta.glob('../../content/source/retelling/*.txt', {
  eager: true,
  query: '?raw',
  import: 'default',
}) as Record<string, string>;

/** Encounter plans for books retold after Genesis: content/plans/<BOOK>.json (core/content/plan.ts). */
const planFiles = import.meta.glob('../../content/plans/*.json', {
  eager: true,
  import: 'default',
}) as Record<string, { book?: string }>;

const trialFiles = import.meta.glob('../../content/trials/*.json', {
  eager: true,
  import: 'default',
}) as Record<string, { id?: string }>;

export interface Content {
  BIBLE: Bible;
  PLANS: readonly Plan[];
  ENCOUNTERS: readonly Encounter[];
  /** Cave Run trials (content/trials/), validated against the encounters. */
  TRIALS: readonly Trial[];
  /**
   * Everything that awards a blessing: the encounters plus each trial's blessings. Pass this (not
   * ENCOUNTERS) to the blessing rules in core/progress/runes.ts.
   */
  RUNE_SOURCES: readonly RuneSource[];
  /** True when the passage for a map location is written (others show as "coming soon"). */
  isBuilt(id: string): boolean;
  /** The passage, or the first one when there is no such passage in this build. */
  getEncounter(id: string | undefined): Encounter;
  /**
   * The encounter that follows `id` on its map trail, or null at the end of a path or at a fork
   * (where the player chooses the next path on the map).
   */
  nextEncounter(id: string): Encounter | null;
  getTrial(id: string | undefined): Trial;
}

/**
 * Builds and checks the content without the books left out (core/content/hiddenBooks.ts): their
 * verses, plans, passages, Cave Runs and rewards don't exist for the rest of the game.
 */
export function loadContent(leftOut: LeftOutBooks): Content {
  /** The files that stay, with the path each is named by in error messages. */
  const kept = <T>(all: Record<string, T>, book: (raw: T, path: string) => string | undefined) =>
    Object.entries(all)
      .filter(([path, raw]) => !leftOut.has(book(raw, path) ?? ''))
      .map(([path, raw]) => [path.replace('../../', ''), raw] as const);

  const BIBLE = kept(sources, (_, path) => /(\w+)\.txt$/.exec(path)?.[1]).reduce<Bible>(
    (bible, [, text]) => parseVpl(text, bible),
    new Map(),
  );

  const PLANS = orderPlans(
    kept(planFiles, (raw) => raw.book).map(([path, raw]) => buildPlan(raw, path)),
  );

  const built = kept(files, (raw) => raw.passage?.split(' ')[0]).map(([path, raw]) =>
    buildEncounter(raw, BIBLE, path),
  );
  const errors = validateCollection(built);
  // A planned passage is built as planned: same id, same verses.
  const planned = new Map(PLANS.flatMap((p) => p.passages.map((e) => [e.id, e.passage] as const)));
  for (const e of built) {
    const passage = planned.get(e.id);
    if (passage !== undefined && passage !== e.passage)
      errors.push(`${e.id}: passage ${e.passage} differs from its plan (${passage})`);
  }
  if (errors.length > 0) throw new Error(`Content errors:\n${errors.join('\n')}`);
  const ENCOUNTERS = canonicalOrder(built, BOOK_ORDER);

  // A cave belongs to the book of the map it stands on.
  const caveBook = (id = '') => {
    const cave = trialNode(id);
    return cave && worldMap(cave.map).book;
  };
  const TRIALS = kept(trialFiles, (raw) => caveBook(raw.id)).map(([path, raw]) =>
    buildTrial(raw, ENCOUNTERS, path),
  );
  const trialErrors = validateTrials(TRIALS);
  if (trialErrors.length > 0) throw new Error(`Trial errors:\n${trialErrors.join('\n')}`);

  const RUNE_SOURCES = runeSources(ENCOUNTERS, TRIALS);
  // Recipes only where every way there has already given their ingredients.
  const recipeProblems = recipeErrors(RUNE_SOURCES, alwaysBefore);
  if (recipeProblems.length > 0) throw new Error(`Recipe errors:\n${recipeProblems.join('\n')}`);

  const find = (id: string | null | undefined) => ENCOUNTERS.find((e) => e.id === id);
  return {
    BIBLE,
    PLANS,
    ENCOUNTERS,
    TRIALS,
    RUNE_SOURCES,
    isBuilt: (id) => !!find(id),
    getEncounter: (id) => find(id) ?? (ENCOUNTERS[0] as Encounter),
    nextEncounter: (id) => find(nextOnMap(id)) ?? null,
    getTrial: (id) => TRIALS.find((t) => t.id === id) ?? (TRIALS[0] as Trial),
  };
}

/** The content of this build. */
export const {
  BIBLE,
  PLANS,
  ENCOUNTERS,
  TRIALS,
  RUNE_SOURCES,
  isBuilt,
  getEncounter,
  nextEncounter,
  getTrial,
} = loadContent(LEFT_OUT_BOOKS);
