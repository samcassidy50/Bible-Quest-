import Phaser from 'phaser';
import type { ItemId } from '../core/battle/runes';
import itemArtUrl from '../assets/items/item-art.png';
import { bigIconSprite } from './icons';

/**
 * Where an item is shown big, such as the Equipment screen, it is its 32 px ability icon
 * (icons.ts) scaled up, so it looks the same everywhere. The older 56 px pictures built by
 * scripts/art/process_item_art.py are still loaded by BootScene but no longer drawn.
 */
export const ITEM_ART_CELL = 32;
export const ITEM_ART_TEXTURE = 'item-art';
const OLD_CELL = 56;

export function loadItemArt(load: Phaser.Loader.LoaderPlugin): void {
  load.spritesheet(ITEM_ART_TEXTURE, itemArtUrl, {
    frameWidth: OLD_CELL,
    frameHeight: OLD_CELL,
  });
}

export function useNearestFilterForItemArt(textures: Phaser.Textures.TextureManager): void {
  if (textures.exists(ITEM_ART_TEXTURE))
    textures.get(ITEM_ART_TEXTURE).setFilter(Phaser.Textures.FilterMode.NEAREST);
}

/** One item picture, centred, at a whole-number `scale` (ITEM_ART_CELL px per step). */
export function itemArtSprite(
  scene: Phaser.Scene,
  item: ItemId,
  scale: number,
): Phaser.GameObjects.Sprite {
  return bigIconSprite(scene, item, scale);
}
