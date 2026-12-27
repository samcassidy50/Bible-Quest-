import type { HabitId } from '../battle/habits';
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

/** Release 1 has the storm and fire habits; the other families are plain hitters for now. */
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

/** A foe's habit: the one its encounter names (`none` for a plain hitter), else its look's. */
export function habitFor(
  sprite: FoeSpriteId | undefined,
  override?: HabitId | 'none',
  boss = false,
): HabitId | undefined {
  if (override) return override === 'none' ? undefined : override;
  if (!sprite) return undefined;
  if (HEAVY_HITTERS.has(sprite) || (boss && HEAVY_BOSSES.has(sprite))) return 'charge';
  return FAMILY_HABIT[FOE_FAMILY[sprite]];
}
