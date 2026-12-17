import { HERO_BASE } from './hero';
import { SPECIAL_IDS, type HeroStats, type SpecialId } from './types';

/**
 * Blessings (docs/DESIGN.md §2.5): gems the hero earns along the map and sets into their items.
 * Each item has RUNE_SLOTS slots; each blessing fits one item only and shares that item's colour.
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
  guard: { startingBlocks: 1 },
  mending: { healPower: 0.4 },
  renewal: { healOnCorrect: 3 },
  haste: { bonusEnergy: 2 },
  peace: { firstOrbEnergy: 1 },
} as const;

/**
 * Merging (docs/DESIGN.md §2.5): two blessings of the same kind (tier 1) merge into one tier-2
 * blessing that takes one slot. A tier 2 is worth at least two stacked tier 1s and at most about 1.5× them, so merging mostly
 * frees a slot (for a second kind of blessing) plus a small bonus, never a runaway gain. Mending, Haste and Peace change how a fight
 * plays rather than how hard it hits, so they only stack. Draft numbers: balance.test.ts checks them.
 */
export const RUNE_TIER2 = {
  might: { attack: 3 },
  zeal: { poweredBonus: 0.6 },
  life: { maxHp: 50 },
  guard: { startingBlocks: 2 },
  renewal: { healOnCorrect: 7 },
} as const;

/** The kinds of blessing that can merge. */
export const MERGEABLE_RUNES = ['might', 'zeal', 'life', 'guard', 'renewal'] as const;
export const canMergeKind = (kind: RuneId): boolean =>
  (MERGEABLE_RUNES as readonly string[]).includes(kind);

export type RuneTier = 1 | 2;
/** A blessing as it is set in an item: its kind and tier. */
export interface SetRune {
  kind: RuneId;
  tier: RuneTier;
}

/** The effect sizes of one blessing at a tier (tier 1 for kinds that cannot merge). */
function tuningOf(kind: RuneId, tier: RuneTier): Record<string, number> {
  return tier === 2 && canMergeKind(kind)
    ? (RUNE_TIER2 as Record<string, Record<string, number>>)[kind]!
    : (RUNE_TUNING[kind] as Record<string, number>);
}

const EFFECT_TEXT: Record<RuneId, (t: Record<string, number>) => string> = {
  might: (t) => `+${t.attack} attack`,
  zeal: (t) => `Right answers hit +${Math.round(t.poweredBonus! * 100)}% harder`,
  life: (t) => `+${t.maxHp} max HP`,
  guard: (t) =>
    `Start each fight with ${t.startingBlocks} block${t.startingBlocks === 1 ? '' : 's'}`,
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

export const RUNES = Object.fromEntries(
  RUNE_IDS.map((kind) => [
    kind,
    {
      item: ITEM_OF[kind],
      name: `Blessing of ${BLESSING_NAMES[kind]}`,
      effect: EFFECT_TEXT[kind](tuningOf(kind, 1)),
    },
  ]),
) as Record<RuneId, RuneInfo>;

/** The name and effect of a blessing at a tier ("Blessing of Might II", "+3 attack"). */
export function runeLabel(kind: RuneId, tier: RuneTier): { name: string; effect: string } {
  return {
    name: tier === 2 ? `${RUNES[kind].name} II` : RUNES[kind].name,
    effect: EFFECT_TEXT[kind](tuningOf(kind, tier)),
  };
}

/** Everything set blessings add to a fight; spread into BattleConfig. */
export interface RuneLoadout {
  hero: HeroStats;
  /** Extra multiplier on hits after a right answer (0.25 = 25% harder). */
  poweredBonus: number;
  /** Shield blocks the hero starts each fight with. */
  startingBlocks: number;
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
export function runeLoadout(set: readonly (RuneId | SetRune)[]): RuneLoadout {
  const runes: SetRune[] = set.map((r) => (typeof r === 'string' ? { kind: r, tier: 1 } : r));
  const sum = (kind: RuneId, field: string) =>
    runes.reduce((t, r) => (r.kind === kind ? t + (tuningOf(kind, r.tier)[field] ?? 0) : t), 0);
  return {
    hero: {
      maxHp: HERO_BASE.maxHp + sum('life', 'maxHp'),
      attack: HERO_BASE.attack + sum('might', 'attack'),
    },
    poweredBonus: sum('zeal', 'poweredBonus'),
    startingBlocks: sum('guard', 'startingBlocks'),
    healPower: 1 + sum('mending', 'healPower'),
    healOnCorrect: sum('renewal', 'healOnCorrect'),
    bonusEnergy: sum('haste', 'bonusEnergy'),
    firstOrbEnergy: sum('peace', 'firstOrbEnergy'),
  };
}
