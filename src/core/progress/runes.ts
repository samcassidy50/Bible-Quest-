import {
  ITEM_IDS,
  RUNE_SLOTS,
  RUNES,
  runeLoadout,
  type BlessingKind,
  type ItemId,
  type RuneId,
  type RuneLoadout,
  type RuneTier,
  type SetRune,
} from '../battle/runes';
import {
  plainNeeded,
  previousTier,
  RECIPE_IDS,
  RECIPES,
  type Ingredient,
  type RecipeId,
} from '../battle/recipes';
import type { SpecialId } from '../battle/types';
import { bookOfPlace } from '../map/worldMap';
import { ownedArmor, type SaveData } from './progress';
import type { ReadingGear } from '../scripture/reading';

/**
 * The hero's blessings (docs/DESIGN.md §2.5): each passage awards one blessing the first time it is won
 * (`rune` in its encounter file) or, on some passages, a Forge recipe instead (`recipe`); each Cave
 * Run trial awards its blessings and recipe on its first win (§2.7). The player sets blessings into
 * their items' slots, and combines them at the Forge by recipe. A blessing is known by the id of what
 * awarded it (a passage id, or `<trial id>#<kind>`), or by `forge-<n>` once forged, so two
 * blessings of the same kind stay distinct.
 *
 * A build that leaves a hidden book out (core/content/hiddenBooks.ts) has none of its sources, but
 * the save may hold blessings won in it. They are not shown and do nothing meanwhile, and every rule
 * that changes a save keeps them, so they are as they were when the book is back.
 */

/** The part of an encounter (or a trial's blessing or recipe) the blessing rules read. */
export interface RuneSource {
  id: string;
  rune?: RuneId;
  /** A Forge recipe awarded instead of a blessing. */
  recipe?: RecipeId;
  unlocks?: SpecialId | 'ultimate';
  /** Set for a Cave Run reward: earned once this trial is won (not by winning `id`). */
  trial?: string;
}

/** The part of a Cave Run trial the blessing rules read. */
export interface TrialRewards {
  id: string;
  passages: readonly string[];
  blessings: readonly RuneId[];
  recipe?: RecipeId;
}

/** True once the blessing (or armor, or recipe) this source awards has been earned. */
export function earned(save: SaveData, source: RuneSource): boolean {
  return source.trial ? (save.trials[source.trial]?.wins ?? 0) > 0 : source.id in save.completed;
}

/** The id a trial's blessing of `kind` is known by in the save. */
export const trialRuneId = (trialId: string, kind: RuneId): string => `${trialId}#${kind}`;
/** The id of a trial's recipe source. */
export const trialRecipeId = (trialId: string): string => `${trialId}#recipe`;

/**
 * The encounters plus every trial's blessings and recipe, each trial's placed after its last
 * passage (the order rewards are awarded along the map). Pass this to the blessing rules.
 */
export function runeSources<E extends RuneSource>(
  encounters: readonly E[],
  trials: readonly TrialRewards[],
): (E | RuneSource)[] {
  const after = new Map<string, RuneSource[]>();
  for (const t of trials) {
    const last = t.passages[t.passages.length - 1]!;
    const list = after.get(last) ?? [];
    for (const kind of t.blessings)
      list.push({ id: trialRuneId(t.id, kind), rune: kind, trial: t.id });
    if (t.recipe) list.push({ id: trialRecipeId(t.id), recipe: t.recipe, trial: t.id });
    after.set(last, list);
  }
  return encounters.flatMap((e) => [e, ...(after.get(e.id) ?? [])]);
}

export interface OwnedRune {
  /** What awarded it: a passage id, `<trial id>#<kind>`, or `forge-<n>` (its id in the save). */
  id: string;
  kind: BlessingKind;
  item: ItemId;
  /** 2 or 3 once forged up a tier (kinds without tiers and mixes are always 1). */
  tier: RuneTier;
  /** Where it is set, or null while it waits in the bag. */
  slot: { item: ItemId; index: number } | null;
}

// ── Recipes ─────────────────────────────────────────────────────────────────

/** The recipes the hero has found, in the order they were awarded (each once). */
export function knownRecipes(save: SaveData, sources: readonly RuneSource[]): RecipeId[] {
  const out: RecipeId[] = [];
  for (const s of sources)
    if (s.recipe && earned(save, s) && !out.includes(s.recipe)) out.push(s.recipe);
  return out;
}

/** Found recipes the player hasn't seen at the Forge yet (the Equipment and Forge buttons glow). */
export function newRecipes(save: SaveData, sources: readonly RuneSource[]): RecipeId[] {
  return knownRecipes(save, sources).filter((r) => !save.recipesSeen.includes(r));
}

/** Marks every found recipe as seen (the player opened the Forge). */
export function markRecipesSeen(save: SaveData, sources: readonly RuneSource[]): SaveData {
  const fresh = newRecipes(save, sources);
  return fresh.length === 0 ? save : { ...save, recipesSeen: [...save.recipesSeen, ...fresh] };
}

// ── What the hero owns ──────────────────────────────────────────────────────

/** Whether `id` was won in a hidden book this build leaves out, so that it has no source here. */
function wonInHiddenBook(save: SaveData, sources: readonly RuneSource[], id: string): boolean {
  const [place, kind] = id.split('#') as [string, string?];
  const book = bookOfPlace(place);
  if (!book || sources.some((s) => bookOfPlace(s.trial ?? s.id) === book)) return false;
  return kind ? (save.trials[place]?.wins ?? 0) > 0 : place in save.completed;
}

interface Held {
  kind: BlessingKind;
  tier: RuneTier;
}

interface Holdings {
  /** The blessings held, in award order then forge order. */
  held: Map<string, Held>;
  /** Ids of the blessings used up at the Forge. */
  usedUp: Set<string>;
}

/**
 * The forgings that still make sense, replayed in order over the blessings earned: each needs a
 * known recipe and two distinct blessings still held that match its inputs. Hand-edited saves
 * can't forge what the rules don't allow.
 *
 * A blessing won in a hidden book counts as matching, because its kind isn't known here: what the
 * player forged with it stays theirs, and every forging comes out the same with the book and without.
 */
function holdings(save: SaveData, sources: readonly RuneSource[]): Holdings {
  const held = new Map<string, Held>();
  const usedUp = new Set<string>();
  for (const s of sources) if (s.rune && earned(save, s)) held.set(s.id, { kind: s.rune, tier: 1 });
  const known = new Set(knownRecipes(save, sources));
  const ingredient = (id: string): Held | 'hidden' | undefined =>
    held.get(id) ?? (!usedUp.has(id) && wonInHiddenBook(save, sources, id) ? 'hidden' : undefined);
  for (const f of save.forged) {
    const recipe = RECIPES[f.recipe];
    if (!known.has(f.recipe) || !f.id.startsWith('forge-') || held.has(f.id)) continue;
    const a = ingredient(f.from[0]);
    const b = ingredient(f.from[1]);
    if (!a || !b || f.from[0] === f.from[1]) continue;
    const [x, y] = recipe.inputs;
    const fits = (h: Held | 'hidden', i: Ingredient) =>
      h === 'hidden' ? i.tier === 1 : h.kind === i.kind && h.tier === i.tier;
    if (!((fits(a, x) && fits(b, y)) || (fits(a, y) && fits(b, x)))) continue;
    for (const id of f.from) {
      held.delete(id);
      usedUp.add(id);
    }
    held.set(f.id, { ...recipe.output });
  }
  return { held, usedUp };
}

/** Blessings held now, in the order they were awarded (forged ones last, in forge order). */
export function ownedRunes(save: SaveData, sources: readonly RuneSource[]): OwnedRune[] {
  const has = holdings(save, sources);
  const placed = new Map<string, { item: ItemId; index: number }>();
  const slots = validSlots(save, sources, has);
  for (const item of ITEM_IDS)
    slots[item].forEach((id, index) => {
      if (id) placed.set(id, { item, index });
    });
  return [...has.held].map(([id, h]) => ({
    id,
    kind: h.kind,
    item: RUNES[h.kind].item,
    tier: h.tier,
    slot: placed.get(id) ?? null,
  }));
}

/** The sword is carried from the start; the other items open when their armor is earned. */
export function itemOpen(save: SaveData, sources: readonly RuneSource[], item: ItemId): boolean {
  return item === 'sword' || ownedArmor(save, sources).specials.includes(item);
}

type Slots = Record<ItemId, (string | null)[]>;

/**
 * The save's slots with anything that no longer fits removed: blessings not (or no longer) held,
 * blessings in the wrong item, items not yet open, and duplicates. Old or hand-edited saves never
 * give the hero blessings they have not earned. A hidden book's blessings stay, for the rules that
 * change a save: everything else uses validSlots, where they are left out.
 */
function slotsToKeep(
  save: SaveData,
  sources: readonly RuneSource[],
  { held, usedUp } = holdings(save, sources),
): Slots {
  const seen = new Set<string>();
  const fits = (id: string, item: ItemId) => {
    const h = held.get(id);
    if (h) return RUNES[h.kind].item === item;
    return !usedUp.has(id) && wonInHiddenBook(save, sources, id);
  };
  const out = {} as Slots;
  for (const item of ITEM_IDS) {
    const open = itemOpen(save, sources, item);
    out[item] = Array.from({ length: RUNE_SLOTS }, (_, i) => {
      const id = save.runes[item][i] ?? null;
      if (!id || !open || seen.has(id) || !fits(id, item)) return null;
      seen.add(id);
      return id;
    });
  }
  return out;
}

/** The blessings that are really set in the hero's items: what the player sees and fights with. */
export function validSlots(
  save: SaveData,
  sources: readonly RuneSource[],
  has = holdings(save, sources),
): Slots {
  const slots = slotsToKeep(save, sources, has);
  for (const item of ITEM_IDS)
    slots[item] = slots[item].map((id) => (id && has.held.has(id) ? id : null));
  return slots;
}

/**
 * The slot the player's next blessing for this item goes into, or null when both are full: an empty
 * one, or else one that only holds a blessing of a hidden book.
 */
export function freeSlot(
  save: SaveData,
  sources: readonly RuneSource[],
  item: ItemId,
): number | null {
  if (!itemOpen(save, sources, item)) return null;
  for (const slots of [slotsToKeep(save, sources), validSlots(save, sources)]) {
    const free = slots[item].indexOf(null);
    if (free >= 0) return free;
  }
  return null;
}

/** The kinds of the blessings set in the hero's items. */
export function setRuneKinds(save: SaveData, sources: readonly RuneSource[]): BlessingKind[] {
  return ownedRunes(save, sources)
    .filter((r) => r.slot)
    .map((r) => r.kind);
}

/** The blessings set in the hero's items, with their tiers. */
export function setRunes(save: SaveData, sources: readonly RuneSource[]): SetRune[] {
  return ownedRunes(save, sources)
    .filter((r) => r.slot)
    .map((r) => ({ kind: r.kind, tier: r.tier }));
}

/** What the set blessings add to a fight (hero stats and bonuses for BattleConfig). */
export function heroLoadout(save: SaveData, sources: readonly RuneSource[]): RuneLoadout {
  return runeLoadout(setRunes(save, sources));
}

/**
 * What the hero's armor does while the verses are read: the Breastplate's heal orb and the
 * Sandals' extra energy (plus the blessings of those items). `specials` overrides the owned armor
 * (debug `?specials=`).
 */
export function readingGear(
  save: SaveData,
  sources: readonly RuneSource[],
  specials?: readonly SpecialId[],
): ReadingGear {
  const owned = specials ?? ownedArmor(save, sources).specials;
  const build = heroLoadout(save, sources);
  return {
    sandals: owned.includes('sandals'),
    breastplate: owned.includes('breastplate'),
    firstOrbEnergy: build.firstOrbEnergy,
    healPower: build.healPower,
  };
}

// ── The Forge ───────────────────────────────────────────────────────────────

/**
 * The two held blessings a forging of `recipe` would use up, or null when the hero lacks them.
 * Blessings waiting in the bag are used before ones set in an item.
 */
export function forgeIngredients(
  save: SaveData,
  sources: readonly RuneSource[],
  recipe: RecipeId,
): [OwnedRune, OwnedRune] | null {
  const owned = ownedRunes(save, sources);
  const picked: OwnedRune[] = [];
  for (const input of RECIPES[recipe].inputs) {
    const fits = owned.filter(
      (r) => r.kind === input.kind && r.tier === input.tier && !picked.includes(r),
    );
    const pick = fits.find((r) => !r.slot) ?? fits[0];
    if (!pick) return null;
    picked.push(pick);
  }
  return [picked[0]!, picked[1]!];
}

/** True when the recipe is known and the hero holds its ingredients. */
export function canForge(
  save: SaveData,
  sources: readonly RuneSource[],
  recipe: RecipeId,
): boolean {
  return knownRecipes(save, sources).includes(recipe) && !!forgeIngredients(save, sources, recipe);
}

/** How many found recipes could be forged right now. */
export function forgeableCount(save: SaveData, sources: readonly RuneSource[]): number {
  return knownRecipes(save, sources).filter((r) => !!forgeIngredients(save, sources, r)).length;
}

/**
 * Forges a known recipe: its two ingredients are used up and the new blessing (`forge-<n>`) takes
 * the slot of whichever ingredient was set (the first one's, if both were). Returns the save
 * unchanged when the recipe is unknown or the hero lacks the ingredients.
 */
export function forge(save: SaveData, sources: readonly RuneSource[], recipe: RecipeId): SaveData {
  if (!knownRecipes(save, sources).includes(recipe)) return save;
  const used = forgeIngredients(save, sources, recipe);
  if (!used) return save;
  const taken = new Set(save.forged.map((f) => f.id));
  let n = save.forged.length + 1;
  while (taken.has(`forge-${n}`)) n++;
  const id = `forge-${n}`;
  const slots = slotsToKeep(save, sources);
  const into = used.find((r) => r.slot)?.slot ?? null;
  for (const r of used) if (r.slot) slots[r.slot.item][r.slot.index] = null;
  if (into) slots[into.item][into.index] = id;
  return {
    ...save,
    forged: [...save.forged, { id, recipe, from: [used[0].id, used[1].id] }],
    runes: slots,
  };
}

// ── Setting blessings ───────────────────────────────────────────────────────

/** Blessings waiting in the bag that could be set right now (an open item has a free slot). */
export function runesToSet(save: SaveData, sources: readonly RuneSource[]): number {
  const slots = validSlots(save, sources);
  const free = (item: ItemId) =>
    itemOpen(save, sources, item) ? slots[item].filter((s) => s === null).length : 0;
  const waiting = ownedRunes(save, sources).filter((r) => !r.slot);
  let n = 0;
  for (const item of ITEM_IDS)
    n += Math.min(free(item), waiting.filter((r) => r.item === item).length);
  return n;
}

/**
 * Sets an owned blessing into a slot of its own item, taking it out of wherever it was. Whatever was
 * in that slot goes back to the bag. Returns the save unchanged when the move is not allowed.
 */
export function setRune(
  save: SaveData,
  sources: readonly RuneSource[],
  runeId: string,
  item: ItemId,
  index: number,
): SaveData {
  const rune = ownedRunes(save, sources).find((r) => r.id === runeId);
  if (!rune || rune.item !== item || index < 0 || index >= RUNE_SLOTS) return save;
  if (!itemOpen(save, sources, item)) return save;
  const slots = slotsToKeep(save, sources);
  if (rune.slot) slots[rune.slot.item][rune.slot.index] = null;
  slots[item][index] = runeId;
  return { ...save, runes: slots };
}

/** Takes the blessing out of a slot and back into the bag. */
export function clearSlot(
  save: SaveData,
  sources: readonly RuneSource[],
  item: ItemId,
  index: number,
): SaveData {
  if (!validSlots(save, sources)[item][index]) return save;
  const slots = slotsToKeep(save, sources);
  slots[item][index] = null;
  return { ...save, runes: slots };
}

/**
 * Sets a newly won blessing straight into the first free slot of its item, if the item is open
 * (so a player who never opens the Equipment screen still gets its effect). A slot that holds a
 * hidden book's blessing is not free here: only the player may give it to another.
 */
export function autoSetRune(
  save: SaveData,
  sources: readonly RuneSource[],
  runeId: string,
): SaveData {
  const rune = ownedRunes(save, sources).find((r) => r.id === runeId);
  if (!rune || rune.slot) return save;
  const free = slotsToKeep(save, sources)[rune.item].indexOf(null);
  return free < 0 ? save : setRune(save, sources, runeId, rune.item, free);
}

/**
 * After the first win of a passage: sets its blessing, and if the win opened an item, any blessings for
 * that item that were waiting in the bag. Blessings the player took out themselves stay out.
 */
export function autoSetOnFirstWin(
  save: SaveData,
  sources: readonly RuneSource[],
  encounterId: string,
): SaveData {
  const opened = sources.find((e) => e.id === encounterId)?.unlocks;
  let next = save;
  for (const r of ownedRunes(save, sources))
    if (!r.slot && (r.id === encounterId || r.item === opened))
      next = autoSetRune(next, sources, r.id);
  return next;
}

/** After the first win of a Cave Run trial: sets each of its blessings into a free slot if it can. */
export function autoSetOnTrialWin(
  save: SaveData,
  sources: readonly RuneSource[],
  trialId: string,
): SaveData {
  const mine = new Set(sources.filter((e) => e.trial === trialId).map((e) => e.id));
  let next = save;
  for (const r of ownedRunes(save, sources))
    if (!r.slot && mine.has(r.id)) next = autoSetRune(next, sources, r.id);
  return next;
}

// ── Content rules ───────────────────────────────────────────────────────────

/**
 * Checks where recipes are found (run at startup and by `npm run validate:content`): a recipe may
 * only be awarded where every way of reaching it has already given its ingredients. `before(id)`
 * lists the passages that are always won before a passage or trial (core/map/worldMap.ts);
 * optional places (side paths, caves) never count. A tier III also needs its tier II recipe found
 * on the way, and four plain blessings of its kind.
 */
export function recipeErrors(
  sources: readonly RuneSource[],
  before: (sourceId: string) => readonly string[] | null,
): string[] {
  const errors: string[] = [];
  const byId = new Map(sources.map((s) => [s.id, s]));
  const seen = new Set<string>();
  for (const s of sources) {
    if (s.rune && s.recipe) errors.push(`${s.id}: give a rune or a recipe, not both`);
    if (!s.recipe) continue;
    if (!(RECIPE_IDS as readonly string[]).includes(s.recipe)) continue;
    if (seen.has(s.recipe)) errors.push(`${s.id}: recipe "${s.recipe}" is awarded twice`);
    seen.add(s.recipe);
    const where = s.trial ?? s.id;
    const prior = before(where);
    if (!prior) {
      errors.push(`${s.id}: recipe "${s.recipe}" is not on the map`);
      continue;
    }
    const sure = prior.map((id) => byId.get(id)).filter((p): p is RuneSource => !!p);
    for (const [kind, n] of Object.entries(plainNeeded(s.recipe))) {
      const have = sure.filter((p) => p.rune === kind).length;
      if (have < n!)
        errors.push(
          `${s.id}: recipe "${s.recipe}" needs ${n} ${kind} blessing(s) before it, only ${have} always come first`,
        );
    }
    const prev = previousTier(s.recipe);
    if (prev && !sure.some((p) => p.recipe === prev))
      errors.push(`${s.id}: recipe "${s.recipe}" needs recipe "${prev}" found before it`);
  }
  return errors;
}
