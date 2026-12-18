import {
  canMergeKind,
  ITEM_IDS,
  RUNE_SLOTS,
  RUNES,
  runeLoadout,
  type ItemId,
  type RuneId,
  type RuneLoadout,
  type RuneTier,
  type SetRune,
} from '../battle/runes';
import type { SpecialId } from '../battle/types';
import { ownedArmor, type SaveData } from './progress';
import type { ReadingGear } from '../scripture/reading';

/**
 * The hero's blessings (docs/DESIGN.md §2.5): each passage awards one blessing the first time it is won
 * (`rune` in its encounter file), and each Cave Run trial a few more (`blessings` in its trial file,
 * §2.7). The player sets blessings into their items' slots. A blessing is known by the id of what
 * awarded it (a passage id, or `<trial id>#<kind>`), so two blessings of the same kind stay distinct.
 */

/** The part of an encounter (or a trial's blessing) the blessing rules read. */
export interface RuneSource {
  id: string;
  rune?: RuneId;
  unlocks?: SpecialId | 'ultimate';
  /** Set for a Cave Run blessing: earned once this trial is won (not by winning `id`). */
  trial?: string;
}

/** True once the blessing (or armor) this source awards has been earned. */
export function earned(save: SaveData, source: RuneSource): boolean {
  return source.trial ? (save.trials[source.trial]?.wins ?? 0) > 0 : source.id in save.completed;
}

/** The id a trial's blessing of `kind` is known by in the save. */
export const trialRuneId = (trialId: string, kind: RuneId): string => `${trialId}#${kind}`;

/**
 * The encounters plus every trial's blessings, each trial's placed after its last passage (the
 * order blessings are awarded along the map). Pass this to the blessing rules.
 */
export function runeSources<E extends RuneSource>(
  encounters: readonly E[],
  trials: readonly { id: string; passages: readonly string[]; blessings: readonly RuneId[] }[],
): (E | RuneSource)[] {
  const after = new Map<string, RuneSource[]>();
  for (const t of trials) {
    const last = t.passages[t.passages.length - 1]!;
    const list = after.get(last) ?? [];
    for (const kind of t.blessings)
      list.push({ id: trialRuneId(t.id, kind), rune: kind, trial: t.id });
    after.set(last, list);
  }
  return encounters.flatMap((e) => [e, ...(after.get(e.id) ?? [])]);
}

export interface OwnedRune {
  /** What awarded it: a passage id, or `<trial id>#<kind>` (its id in the save). */
  id: string;
  kind: RuneId;
  item: ItemId;
  /** 2 once another blessing of its kind has been merged into it. */
  tier: RuneTier;
  /** Where it is set, or null while it waits in the bag. */
  slot: { item: ItemId; index: number } | null;
}

/**
 * The merges that still make sense: both blessings earned, of one mergeable kind, neither used
 * twice. (kept id → absorbed id.) Hand-edited saves can't merge what the rules don't allow.
 */
export function activeMerges(
  save: SaveData,
  encounters: readonly RuneSource[],
): Map<string, string> {
  const kindOf = new Map(
    encounters.filter((e) => e.rune && earned(save, e)).map((e) => [e.id, e.rune!]),
  );
  const out = new Map<string, string>();
  const used = new Set<string>();
  for (const [keep, gone] of Object.entries(save.merges)) {
    const kind = kindOf.get(keep);
    if (!kind || kind !== kindOf.get(gone) || !canMergeKind(kind)) continue;
    if (keep === gone || used.has(keep) || used.has(gone) || gone in save.merges) continue;
    used.add(keep).add(gone);
    out.set(keep, gone);
  }
  return out;
}

/** Blessings earned so far, in the order they were awarded along the map. */
export function ownedRunes(save: SaveData, encounters: readonly RuneSource[]): OwnedRune[] {
  const merges = activeMerges(save, encounters);
  const absorbed = new Set(merges.values());
  const placed = new Map<string, { item: ItemId; index: number }>();
  for (const item of ITEM_IDS)
    validSlots(save, encounters)[item].forEach((id, index) => {
      if (id) placed.set(id, { item, index });
    });
  return encounters
    .filter((e) => e.rune && earned(save, e) && !absorbed.has(e.id))
    .map((e) => ({
      id: e.id,
      kind: e.rune!,
      item: RUNES[e.rune!].item,
      tier: merges.has(e.id) ? 2 : 1,
      slot: placed.get(e.id) ?? null,
    }));
}

/** The sword is carried from the start; the other items open when their armor is earned. */
export function itemOpen(save: SaveData, encounters: readonly RuneSource[], item: ItemId): boolean {
  return item === 'sword' || ownedArmor(save, encounters).specials.includes(item);
}

/**
 * The save's slots with anything that no longer fits removed: blessings not (or no longer) owned,
 * blessings in the wrong item, items not yet open, and duplicates. Old or hand-edited saves never
 * give the hero blessings they have not earned.
 */
export function validSlots(
  save: SaveData,
  encounters: readonly RuneSource[],
): Record<ItemId, (string | null)[]> {
  const absorbed = new Set(activeMerges(save, encounters).values());
  const kindOf = new Map(
    encounters
      .filter((e) => e.rune && earned(save, e) && !absorbed.has(e.id))
      .map((e) => [e.id, e.rune!]),
  );
  const seen = new Set<string>();
  const out = {} as Record<ItemId, (string | null)[]>;
  for (const item of ITEM_IDS) {
    const open = itemOpen(save, encounters, item);
    out[item] = Array.from({ length: RUNE_SLOTS }, (_, i) => {
      const id = save.runes[item][i] ?? null;
      const kind = id ? kindOf.get(id) : undefined;
      if (!id || !kind || !open || RUNES[kind].item !== item || seen.has(id)) return null;
      seen.add(id);
      return id;
    });
  }
  return out;
}

/** The kinds of the blessings set in the hero's items. */
export function setRuneKinds(save: SaveData, encounters: readonly RuneSource[]): RuneId[] {
  return ownedRunes(save, encounters)
    .filter((r) => r.slot)
    .map((r) => r.kind);
}

/** The blessings set in the hero's items, with their tiers. */
export function setRunes(save: SaveData, encounters: readonly RuneSource[]): SetRune[] {
  return ownedRunes(save, encounters)
    .filter((r) => r.slot)
    .map((r) => ({ kind: r.kind, tier: r.tier }));
}

/** What the set blessings add to a fight (hero stats and bonuses for BattleConfig). */
export function heroLoadout(save: SaveData, encounters: readonly RuneSource[]): RuneLoadout {
  return runeLoadout(setRunes(save, encounters));
}

/**
 * What the hero's armor does while the verses are read: the Breastplate's heal orb and the
 * Sandals' extra energy (plus the blessings of those items). `specials` overrides the owned armor
 * (debug `?specials=`).
 */
export function readingGear(
  save: SaveData,
  encounters: readonly RuneSource[],
  specials?: readonly SpecialId[],
): ReadingGear {
  const owned = specials ?? ownedArmor(save, encounters).specials;
  const build = heroLoadout(save, encounters);
  return {
    sandals: owned.includes('sandals'),
    breastplate: owned.includes('breastplate'),
    firstOrbEnergy: build.firstOrbEnergy,
    healPower: build.healPower,
  };
}

/** How many pairs of tier-1 blessings could merge right now (per kind, two of a kind make a pair). */
export function mergePairs(save: SaveData, encounters: readonly RuneSource[]): number {
  const count = new Map<RuneId, number>();
  for (const r of ownedRunes(save, encounters))
    if (r.tier === 1 && canMergeKind(r.kind)) count.set(r.kind, (count.get(r.kind) ?? 0) + 1);
  return [...count.values()].reduce((n, c) => n + Math.floor(c / 2), 0);
}

/**
 * Merges two blessings of the same mergeable kind (both tier 1) into one tier-2 blessing: `keepId`
 * stays and grows, `absorbId` is used up. The result takes the slot of whichever was set (the kept
 * one's own slot if both were). Returns the save unchanged when the merge is not allowed.
 */
export function mergeRunes(
  save: SaveData,
  encounters: readonly RuneSource[],
  keepId: string,
  absorbId: string,
): SaveData {
  const owned = ownedRunes(save, encounters);
  const keep = owned.find((r) => r.id === keepId);
  const gone = owned.find((r) => r.id === absorbId);
  if (!keep || !gone || keep.id === gone.id) return save;
  if (keep.kind !== gone.kind || !canMergeKind(keep.kind)) return save;
  if (keep.tier !== 1 || gone.tier !== 1) return save;
  const slots = validSlots(save, encounters);
  if (gone.slot) {
    slots[gone.slot.item][gone.slot.index] = keep.slot ? null : keep.id;
  }
  return { ...save, merges: { ...save.merges, [keepId]: absorbId }, runes: slots };
}

/** Blessings waiting in the bag that could be set right now (an open item has a free slot). */
export function runesToSet(save: SaveData, encounters: readonly RuneSource[]): number {
  const slots = validSlots(save, encounters);
  const free = (item: ItemId) =>
    itemOpen(save, encounters, item) ? slots[item].filter((s) => s === null).length : 0;
  const waiting = ownedRunes(save, encounters).filter((r) => !r.slot);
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
  encounters: readonly RuneSource[],
  runeId: string,
  item: ItemId,
  index: number,
): SaveData {
  const rune = ownedRunes(save, encounters).find((r) => r.id === runeId);
  if (!rune || rune.item !== item || index < 0 || index >= RUNE_SLOTS) return save;
  if (!itemOpen(save, encounters, item)) return save;
  const slots = validSlots(save, encounters);
  if (rune.slot) slots[rune.slot.item][rune.slot.index] = null;
  slots[item][index] = runeId;
  return { ...save, runes: slots };
}

/** Takes the blessing out of a slot and back into the bag. */
export function clearSlot(
  save: SaveData,
  encounters: readonly RuneSource[],
  item: ItemId,
  index: number,
): SaveData {
  const slots = validSlots(save, encounters);
  if (!slots[item][index]) return save;
  slots[item][index] = null;
  return { ...save, runes: slots };
}

/**
 * Sets a newly won blessing straight into the first free slot of its item, if the item is open
 * (so a player who never opens the Equipment screen still gets its effect).
 */
export function autoSetRune(
  save: SaveData,
  encounters: readonly RuneSource[],
  runeId: string,
): SaveData {
  const rune = ownedRunes(save, encounters).find((r) => r.id === runeId);
  if (!rune || rune.slot) return save;
  const free = validSlots(save, encounters)[rune.item].indexOf(null);
  return free < 0 ? save : setRune(save, encounters, runeId, rune.item, free);
}

/**
 * After the first win of a passage: sets its blessing, and if the win opened an item, any blessings for
 * that item that were waiting in the bag. Blessings the player took out themselves stay out.
 */
export function autoSetOnFirstWin(
  save: SaveData,
  encounters: readonly RuneSource[],
  encounterId: string,
): SaveData {
  const opened = encounters.find((e) => e.id === encounterId)?.unlocks;
  let next = save;
  for (const r of ownedRunes(save, encounters))
    if (!r.slot && (r.id === encounterId || r.item === opened))
      next = autoSetRune(next, encounters, r.id);
  return next;
}

/** After the first win of a Cave Run trial: sets each of its blessings into a free slot if it can. */
export function autoSetOnTrialWin(
  save: SaveData,
  encounters: readonly RuneSource[],
  trialId: string,
): SaveData {
  const mine = new Set(encounters.filter((e) => e.trial === trialId).map((e) => e.id));
  let next = save;
  for (const r of ownedRunes(save, encounters))
    if (!r.slot && mine.has(r.id)) next = autoSetRune(next, encounters, r.id);
  return next;
}
