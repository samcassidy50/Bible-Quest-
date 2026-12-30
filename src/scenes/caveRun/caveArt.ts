import Phaser from 'phaser';
import boulderUrl from '../../assets/cave/boulder.webp';
import ceilingUrl from '../../assets/cave/ceiling.webp';
import pitUrl from '../../assets/cave/pit.webp';
import spikesUrl from '../../assets/cave/spikes.webp';
import { loadSceneArt } from '../backdrop/sceneArt';

/**
 * The Cave Run's smooth art, painted by scripts/art/paint_cave.py: the cave itself is a scene
 * picture like the passages' (`src/assets/scenes/cave-<layer>.webp`), with a ceiling over it and a
 * picture for each obstacle.
 */
export const CAVE_SCENE = 'cave';
const URLS = { ceiling: ceilingUrl, boulder: boulderUrl, spikes: spikesUrl, pit: pitUrl };
export const caveKey = (name: keyof typeof URLS) => `cave-${name}`;

/** Call from the scene's `preload`. */
export function loadCaveArt(scene: Phaser.Scene): void {
  loadSceneArt(scene, CAVE_SCENE);
  for (const [name, url] of Object.entries(URLS)) {
    const key = caveKey(name as keyof typeof URLS);
    if (!scene.textures.exists(key)) scene.load.image(key, url);
  }
}
