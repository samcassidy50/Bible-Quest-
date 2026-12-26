import Phaser from 'phaser';
import { windowPicture } from '../../core/progress/storyCards';

/**
 * Story-card windows, smooth stained glass painted by scripts/art/paint_story_cards.py: the glass of each passage
 * (`<id>`), the pattern for passages not painted yet (`plain`), the two frames, and the stone
 * wall, which stays pixel art like the rest of the game.
 */
const FILES = import.meta.glob('../../assets/cards/*.{webp,png}', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;

const URLS = new Map(
  Object.entries(FILES).map(([path, url]) => [
    path
      .split('/')
      .pop()!
      .replace(/\.\w+$/, ''),
    url,
  ]),
);

const key = (name: string) => `card-${name}`;
export const WALL_TEXTURE = key('wall');

/** Frame size in window units (the glass is 104x150, the moulding 6 on every side). */
export const WINDOW_W = 116;
export const WINDOW_H = 162;
/** Picture pixels to a window unit: GAME in the painter. */
const ART_SCALE = 3;
/** Tint of a window that has not been earned: glass with no light behind it. */
const UNLIT = 0x3a3e5c;

const SHARED = ['wall', 'plain', 'frame', 'frame-gold'];

/** Loads the windows of these passages only: all of them at once would keep the wall waiting. */
export function loadCardArt(scene: Phaser.Scene, ids: readonly string[]): void {
  for (const name of [...SHARED, ...ids]) {
    const url = URLS.get(name);
    if (url && !scene.textures.exists(key(name))) scene.load.image(key(name), url);
  }
}

/** Only the stone is pixel art. The windows keep the game's default smooth (linear) filter. */
export function useNearestFilterForWall(textures: Phaser.Textures.TextureManager): void {
  textures.get(WALL_TEXTURE).setFilter(Phaser.Textures.FilterMode.NEAREST);
}

/** True when this passage's own scene has been painted. */
export const isPainted = (id: string) => URLS.has(id);

export interface CardWindow {
  view: Phaser.GameObjects.Container;
  /** The lit glass, over the unlit one (fade it in to light the window). */
  glass: Phaser.GameObjects.Image;
}

/** A framed window centred on (x, y), `scale` design pixels to a window unit. */
export function cardWindow(
  scene: Phaser.Scene,
  x: number,
  y: number,
  scale: number,
  card: { id: string; lit: boolean; gold: boolean },
): CardWindow {
  const texture = key(windowPicture(card.id, URLS));
  const dark = scene.add.image(0, 0, texture).setTint(UNLIT);
  const glass = scene.add.image(0, 0, texture).setVisible(card.lit);
  const frame = scene.add.image(0, 0, key(card.gold ? 'frame-gold' : 'frame'));
  const view = scene.add.container(x, y, [dark, glass, frame]).setScale(scale / ART_SCALE);
  return { view, glass };
}
