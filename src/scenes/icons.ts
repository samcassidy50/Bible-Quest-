import Phaser from 'phaser';
import type { GuardId, MoveId } from '../core/battle/habits';
import type { ActionId, SpecialId } from '../core/battle/types';
import iconsSheetUrl from '../assets/items/icons.png';
import bigIconsUrl from '../assets/items/icons32.png';
import armorIconsUrl from '../assets/items/armor32.png';

/**
 * Small pixel-art icons painted by scripts/art/paint_icons.py (keep ORDER and the cell size in
 * sync with that script): one per hero action, the energy bolt, and the
 * foes' next moves and guards.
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
];
const CELL = 20;
export const ICONS_TEXTURE = 'icons';
/**
 * Attack, Sword, Shield and the helmet use 32 px third-party art (CC0, see art/README.md, built by
 * scripts/art/build_icons32.py) instead of the painted 20 px sheet. Keep BIG_ORDER in sync with
 * that script (its breastplate and sandals cells are no longer shown).
 */
export const BIG_ICONS_TEXTURE = 'icons32';
const BIG_ORDER: IconId[] = ['attack', 'sword', 'shield', 'breastplate', 'sandals', 'ultimate'];
const BIG_CELL = 32;
/**
 * The Breastplate, Sandals and Sling: original 32 px art in the same look, painted by
 * scripts/art/paint_armor32.py (keep ARMOR_ORDER in sync with that script).
 */
export const ARMOR_ICONS_TEXTURE = 'armor32';
const ARMOR_ORDER: IconId[] = ['breastplate', 'sandals', 'sling'];

export function loadIconsSheet(load: Phaser.Loader.LoaderPlugin): void {
  load.spritesheet(ICONS_TEXTURE, iconsSheetUrl, { frameWidth: CELL, frameHeight: CELL });
  load.spritesheet(BIG_ICONS_TEXTURE, bigIconsUrl, { frameWidth: BIG_CELL, frameHeight: BIG_CELL });
  load.spritesheet(ARMOR_ICONS_TEXTURE, armorIconsUrl, {
    frameWidth: BIG_CELL,
    frameHeight: BIG_CELL,
  });
}

export function useNearestFilterForIcons(textures: Phaser.Textures.TextureManager): void {
  for (const key of [ICONS_TEXTURE, BIG_ICONS_TEXTURE, ARMOR_ICONS_TEXTURE])
    if (textures.exists(key)) textures.get(key).setFilter(Phaser.Textures.FilterMode.NEAREST);
}

/** Texture and frame that draw an icon. */
export function iconSource(id: IconId): { texture: string; frame: number } {
  const armor = ARMOR_ORDER.indexOf(id);
  if (armor >= 0) return { texture: ARMOR_ICONS_TEXTURE, frame: armor };
  const big = BIG_ORDER.indexOf(id);
  return big >= 0
    ? { texture: BIG_ICONS_TEXTURE, frame: big }
    : { texture: ICONS_TEXTURE, frame: iconFrame(id) };
}

/**
 * Display scale for an icon given in steps of the 20 px sheet. A 32 px icon covers about the same
 * area at 0.625 of that, rounded to a half step so its pixels stay as even as they can.
 */
export function iconScale(id: IconId, steps: number): number {
  return BIG_ORDER.includes(id) || ARMOR_ORDER.includes(id)
    ? Math.round(steps * 0.625 * 2) / 2
    : steps;
}

/** One 32 px icon, centred, at a whole-number `scale` (32 px per step). */
export function bigIconSprite(
  scene: Phaser.Scene,
  id: IconId,
  scale: number,
): Phaser.GameObjects.Sprite {
  const { texture, frame } = iconSource(id);
  return scene.add.sprite(0, 0, texture, frame).setScale(scale);
}

export const iconFrame = (id: IconId): number => ORDER.indexOf(id);

/** One icon, centred, `scale` in 20 px steps (see iconScale). */
export function iconSprite(
  scene: Phaser.Scene,
  id: IconId,
  scale: number,
): Phaser.GameObjects.Sprite {
  const { texture, frame } = iconSource(id);
  return scene.add.sprite(0, 0, texture, frame).setScale(iconScale(id, scale));
}

/** The energy bolt followed by a number, centred on the container's origin. */
export class EnergyCount extends Phaser.GameObjects.Container {
  private readonly bolt: Phaser.GameObjects.Sprite;
  private readonly text: Phaser.GameObjects.Text;

  constructor(scene: Phaser.Scene, x: number, y: number, fontSize: number, fontFamily: string) {
    super(scene, x, y);
    this.bolt = iconSprite(scene, 'energy', fontSize >= 22 ? 2 : 1);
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
