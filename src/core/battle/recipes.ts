import { MIX_IDS, MIXES, TIERED_RUNES, type BlessingKind, type RuneTier } from './runes';

/**
 * Forge recipes (docs/DESIGN.md §2.5): the only way to combine blessings. A recipe is found on a
 * passage or in a Cave Run (`recipe` in its file) and can be used again as often as the hero has
 * its ingredients, which the forge uses up.
 *
 * - Tier II: two plain blessings of a tiered kind make one tier II (`might-2`).
 * - Tier III: two tier IIs of that kind make one tier III, the top tier (`might-3`).
 * - Mix: one plain blessing of each kind of an item make one new blessing with both effects
 *   (`valor` = Might + Zeal). A mix is final and never goes back into the forge.
 */
export const RECIPE_IDS = [
  'might-2',
  'zeal-2',
  'life-2',
  'guard-2',
  'renewal-2',
  'might-3',
  'zeal-3',
  'life-3',
  'guard-3',
  'renewal-3',
  ...MIX_IDS,
] as const;
export type RecipeId = (typeof RECIPE_IDS)[number];

/** One blessing a recipe takes or makes. */
export interface Ingredient {
  kind: BlessingKind;
  tier: RuneTier;
}

export interface Recipe {
  id: RecipeId;
  /** The two blessings it uses up. */
  inputs: readonly [Ingredient, Ingredient];
  output: Ingredient;
}

function build(): Record<RecipeId, Recipe> {
  const out = {} as Record<RecipeId, Recipe>;
  for (const kind of TIERED_RUNES) {
    out[`${kind}-2`] = {
      id: `${kind}-2`,
      inputs: [
        { kind, tier: 1 },
        { kind, tier: 1 },
      ],
      output: { kind, tier: 2 },
    };
    out[`${kind}-3`] = {
      id: `${kind}-3`,
      inputs: [
        { kind, tier: 2 },
        { kind, tier: 2 },
      ],
      output: { kind, tier: 3 },
    };
  }
  for (const id of MIX_IDS) {
    const [a, b] = MIXES[id].parts;
    out[id] = {
      id,
      inputs: [
        { kind: a, tier: 1 },
        { kind: b, tier: 1 },
      ],
      output: { kind: id, tier: 1 },
    };
  }
  return out;
}

export const RECIPES: Record<RecipeId, Recipe> = build();

/** The recipe that makes the previous tier of this one's output (`might-3` → `might-2`). */
export function previousTier(id: RecipeId): RecipeId | null {
  const r = RECIPES[id];
  return r.output.tier === 3 ? (`${r.output.kind}-2` as RecipeId) : null;
}

/**
 * How many plain blessings of each kind one forging of this recipe uses up in the end
 * (a tier III takes four plain ones through two tier IIs).
 */
export function plainNeeded(id: RecipeId): Partial<Record<BlessingKind, number>> {
  const out: Partial<Record<BlessingKind, number>> = {};
  for (const input of RECIPES[id].inputs) {
    const n = input.tier === 3 ? 4 : input.tier === 2 ? 2 : 1;
    out[input.kind] = (out[input.kind] ?? 0) + n;
  }
  return out;
}
