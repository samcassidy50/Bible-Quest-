import Phaser from 'phaser';
import type { MapId } from '../../core/map/worldMap';

/**
 * The passage maps' pixel art, painted by scripts/art/paint_map.py: one image per map
 * (`<map>.png`) and the cave mouth for Cave Run entrances (`cave.png`). One painted pixel covers
 * MAP_ART_SCALE world pixels; the images are drawn at the top left of the world.
 */
const URLS = import.meta.glob<string>('../../assets/map/*.png', {
  eager: true,
  query: '?url',
  import: 'default',
});
const IMAGES = Object.entries(URLS).map(([path, url]) => ({
  key: `mapimg-${path
    .split('/')
    .pop()!
    .replace(/\.png$/, '')}`,
  url,
}));

export const MAP_ART_SCALE = 2;
export const CAVE_TEXTURE = 'mapimg-cave';

export function mapTexture(id: MapId): string {
  return `mapimg-${id}`;
}

/** Queues the map images on a loader (call from a scene's preload). */
export function loadMapArt(load: Phaser.Loader.LoaderPlugin): void {
  for (const { key, url } of IMAGES) load.image(key, url);
}

/** Keeps the map art crisp when scaled up (call once it has loaded). */
export function useNearestFilterForMapArt(textures: Phaser.Textures.TextureManager): void {
  for (const { key } of IMAGES)
    if (textures.exists(key)) textures.get(key).setFilter(Phaser.Textures.FilterMode.NEAREST);
}
