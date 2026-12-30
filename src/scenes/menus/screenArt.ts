import Phaser from 'phaser';

/**
 * Smooth full-screen paintings behind menu screens, made by scripts/art/comfy/paint_screens.py
 * (`src/assets/screens/<name>.webp`).
 */
const FILES = import.meta.glob<string>('../../assets/screens/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
});
const URLS = new Map(
  Object.entries(FILES).map(([path, url]) => [
    path
      .split('/')
      .pop()!
      .replace(/\.webp$/, ''),
    url,
  ]),
);

export type ScreenPicture = 'forge' | 'cards' | 'character';
const key = (name: string) => `screen-${name}`;

/** Loads one screen's painting and lets go of the others. Call from a scene's `preload`. */
export function loadScreenArt(scene: Phaser.Scene, name: ScreenPicture): void {
  for (const [id, url] of URLS) {
    const loaded = scene.textures.exists(key(id));
    if (id === name && !loaded) scene.load.image(key(id), url);
    else if (id !== name && loaded) scene.textures.remove(key(id));
  }
}

/** A painting laid out to cover the screen: where its own pixels fall. */
export interface ScreenView {
  image: Phaser.GameObjects.Image;
  /** Screen pixels to a painting pixel. */
  scale: number;
  /** Screen position of a point of the painting. */
  at: (px: number, py: number) => { x: number; y: number };
}

/**
 * Draws a painting over the whole screen, standing on the bottom edge. `focus` keeps the painting's
 * column `px` at screen x `x` (scaling up as needed to leave no bare edge); without it, it is centred.
 * With `bareLeft` the left edge may fall inside the screen, for the caller to cover.
 */
export function screenPicture(
  scene: Phaser.Scene,
  name: ScreenPicture,
  focus?: { px: number; x: number; bareLeft?: boolean },
): ScreenView {
  const { width: W, height: H } = scene.scale.gameSize;
  const image = scene.add.image(0, 0, key(name)).setOrigin(0).setDepth(-12);
  const { width: w, height: h } = image;
  const px = focus?.px ?? w / 2;
  const x = focus?.x ?? W / 2;
  const scale = Math.max(H / h, focus?.bareLeft ? 0 : x / px, (W - x) / (w - px));
  const left = x - px * scale;
  const top = H - h * scale;
  image.setScale(scale).setPosition(left, top);
  return { image, scale, at: (ax, ay) => ({ x: left + ax * scale, y: top + ay * scale }) };
}
