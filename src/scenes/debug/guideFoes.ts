import type Phaser from 'phaser';
import type { ExtraMove } from '../../core/anim/foeMoves';
import type { FoeSpriteId } from '../../core/content/schema';
import type { Tint } from '../fx/heavyFx';
import {
  EMBER,
  GOLD,
  PAINTED,
  VIOLET,
  WIND,
  addGuideFoe,
  heavy,
  type HeavyStyle,
  type Sheet,
} from '../battle/FoeSprite';

/**
 * Foes that are painted as pixel guides (art/foe-guides/) but not yet redrawn smooth, for watching
 * them move: `?scene=foes&guide=all`, or `?scene=battle&guide=dither-crab`. The local dev and preview
 * servers hand out the pictures (`guideArt` in vite.config.ts); no build ever contains them, so this
 * does nothing in a phone build. Take a foe out of the list once it is in `FOE_SPRITES`.
 */
interface GuideFoe {
  /** Height of the resting foe, and how far it sticks out in front of its feet, in native pixels. */
  tall: number;
  front: number;
  glide?: boolean;
  /** Overrides for a guide that is not in the usual 128px cells. */
  cell?: Pick<Sheet, 'cell' | 'feet'>;
  /** Its heavy attack: style, colour, height when charged, and where the attack leaves it. */
  heavy?: [style: HeavyStyle, tint: Tint, tall: number, mouth?: [number, number]];
  extra?: readonly ExtraMove[];
}

const ALL: readonly ExtraMove[] = ['move', 'guard', 'trick'];
const NO_GUARD: readonly ExtraMove[] = ['move', 'trick'];

export const GUIDE_FOES: Readonly<Record<string, GuideFoe>> = {
  // With moves of their own first: they are the ones to watch.
  'fret-hare': { tall: 117, front: 35, extra: ALL },
  'grudge-snail': { tall: 100, front: 56, extra: ALL },
  'boiling-pot': { tall: 89, front: 42, extra: ALL, heavy: ['blast', EMBER, 94, [-56, -54]] },
  'yawning-sloth': { tall: 87, front: 48, extra: ALL },
  'frost-hedgehog': { tall: 75, front: 45, extra: ALL, heavy: ['ram', WIND, 96] },
  'envy-chameleon': { tall: 82, front: 45, extra: ALL },
  'dither-crab': { tall: 76, front: 58, extra: ALL },
  'hollow-pelican': { tall: 94, front: 49, extra: ALL, heavy: ['blast', WIND, 101, [-50, -64]] },
  'cling-octopus': { tall: 93, front: 47, extra: ALL },
  'dazzle-trap': { tall: 107, front: 55, extra: ALL },
  'brick-golem': { tall: 97, front: 43, extra: ALL, heavy: ['blast', EMBER, 103, [-20, -30]] },
  murk: { tall: 58, front: 55, glide: true, extra: NO_GUARD },
  shiverling: { tall: 71, front: 31, extra: NO_GUARD, heavy: ['leap', VIOLET, 150] },
  'babble-imp': { tall: 83, front: 50 },
  'lonely-blanket': { tall: 84, front: 38, glide: true },
  'creeping-dark': {
    tall: 95,
    front: 41,
    glide: true,
    extra: NO_GUARD,
    heavy: ['blast', VIOLET, 110, [-26, -50]],
  },
  'puffer-toad': { tall: 67, front: 34, heavy: ['gale', GOLD, 121, [-38, -71]] },
  'tangled-knot': { tall: 86, front: 47, cell: { cell: 192, feet: { x: 120, y: 184 } } },
  slump: { tall: 98, front: 42, glide: true },
  'slammed-door': { tall: 96, front: 34, heavy: ['leap', GOLD, 96] },
  'lamp-moth': { tall: 116, front: 47, glide: true },
  'stubborn-mule': { tall: 99, front: 55, heavy: ['ram', GOLD, 99] },
  'painted-mask': { tall: 98, front: 43, glide: true },
  'crowned-serpent': { tall: 104, front: 36, glide: true, heavy: ['leap', GOLD, 104] },
  'many-eyed-cloud': { tall: 96, front: 38, glide: true },
};
export const GUIDE_NAMES = Object.keys(GUIDE_FOES);

const url = (file: string) => `/__guides/${file}.png`;

/** Loads a guide's sheets, for a scene's `preload`; undefined for a name that is not a guide. */
export function loadGuideFoe(
  scene: Phaser.Scene,
  name: string | undefined,
): FoeSpriteId | undefined {
  const foe = name === undefined || !Object.hasOwn(GUIDE_FOES, name) ? undefined : GUIDE_FOES[name];
  if (!foe || name === undefined) return undefined;
  const cells = foe.cell ?? PAINTED;
  return addGuideFoe(scene, name, {
    ...PAINTED,
    ...cells,
    url: url(name),
    bodyHeight: foe.tall,
    shadow: 72,
    front: foe.front,
    impact: 4,
    gait: foe.glide ? 'glide' : 'hop',
    heavy: foe.heavy && heavy(url(`${name}-heavy`), cells, ...foe.heavy),
    extra: foe.extra && { url: url(`${name}-extra`), moves: foe.extra },
  });
}
