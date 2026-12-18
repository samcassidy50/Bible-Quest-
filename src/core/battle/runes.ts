import { HERO_BASE } from './hero';
import { SPECIAL_IDS, type HeroStats, type SpecialId } from './types';

/**
 * Blessings (docs/DESIGN.md §2.5): gems the hero earns along the map and sets into their items.
 * Each item has RUNE_SLOTS slots; each blessing fits one item only and shares that item's colour.
 * Blessings combine only at the Forge, by recipe (core/battle/recipes.ts).
 * Every number here is a draft, checked by the balance simulation (tests/unit/balance.test.ts).
 */

/** The items that take runes: the four armor pieces (the sword is carried from the start). */
export const ITEM_IDS = SPECIAL_IDS;
export type ItemId = SpecialId;

/** Slots per item. */
export const RUNE_SLOTS = 2;

export interface ItemInfo {
  name: string;
  /** Gem colour shared by the item's blessings (0xRRGGBB). */
  color: number;
  /** Gem name, e.g. "Ruby". */
  gem: string;
  /** What this item's blessings are about, in a child's words. */
  theme: string;
}

export const ITEMS: Record<ItemId, ItemInfo> = {
  sword: { name: 'Sword', color: 0xe0413a, gem: 'Ruby', theme: 'Attack' },
  shield: { name: 'Shield', color: 0x3a7be0, gem: 'Sapphire', theme: 'Health' },
  breastplate: { name: 'Breastplate', color: 0x2fb35a, gem: 'Emerald', theme: 'Healing' },
  sandals: { name: 'Sandals', color: 0xe8b021, gem: 'Topaz', theme: 'Energy' },
};

/** The blessings found along the map (a passage's or a trial's `rune`). */
export const RUNE_IDS = [
  'might',
  'zeal',
  'life',
  'guard',
  'mending',
  'renewal',
  'haste',
  'peace',
] as const;
export type RuneId = (typeof RUNE_IDS)[number];

/**
 * Mixes: made only at the Forge, from one plain blessing of each kind of one item. A mix carries
 * both blessings' plain effects in one slot and never goes back into the forge.
 * Names are drafts.
 */
export const MIX_IDS = ['valor', 'fortress', 'restoration', 'readiness'] as const;
export type MixId = (typeof MIX_IDS)[number];

export const MIXES: Record<
  MixId,
  { item: ItemId; parts: readonly [RuneId, RuneId]; name: string }
> = {
  valor: { item: 'sword', parts: ['might', 'zeal'], name: 'Valor' },
  fortress: { item: 'shield', parts: ['life', 'guard'], name: 'Fortress' },
  restoration: { item: 'breastplate', parts: ['mending', 'renewal'], name: 'Restoration' },
  readiness: { item: 'sandals', parts: ['haste', 'peace'], name: 'Readiness' },
};

/** Every kind of blessing the hero can own: the ones found and the mixes forged. */
export type BlessingKind = RuneId | MixId;
export const BLESSING_KINDS: readonly BlessingKind[] = [...RUNE_IDS, ...MIX_IDS];
export const isMix = (kind: BlessingKind): kind is MixId =>
  (MIX_IDS as readonly string[]).includes(kind);

export interface RuneInfo {
  item: ItemId;
  name: string;
  /** The effect, short enough for a slot label. */
  effect: string;
}

/** Blessing effect sizes, per blessing set (two of a kind stack). */
export const RUNE_TUNING = {
  might: { attack: 1 },
  zeal: { poweredBonus: 0.25 },
  life: { maxHp: 20 },
  guard: { blockChance: 0.25 },
  mending: { healPower: 0.4 },
  renewal: { healOnCorrect: 3 },
  haste: { bonusEnergy: 2 },
  peace: { firstOrbEnergy: 1 },
} as const;

/**
 * Tiers (docs/DESIGN.md §2.5): two plain blessings of a kind forge into one tier II, two tier IIs
 * into one tier III (the top). A tier II is worth at least the two plain ones it was made from; a
 * tier III is a step up from one tier II but less than two (Guarding: a sure block), because a
 * hero full of tier IIIs must still find fights a challenge. Forging mostly frees a slot (for a
 * second kind of blessing) plus a small bonus, never a runaway gain. Mending, Haste and Peace change how a fight plays rather than how
 * hard it hits, so they have no tiers (they still go into mixes). Draft numbers:
 * balance.test.ts checks them.
 */
export const RUNE_TIER2 = {
  might: { attack: 3 },
  zeal: { poweredBonus: 0.6 },
  life: { maxHp: 50 },
  guard: { blockChance: 0.5 },
  renewal: { healOnCorrect: 7 },
} as const;

export const RUNE_TIER3 = {
  might: { attack: 4 },
  zeal: { poweredBonus: 0.8 },
  life: { maxHp: 60 },
  guard: { blockChance: 1 },
  renewal: { healOnCorrect: 9 },
} as const;

/** The kinds of blessing that have tiers II and III. */
export const TIERED_RUNES = ['might', 'zeal', 'life', 'guard', 'renewal'] as const;
export type TieredRune = (typeof TIERED_RUNES)[number];
export const hasTiers = (kind: BlessingKind): kind is TieredRune =>
  (TIERED_RUNES as readonly string[]).includes(kind);

export type RuneTier = 1 | 2 | 3;
/** A blessing as it is set in an item: its kind and tier. */
export interface SetRune {
  kind: BlessingKind;
  tier: RuneTier;
}

/** The effect sizes of one found blessing at a tier (tier 1 for kinds without tiers). */
function tuningOf(kind: RuneId, tier: RuneTier): Record<string, number> {
  if (!hasTiers(kind) || tier === 1) return RUNE_TUNING[kind] as Record<string, number>;
  return (tier === 2 ? RUNE_TIER2 : RUNE_TIER3)[kind] as Record<string, number>;
}

/** The found blessings (each with its tier) whose effects a blessing carries. */
function partsOf(kind: BlessingKind, tier: RuneTier): [RuneId, RuneTier][] {
  return isMix(kind) ? MIXES[kind].parts.map((p) => [p, 1]) : [[kind, tier]];
}

const EFFECT_TEXT: Record<RuneId, (t: Record<string, number>) => string> = {
  might: (t) => `+${t.attack} attack`,
  zeal: (t) => `Right answers hit +${Math.round(t.poweredBonus! * 100)}% harder`,
  life: (t) => `+${t.maxHp} max HP`,
  guard: (t) =>
    `${Math.round(t.blockChance! * 100)}% chance to block the first attack of each fight`,
  mending: (t) => `Heal orbs heal +${Math.round(t.healPower! * 100)}%`,
  renewal: (t) => `Heal ${t.healOnCorrect} HP on each right answer`,
  haste: (t) => `Start each fight with +${t.bonusEnergy} energy`,
  peace: (t) => `First energy orb of each reading gives +${t.firstOrbEnergy} energy`,
};

const BLESSING_NAMES: Record<RuneId, string> = {
  might: 'Might',
  zeal: 'Zeal',
  life: 'Life',
  guard: 'Guarding',
  mending: 'Mending',
  renewal: 'Renewal',
  haste: 'Haste',
  peace: 'Peace',
};

const ITEM_OF: Record<RuneId, ItemId> = {
  might: 'sword',
  zeal: 'sword',
  life: 'shield',
  guard: 'shield',
  mending: 'breastplate',
  renewal: 'breastplate',
  haste: 'sandals',
  peace: 'sandals',
};

const effectText = (kind: BlessingKind, tier: RuneTier): string =>
  partsOf(kind, tier)
    .map(([k, t]) => EFFECT_TEXT[k](tuningOf(k, t)))
    .join(' · ');

export const RUNES = Object.fromEntries(
  BLESSING_KINDS.map((kind) => [
    kind,
    {
      item: isMix(kind) ? MIXES[kind].item : ITEM_OF[kind],
      name: `Blessing of ${isMix(kind) ? MIXES[kind].name : BLESSING_NAMES[kind]}`,
      effect: effectText(kind, 1),
    },
  ]),
) as Record<BlessingKind, RuneInfo>;

const ROMAN: Record<RuneTier, string> = { 1: '', 2: ' II', 3: ' III' };

/** The name and effect of a blessing at a tier ("Blessing of Might II", "+3 attack"). */
export function runeLabel(kind: BlessingKind, tier: RuneTier): { name: string; effect: string } {
  const t = hasTiers(kind) ? tier : 1;
  return { name: `${RUNES[kind].name}${ROMAN[t]}`, effect: effectText(kind, t) };
}

/** Everything set blessings add to a fight; spread into BattleConfig. */
export interface RuneLoadout {
  hero: HeroStats;
  /** Extra multiplier on hits after a right answer (0.25 = 25% harder). */
  poweredBonus: number;
  /** Chance (0.25 = 25%) the hero starts each fight with a block ready; each whole 1 is a sure block. */
  startingBlockChance: number;
  /** Multiplier on heal orb healing (1 = normal). */
  healPower: number;
  /** HP healed on each right answer. */
  healOnCorrect: number;
  /** Energy added at the start of each fight. */
  bonusEnergy: number;
  /** Extra energy from the first energy orb of each reading. */
  firstOrbEnergy: number;
}

/** Adds up the effects of the blessings set in the hero's items (a bare kind counts as tier 1). */
export function runeLoadout(set: readonly (BlessingKind | SetRune)[]): RuneLoadout {
  const parts = set
    .map((r): SetRune => (typeof r === 'string' ? { kind: r, tier: 1 } : r))
    .flatMap((r) => partsOf(r.kind, r.tier));
  const sum = (kind: RuneId, field: string) =>
    parts.reduce((t, [k, tier]) => (k === kind ? t + (tuningOf(k, tier)[field] ?? 0) : t), 0);
  return {
    hero: {
      maxHp: HERO_BASE.maxHp + sum('life', 'maxHp'),
      attack: HERO_BASE.attack + sum('might', 'attack'),
    },
    poweredBonus: sum('zeal', 'poweredBonus'),
    startingBlockChance: sum('guard', 'blockChance'),
    healPower: 1 + sum('mending', 'healPower'),
    healOnCorrect: sum('renewal', 'healOnCorrect'),
    bonusEnergy: sum('haste', 'bonusEnergy'),
    firstOrbEnergy: sum('peace', 'firstOrbEnergy'),
  };
}
