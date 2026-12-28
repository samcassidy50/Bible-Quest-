import { GUARD_IDS, type GuardId, type HabitId } from '../battle/habits';
import type { FoeSpriteId } from './schema';

/**
 * Foe families (docs/foe-habits-spec.md): every foe with the same look belongs to one family, and
 * a family always fights the same way, so what a player learns once keeps helping them.
 */
export type FoeFamily = 'storm' | 'fire' | 'greed' | 'water' | 'earth' | 'serpent' | 'shadow';

export const FOE_FAMILY: Record<FoeSpriteId, FoeFamily> = {
  gust: 'storm',
  squall: 'storm',
  whirlwind: 'storm',
  'thunder-cloud': 'storm',
  'wind-wisp': 'storm',
  'storm-wisp': 'storm',
  'fire-spirit': 'fire',
  'flame-wisp': 'fire',
  'slime-lava': 'fire',
  grabsack: 'greed',
  'grain-scarab': 'greed',
  'pecking-crow': 'greed',
  'famine-cow': 'greed',
  'empty-basket': 'greed',
  wave: 'water',
  deluge: 'water',
  'surf-wisp': 'water',
  'slime-blue': 'water',
  'stone-golem': 'earth',
  'rock-rhino': 'earth',
  'thorn-plant': 'earth',
  'leaf-wisp': 'earth',
  'chain-snarl': 'earth',
  hissling: 'serpent',
  viper: 'serpent',
  'shade-wisp': 'shadow',
};

/** Families whose every look has the same habit; the others have theirs by look, below, or none. */
const FAMILY_HABIT: Partial<Record<FoeFamily, HabitId>> = { storm: 'charge', fire: 'burn' };

/** Heavy hitters outside the storm family: they gather their strength, then strike hard. */
const HEAVY_HITTERS: ReadonlySet<FoeSpriteId> = new Set<FoeSpriteId>([
  'rock-rhino',
  'stone-golem',
  'grain-scarab',
  'wave',
  'deluge',
  'surf-wisp',
]);
/** These are heavy hitters only as a passage's boss; elsewhere they stay plain, for a rest. */
const HEAVY_BOSSES: ReadonlySet<FoeSpriteId> = new Set<FoeSpriteId>(['shade-wisp', 'viper']);

const LOOK_HABIT: Partial<Record<FoeSpriteId, HabitId>> = { 'slime-blue': 'drain' };

/** Looks with armor or thorns, up for the whole fight (as well as any habit). */
const LOOK_GUARD: Partial<Record<FoeSpriteId, GuardId>> = {
  'rock-rhino': 'armor',
  'stone-golem': 'armor',
  'leaf-wisp': 'armor',
  'chain-snarl': 'armor',
  'thorn-plant': 'thorns',
};

/** What an encounter may name for a foe instead of what its look does; `none` = it just hits. */
export type HabitOverride = HabitId | GuardId | 'none';

const isGuard = (id: HabitOverride): id is GuardId =>
  (GUARD_IDS as readonly HabitOverride[]).includes(id);

/** A foe's guard: only the one its encounter names, if it names anything, else its look's. */
export function guardFor(
  sprite: FoeSpriteId | undefined,
  override?: HabitOverride,
): GuardId | undefined {
  if (override) return isGuard(override) ? override : undefined;
  return sprite && LOOK_GUARD[sprite];
}

/** A foe's habit: only the one its encounter names, if it names anything, else its look's. */
export function habitFor(
  sprite: FoeSpriteId | undefined,
  override?: HabitOverride,
  boss = false,
): HabitId | undefined {
  if (override) return override === 'none' || isGuard(override) ? undefined : override;
  if (!sprite) return undefined;
  if (HEAVY_HITTERS.has(sprite) || (boss && HEAVY_BOSSES.has(sprite))) return 'charge';
  return LOOK_HABIT[sprite] ?? FAMILY_HABIT[FOE_FAMILY[sprite]];
}
