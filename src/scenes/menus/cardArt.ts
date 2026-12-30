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

/** One second of movement for some cards, a sheet each, made by scripts/art/comfy/animate_cards.py. */
const MOVING_FILES = import.meta.glob('../../assets/cards/moving/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;

const byName = (files: Record<string, string>) =>
  new Map(
    Object.entries(files).map(([path, url]) => [
      path
        .split('/')
        .pop()!
        .replace(/\.\w+$/, ''),
      url,
    ]),
  );
const URLS = byName(FILES);
const MOVING = byName(MOVING_FILES);

const key = (name: string) => `card-${name}`;
const movingKey = (id: string) => `card-moving-${id}`;
export const WALL_TEXTURE = key('wall');

/** Frame size in window units (the glass is 104x150, the moulding 6 on every side). */
export const WINDOW_W = 116;
export const WINDOW_H = 162;
/** Picture pixels to a window unit: GAME in the painter. */
const ART_SCALE = 3;
/** Tint of a window that has not been earned: glass with no light behind it. */
const UNLIT = 0x3a3e5c;

/** A moving card's sheet: CELL, COLS and FRAMES in animate_cards.py. */
const MOVE_CELL = { frameWidth: 156, frameHeight: 225 };
const MOVE_FRAMES = 24;
const MOVE_FPS = 24;
/** The movement melts into the still picture at each end (ms). */
const MOVE_IN = 80;
const MOVE_OUT = 300;

const SHARED = ['wall', 'plain', 'frame', 'frame-gold'];

/** Loads the windows of these passages only: all of them at once would keep the wall waiting. */
export function loadCardArt(scene: Phaser.Scene, ids: readonly string[]): void {
  for (const name of [...SHARED, ...ids]) {
    const url = URLS.get(name);
    if (url && !scene.textures.exists(key(name))) scene.load.image(key(name), url);
  }
}

/**
 * Loads the movement of these passages' cards, for those that have one, and lets go of every other
 * card's: a sheet takes over 3 MB of memory, too much for a phone to hold all of them.
 */
export function loadCardMoves(scene: Phaser.Scene, ids: readonly string[]): void {
  for (const id of MOVING.keys()) {
    const name = movingKey(id);
    if (ids.includes(id) || !scene.textures.exists(name)) continue;
    scene.anims.remove(name);
    scene.textures.remove(name);
  }
  for (const id of ids) {
    const url = MOVING.get(id);
    if (url && !scene.textures.exists(movingKey(id)))
      scene.load.spritesheet(movingKey(id), url, MOVE_CELL);
  }
}

/** The passages whose movement is in memory. */
export const loadedCardMoves = (scene: Phaser.Scene): string[] =>
  [...MOVING.keys()].filter((id) => scene.textures.exists(movingKey(id)));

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

/**
 * Plays a card's second of movement over its still glass, then fades back to it. `onDone` runs when
 * the movement ends, before the fade. Returns false when the card has none (or it did not load).
 */
export function playCardMove(
  scene: Phaser.Scene,
  { view, glass }: CardWindow,
  id: string,
  onDone: () => void,
): boolean {
  const name = movingKey(id);
  if (!scene.textures.exists(name)) return false;
  if (!scene.anims.exists(name))
    scene.anims.create({
      key: name,
      frames: scene.anims.generateFrameNumbers(name, { start: 0, end: MOVE_FRAMES - 1 }),
      frameRate: MOVE_FPS,
    });
  const moving = scene.add.sprite(0, 0, name).setDisplaySize(glass.width, glass.height).setAlpha(0);
  view.addAt(moving, view.getIndex(glass) + 1);
  scene.tweens.add({ targets: moving, alpha: 1, duration: MOVE_IN });
  moving.once(Phaser.Animations.Events.ANIMATION_COMPLETE, () => {
    scene.tweens.add({
      targets: moving,
      alpha: 0,
      duration: MOVE_OUT,
      onComplete: () => moving.destroy(),
    });
    onDone();
  });
  moving.play(name);
  return true;
}
