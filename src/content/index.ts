import { buildTrial, validateTrials, type Trial } from '../core/caveRun/trial';
import { BOOK_ORDER, parseVpl, type Bible } from '../core/content/bible';
import { buildEncounter, canonicalOrder, validateCollection } from '../core/content/build';
import { buildPlan, orderPlans, type Plan } from '../core/content/plan';
import type { Encounter } from '../core/content/types';
import { alwaysBefore, nextOnMap } from '../core/map/worldMap';
import { recipeErrors, runeSources, type RuneSource } from '../core/progress/runes';

/**
 * ContentService (docs/DESIGN.md §3.1): loads every encounter file, resolves its verses from the
 * kid-friendly retelling in content/source/retelling/, and validates it. Any content mistake throws at startup (and in CI).
 */
export { BOOK_ORDER };

const files = import.meta.glob('../../content/encounters/**/*.json', {
  eager: true,
  import: 'default',
});

/** Every book retold so far: one file per book, content/source/retelling/<CODE>.txt. */
const sources = import.meta.glob('../../content/source/retelling/*.txt', {
  eager: true,
  query: '?raw',
  import: 'default',
}) as Record<string, string>;

export const BIBLE: Bible = Object.values(sources).reduce<Bible>(
  (bible, text) => parseVpl(text, bible),
  new Map(),
);

/** Encounter plans for books retold after Genesis: content/plans/<BOOK>.json (core/content/plan.ts). */
const planFiles = import.meta.glob('../../content/plans/*.json', {
  eager: true,
  import: 'default',
});

export const PLANS: readonly Plan[] = orderPlans(
  Object.entries(planFiles).map(([path, raw]) => buildPlan(raw, path.replace('../../', ''))),
);

export const ENCOUNTERS: readonly Encounter[] = (() => {
  const built = Object.entries(files).map(([path, raw]) =>
    buildEncounter(raw, BIBLE, path.replace('../../', '')),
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
  return canonicalOrder(built, BOOK_ORDER);
})();

/** True when the passage for a map location is written (others show as "coming soon"). */
export function isBuilt(id: string): boolean {
  return ENCOUNTERS.some((e) => e.id === id);
}

export function getEncounter(id: string | undefined): Encounter {
  return ENCOUNTERS.find((e) => e.id === id) ?? (ENCOUNTERS[0] as Encounter);
}

/**
 * The encounter that follows `id` on its map trail, or null at the end of a path or at a fork
 * (where the player chooses the next path on the map).
 */
export function nextEncounter(id: string): Encounter | null {
  const next = nextOnMap(id);
  return ENCOUNTERS.find((e) => e.id === next) ?? null;
}

const trialFiles = import.meta.glob('../../content/trials/*.json', {
  eager: true,
  import: 'default',
});

/** Cave Run trials (content/trials/), validated against the encounters at startup. */
export const TRIALS: readonly Trial[] = (() => {
  const built = Object.entries(trialFiles).map(([path, raw]) =>
    buildTrial(raw, ENCOUNTERS, path.replace('../../', '')),
  );
  const errors = validateTrials(built);
  if (errors.length > 0) throw new Error(`Trial errors:\n${errors.join('\n')}`);
  return built;
})();

/**
 * Everything that awards a blessing: the encounters plus each trial's blessings. Pass this (not
 * ENCOUNTERS) to the blessing rules in core/progress/runes.ts.
 */
export const RUNE_SOURCES: readonly RuneSource[] = (() => {
  const sources = runeSources(ENCOUNTERS, TRIALS);
  // Recipes only where every way there has already given their ingredients.
  const errors = recipeErrors(sources, alwaysBefore);
  if (errors.length > 0) throw new Error(`Recipe errors:\n${errors.join('\n')}`);
  return sources;
})();

export function getTrial(id: string | undefined): Trial {
  return TRIALS.find((t) => t.id === id) ?? (TRIALS[0] as Trial);
}
