import Phaser from 'phaser';

/**
 * Smooth painted backgrounds, one per passage, made by scripts/art/comfy/paint_scenes.py. Each is
 * cut into parallax layers that repeat sideways (`src/assets/scenes/<id>-<layer>.webp`): the sky,
 * the land cut out in front of it, and the ground, whose top edge fades in over the land. Indoors
 * the sky layer is the back wall, behind the columns. Keep the numbers in sync with that script.
 */
export const SCENE_TILE_W = 1856;
export const SCENE_H = 720;
/** The line the hero stands on, in picture pixels. */
export const SCENE_GROUND_Y = 504;
/** Where the landmark stands (a fraction of the picture's width). */
export const SCENE_LANDMARK_X = 0.66;

export type SceneLayer = 'sky' | 'land' | 'ground';
/** Each layer's top in the picture, how deep it is drawn, and its speed (design px per ms of run). */
export const SCENE_LAYERS: Record<SceneLayer, { top: number; depth: number; speed: number }> = {
  sky: { top: 0, depth: -28, speed: 0.008 },
  land: { top: 0, depth: -26, speed: 0.05 },
  ground: { top: SCENE_GROUND_Y - 15, depth: -25, speed: 0.3 },
};
const LAYERS = Object.keys(SCENE_LAYERS) as SceneLayer[];

const FILES = import.meta.glob<string>('../../assets/scenes/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
});
/** Texture key of every layer picture (`scene-gen-001-sky`) and its URL. */
const URLS = new Map(
  Object.entries(FILES).map(([path, url]) => [
    `scene-${path
      .split('/')
      .pop()!
      .replace(/\.webp$/, '')}`,
    url,
  ]),
);

/** Pictures where birds would be wrong: indoors, at night, or before God made them. */
const NO_BIRDS = new Set(
  ['002', '118', '130', '144', '147', '148', '149', '160', '166'].map((n) => `gen-${n}`),
);
export const hasBirds = (id: string | undefined) => !id || !NO_BIRDS.has(id);

export const sceneKey = (id: string, layer: SceneLayer) => `scene-${id}-${layer}`;

/** The layers of a passage's picture that are loaded, back to front (none: it has no picture). */
export function loadedLayers(textures: Phaser.Textures.TextureManager, id: string): SceneLayer[] {
  return LAYERS.filter((layer) => textures.exists(sceneKey(id, layer)));
}

/**
 * Loads one passage's picture and drops the others: together they are too big for a phone's
 * memory. Call from a scene's `preload`; nothing may still be drawing another passage's picture.
 */
export function loadSceneArt(scene: Phaser.Scene, id: string): void {
  const wanted = new Set(LAYERS.map((layer) => sceneKey(id, layer)));
  for (const [key, url] of URLS) {
    const loaded = scene.textures.exists(key);
    if (wanted.has(key) && !loaded) scene.load.image(key, url);
    else if (!wanted.has(key) && loaded) scene.textures.remove(key);
  }
}

/** Loads a picture outside `preload` (debug viewers that turn pages), then calls `done`. */
export function fetchSceneArt(scene: Phaser.Scene, id: string, done: () => void): void {
  loadSceneArt(scene, id);
  if (scene.load.list.size === 0) return done();
  scene.load.once('complete', done);
  scene.load.start();
}
