import Phaser from 'phaser';
import type { MapId } from '../../core/map/worldMap';

/**
 * The passage maps' smooth parchment art, painted by scripts/art/paint_map_smooth.py: each map in
 * parts from left to right (`<map>-0.webp`, `<map>-1.webp`…), as one picture would be wider than
 * some phones allow, and the cave mouth for Cave Run entrances (`cave.webp`).
 */
const URLS = import.meta.glob<string>('../../assets/map/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
});
const IMAGES = Object.entries(URLS).map(([path, url]) => ({
  key: `mapimg-${path
    .split('/')
    .pop()!
    .replace(/\.webp$/, '')}`,
  url,
}));

const CAVE_TEXTURE = 'mapimg-cave';
/** World pixels a cave mouth is across. */
const CAVE_W = 72;

const partKeys = (id: MapId) =>
  IMAGES.map((i) => i.key)
    .filter((key) => key.startsWith(`mapimg-${id}-`))
    .sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));

/** Loads one map's art and lets go of the others'. Call from a scene's `preload`. */
export function loadMapArt(scene: Phaser.Scene, id: MapId): void {
  const wanted = new Set([CAVE_TEXTURE, ...partKeys(id)]);
  for (const { key, url } of IMAGES) {
    const loaded = scene.textures.exists(key);
    if (wanted.has(key) && !loaded) scene.load.image(key, url);
    else if (!wanted.has(key) && loaded) scene.textures.remove(key);
  }
}

/** Draws a map's art at the top left of the world, one picture pixel to a world pixel. */
export function drawMapArt(scene: Phaser.Scene, id: MapId): void {
  let x = 0;
  for (const key of partKeys(id)) x += scene.add.image(x, 0, key).setOrigin(0).width;
}

export function caveMouth(scene: Phaser.Scene, x: number, y: number): Phaser.GameObjects.Image {
  const image = scene.add.image(x, y, CAVE_TEXTURE);
  return image.setScale(CAVE_W / image.width);
}
