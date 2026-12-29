import Phaser from 'phaser';
import type { SpecialId } from '../core/battle/types';
import itemsSheetUrl from '../assets/items/items.png';

import { iconSprite } from './icons';

/**
 * The older armor sheet painted by scripts/art/paint_items.py. It is still loaded by BootScene but
 * no longer drawn: the angel now presents the ability icons (itemSprite below).
 */
const CELL = { frameWidth: 40, frameHeight: 44 };
export const ITEMS_TEXTURE = 'items';

export function loadItemsSheet(load: Phaser.Loader.LoaderPlugin): void {
  load.spritesheet(ITEMS_TEXTURE, itemsSheetUrl, CELL);
}

export function useNearestFilterForItems(textures: Phaser.Textures.TextureManager): void {
  if (textures.exists(ITEMS_TEXTURE))
    textures.get(ITEMS_TEXTURE).setFilter(Phaser.Textures.FilterMode.NEAREST);
}

/** How large the angel presents an item, in px. */
const GIFT_SIZE = 128;

/**
 * A sprite of one armor item as the angel presents it, drawn with its ability icon (icons.ts) so
 * the gift looks like the button it becomes: the sword lies across the hands pointing toward the
 * hero; other items are held in front of the robe, below the face.
 */
export function itemSprite(
  scene: Phaser.Scene,
  item: SpecialId | 'ultimate',
  size = GIFT_SIZE,
): Phaser.GameObjects.Sprite {
  const sprite = iconSprite(scene, item, size);
  // The sword icon lies on the diagonal, tip to the upper right: turn it to point left.
  if (item === 'sword') return sprite.setOrigin(0.5, 0.5).setAngle(-135);
  return sprite.setOrigin(0.5, 0.3);
}
