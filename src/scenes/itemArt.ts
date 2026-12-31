import Phaser from 'phaser';
import type { ItemId } from '../core/battle/runes';
import { iconSprite } from './icons';

/**
 * Where an item is shown big, such as the Equipment screen, it is its ability icon
 * (icons.ts) drawn large, so it looks the same everywhere.
 */
export const ITEM_ART_CELL = 32;

/** One item picture, centred, ITEM_ART_CELL px across per step of `scale`. */
export function itemArtSprite(
  scene: Phaser.Scene,
  item: ItemId,
  scale: number,
): Phaser.GameObjects.Sprite {
  return iconSprite(scene, item, ITEM_ART_CELL * scale);
}
