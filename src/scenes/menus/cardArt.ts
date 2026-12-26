import Phaser from 'phaser';

/**
 * Story-card windows, painted by scripts/art/paint_story_cards.py: the glass of each passage
 * (`<id>`), the pattern for passages not painted yet (`plain`), the two frames and the stone wall.
 */
const FILES = import.meta.glob('../../assets/cards/*.png', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;

const URLS = new Map(
  Object.entries(FILES).map(([path, url]) => [path.split('/').pop()!.replace('.png', ''), url]),
);

const key = (name: string) => `card-${name}`;
export const WALL_TEXTURE = key('wall');

/** Frame size in painted pixels (the glass is 104x150, the moulding 6 on every side). */
export const WINDOW_W = 116;
export const WINDOW_H = 162;
/** Tint of a window that has not been earned: glass with no light behind it. */
const UNLIT = 0x3a3e5c;

export function loadCardArt(scene: Phaser.Scene): void {
  for (const [name, url] of URLS)
    if (!scene.textures.exists(key(name))) scene.load.image(key(name), url);
}

export function useNearestFilterForCards(textures: Phaser.Textures.TextureManager): void {
  for (const name of URLS.keys())
    if (textures.exists(key(name)))
      textures.get(key(name)).setFilter(Phaser.Textures.FilterMode.NEAREST);
}

/** True when this passage's own scene has been painted. */
export const isPainted = (id: string) => URLS.has(id);

export interface CardWindow {
  view: Phaser.GameObjects.Container;
  /** The lit glass, over the unlit one (fade it in to light the window). */
  glass: Phaser.GameObjects.Image;
}

/** A framed window centred on (x, y), `scale` design pixels to a painted pixel. */
export function cardWindow(
  scene: Phaser.Scene,
  x: number,
  y: number,
  scale: number,
  card: { id: string; lit: boolean; gold: boolean },
): CardWindow {
  const texture = key(isPainted(card.id) ? card.id : 'plain');
  const dark = scene.add.image(0, 0, texture).setTint(UNLIT);
  const glass = scene.add.image(0, 0, texture).setVisible(card.lit);
  const frame = scene.add.image(0, 0, key(card.gold ? 'frame-gold' : 'frame'));
  const view = scene.add.container(x, y, [dark, glass, frame]).setScale(scale);
  return { view, glass };
}
