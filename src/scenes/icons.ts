import Phaser from 'phaser';
import type { GuardId, MoveId } from '../core/battle/habits';
import type { ActionId, SpecialId } from '../core/battle/types';
import icons32Url from '../assets/items/icons-smooth-32.webp';
import icons64Url from '../assets/items/icons-smooth-64.webp';
import icons128Url from '../assets/items/icons-smooth-128.webp';
import icons256Url from '../assets/items/icons-smooth-256.webp';

/**
 * The smooth, hand-painted icons built by scripts/art/comfy/paint_smooth_icons.py (keep ORDER and
 * the cell sizes in sync with that script): one per hero action and armor piece, the energy bolt,
 * and the foes' next moves and guards.
 */
export type IconId = ActionId | SpecialId | 'energy' | `move-${MoveId | GuardId}`;
const ORDER: IconId[] = [
  'attack',
  'sword',
  'shield',
  'breastplate',
  'sandals',
  'ultimate',
  'energy',
  'move-hit',
  'move-burn',
  'move-charge',
  'move-strike',
  'move-drain',
  'move-armor',
  'move-thorns',
  'move-stunned',
  'sling',
];

/** The same icons at several sizes, smallest first: shrinking a big one a lot would make it shimmer. */
const SHEETS = [
  { cell: 32, url: icons32Url },
  { cell: 64, url: icons64Url },
  { cell: 128, url: icons128Url },
  { cell: 256, url: icons256Url },
];
const textureKey = (cell: number): string => `icons-${cell}`;

export function loadIconsSheet(load: Phaser.Loader.LoaderPlugin): void {
  for (const { cell, url } of SHEETS)
    load.spritesheet(textureKey(cell), url, { frameWidth: cell, frameHeight: cell });
}

/** Texture, frame and scale that draw an icon `size` px across. */
export function iconSource(
  id: IconId,
  size: number,
): { texture: string; frame: number; scale: number } {
  const cell = SHEETS.find((s) => s.cell >= size)?.cell ?? 256;
  return { texture: textureKey(cell), frame: ORDER.indexOf(id), scale: size / cell };
}

/** One icon, centred, `size` px across. */
export function iconSprite(
  scene: Phaser.Scene,
  id: IconId,
  size: number,
): Phaser.GameObjects.Sprite {
  const { texture, frame, scale } = iconSource(id, size);
  return scene.add.sprite(0, 0, texture, frame).setScale(scale);
}

/** The energy bolt followed by a number, centred on the container's origin. */
export class EnergyCount extends Phaser.GameObjects.Container {
  private readonly bolt: Phaser.GameObjects.Sprite;
  private readonly text: Phaser.GameObjects.Text;

  constructor(scene: Phaser.Scene, x: number, y: number, fontSize: number, fontFamily: string) {
    super(scene, x, y);
    this.bolt = iconSprite(scene, 'energy', fontSize >= 22 ? 40 : 22);
    this.text = scene.add
      .text(0, 0, '', {
        fontFamily,
        fontSize: `${fontSize}px`,
        fontStyle: 'bold',
        color: '#ffd34d',
      })
      .setOrigin(0, 0.5)
      .setShadow(2, 2, '#000', 3);
    this.add([this.bolt, this.text]);
    this.setValue(0);
    scene.add.existing(this);
  }

  setValue(n: number): this {
    this.text.setText(`${n}`);
    const gap = 2;
    const total = this.bolt.displayWidth + gap + this.text.width;
    this.bolt.setX(-total / 2 + this.bolt.displayWidth / 2);
    this.text.setX(-total / 2 + this.bolt.displayWidth + gap);
    return this;
  }
}
