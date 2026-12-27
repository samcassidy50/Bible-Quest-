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

/** A foe's habit: the one its encounter names (`none` for a plain hitter), else its family's. */
export function habitFor(
  sprite: FoeSpriteId | undefined,
  override?: HabitId | 'none',
): HabitId | undefined {
  if (override) return override === 'none' ? undefined : override;
  return sprite && FAMILY_HABIT[FOE_FAMILY[sprite]];
}
