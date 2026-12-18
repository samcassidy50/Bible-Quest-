import Phaser from 'phaser';
import {
  isMix,
  ITEMS,
  MIXES,
  RUNES,
  type BlessingKind,
  type ItemId,
  type RuneId,
  type RuneTier,
} from '../core/battle/runes';
import runesSheetUrl from '../assets/items/runes.png';

/**
 * A blessing gem: a pixel-art crystal (src/assets/items/runes.png, built by
 * scripts/art/process_runes.py; keep ORDER in sync with that script). Colour and crystal shape both
 * show the item it fits, so they read without colour too, and a white mark on a dark badge shows
 * its kind. sword: ruby · shield: sapphire · breastplate: emerald · sandals: topaz.
 */
const ORDER: ItemId[] = ['sword', 'shield', 'breastplate', 'sandals'];
const CELL = 64;
/** Rough size of the crystals inside their cell (large row, small row). */
const CONTENT = { large: 50, small: 25 };
/** Below this display size the small crystal is used (crisper than shrinking the large one). */
const SMALL_BELOW = 34;
/** Smallest display size that still gets the kind mark. */
const MARK_FROM = 30;
export const RUNES_TEXTURE = 'runes';

export function loadRunesSheet(load: Phaser.Loader.LoaderPlugin): void {
  load.spritesheet(RUNES_TEXTURE, runesSheetUrl, { frameWidth: CELL, frameHeight: CELL });
}

export function useNearestFilterForRunes(textures: Phaser.Textures.TextureManager): void {
  if (textures.exists(RUNES_TEXTURE))
    textures.get(RUNES_TEXTURE).setFilter(Phaser.Textures.FilterMode.NEAREST);
}

/** The white mark for each blessing kind, as stroked segments in unit coordinates. */
const MARKS: Record<RuneId, [number, number, number, number][]> = {
  might: [
    [0, -0.45, 0, 0.45],
    [-0.25, 0.2, 0.25, 0.2],
  ],
  zeal: [
    [-0.3, 0.05, 0, -0.25],
    [0, -0.25, 0.3, 0.05],
    [-0.3, 0.35, 0, 0.05],
    [0, 0.05, 0.3, 0.35],
  ],
  life: [
    [0, -0.35, 0, 0.35],
    [-0.35, 0, 0.35, 0],
  ],
  guard: [
    [-0.35, -0.2, 0.35, -0.2],
    [-0.35, -0.2, 0, 0.35],
    [0.35, -0.2, 0, 0.35],
  ],
  mending: [
    [0, -0.35, 0, 0.35],
    [-0.3, -0.05, 0.3, -0.05],
    [-0.3, 0.35, 0.3, 0.35],
  ],
  renewal: [
    [-0.3, -0.3, 0.3, -0.3],
    [0.3, -0.3, 0.3, 0.3],
    [0.3, 0.3, -0.3, 0.3],
  ],
  haste: [
    [-0.35, -0.1, -0.05, 0.2],
    [-0.05, 0.2, -0.35, 0.5],
    [0.05, -0.1, 0.35, 0.2],
    [0.35, 0.2, 0.05, 0.5],
  ],
  peace: [
    [-0.4, 0.3, 0.4, 0.3],
    [-0.25, 0.05, 0.25, 0.05],
  ],
};

/**
 * Draws a gem at (x, y), about `size` px tall. Pass a blessing for a full gem with its mark, or only
 * an item for an empty slot: that item's crystal as a dim silhouette. A mix (forged from two
 * blessings) carries both marks on a split badge.
 */
export function runeIcon(
  scene: Phaser.Scene,
  x: number,
  y: number,
  size: number,
  item: ItemId,
  rune?: BlessingKind,
  /** Draw the blessing's mark badge on the crystal (default); false shows the crystal alone. */
  showMark = true,
  /**
   * The tier a forging raised it to: 2 has a golden glow behind the crystal and a star in the
   * corner; 3 a brighter double ring and two stars.
   */
  tier: RuneTier = 1,
): Phaser.GameObjects.Container {
  const box = scene.add.container(x, y);
  if (tier >= 2 && rune) {
    box.add(
      scene.add
        .circle(0, 0, size * 0.62, tier === 3 ? 0xfff8d8 : 0xfff1b0, tier === 3 ? 0.55 : 0.4)
        .setStrokeStyle(Math.max(2, size / 22), 0xf4c95d, 0.9),
    );
    if (tier === 3)
      box.add(
        scene.add
          .circle(0, 0, size * 0.72, 0xffffff, 0)
          .setStrokeStyle(Math.max(2, size / 26), 0xffffff, 0.85),
      );
  }
  const small = size < SMALL_BELOW;
  const frame = ORDER.indexOf(item) + (small ? ORDER.length : 0);
  const scale = size / (small ? CONTENT.small : CONTENT.large);
  const gem = scene.add.sprite(0, 0, RUNES_TEXTURE, frame).setScale(scale);
  box.add(gem);
  if (!rune) {
    gem.setTintFill(0x000000).setAlpha(0.35);
    return box;
  }
  const star = (sx: number, sy: number) =>
    scene.add
      .text(sx, sy, '★', {
        fontSize: `${Math.max(14, Math.round(size * 0.36))}px`,
        color: tier === 3 ? '#fff4c0' : '#f4c95d',
        stroke: '#4a2c12',
        strokeThickness: Math.max(2, Math.round(size / 18)),
      })
      .setOrigin(0.5);
  if (tier >= 2) box.add(star(-size * 0.4, -size * 0.4));
  if (tier === 3) box.add(star(size * 0.4, -size * 0.4));
  // Too small for a legible mark: the crystal alone (callers name the blessing beside it).
  if (size < MARK_FROM || !showMark) return box;
  // The mark sits on a round badge at the lower right, so it stays clear on any crystal.
  const r = Math.max(7, size * 0.24);
  const bx = size * 0.32;
  const by = size * 0.3;
  const g = scene.add.graphics({ x: bx, y: by });
  const marks: RuneId[] = isMix(rune) ? [...MIXES[rune].parts] : [rune];
  // A mix's badge is twice as wide: one mark for each blessing it was forged from.
  const half = marks.length === 2 ? r * 0.95 : 0;
  g.fillStyle(0x1a120a, 0.85).fillRoundedRect(-r - half, -r, 2 * (r + half), 2 * r, r);
  g.lineStyle(Math.max(1, r / 6), ITEMS[item].color, 1).strokeRoundedRect(
    -r - half,
    -r,
    2 * (r + half),
    2 * r,
    r,
  );
  if (half) g.lineBetween(0, -r * 0.7, 0, r * 0.7);
  g.lineStyle(Math.max(1.5, r / 4), 0xffffff, 0.95);
  const m = r * (half ? 0.8 : 1.15);
  marks.forEach((mark, i) => {
    const ox = half ? (i === 0 ? -half : half) : 0;
    for (const [x1, y1, x2, y2] of MARKS[mark])
      g.lineBetween(ox + x1 * m, y1 * m, ox + x2 * m, y2 * m);
  });
  if (half) g.x -= half * 0.5;
  box.add(g);
  return box;
}

/**
 * A Forge recipe: a rolled parchment scroll tied with a wax seal in the colour of the item its
 * blessing fits. `item` null draws a sealed, unknown recipe (grey seal).
 */
export function recipeIcon(
  scene: Phaser.Scene,
  x: number,
  y: number,
  size: number,
  item: ItemId | null,
): Phaser.GameObjects.Container {
  const box = scene.add.container(x, y);
  const g = scene.add.graphics();
  const w = size * 0.62;
  const h = size * 0.78;
  const roll = size * 0.13;
  const ink = 0x4a2c12;
  const px = Math.max(2, Math.round(size / 24));
  // The sheet, with a few lines of writing.
  g.fillStyle(0xf2dfae).fillRect(-w / 2, -h / 2, w, h);
  g.fillStyle(0xd8bc80).fillRect(w / 2 - px * 2, -h / 2, px * 2, h);
  g.lineStyle(px, ink, 1).strokeRect(-w / 2, -h / 2, w, h);
  g.fillStyle(0xb08a58);
  for (let i = 0; i < 3; i++)
    g.fillRect(-w / 2 + px * 3, -h / 2 + h * (0.2 + i * 0.17), w * 0.66 - i * px * 3, px);
  // The rolled ends.
  for (const ry of [-h / 2, h / 2]) {
    g.fillStyle(0xe4c88c).fillRect(-w / 2 - px * 2, ry - roll / 2, w + px * 4, roll);
    g.fillStyle(0xc8a468).fillRect(-w / 2 - px * 2, ry, w + px * 4, roll / 2);
    g.lineStyle(px, ink, 1).strokeRect(-w / 2 - px * 2, ry - roll / 2, w + px * 4, roll);
  }
  // The wax seal.
  const seal = item ? ITEMS[item].color : 0x8a7a6a;
  g.fillStyle(seal).fillCircle(0, h * 0.24, size * 0.13);
  g.lineStyle(px, ink, 1).strokeCircle(0, h * 0.24, size * 0.13);
  g.fillStyle(0xffffff, 0.45).fillCircle(-size * 0.04, h * 0.24 - size * 0.04, size * 0.035);
  box.add(g);
  return box;
}

/** "#rrggbb" for text in an item's blessing colour. */
export const runeHex = (item: ItemId): string =>
  `#${ITEMS[item].color.toString(16).padStart(6, '0')}`;

export const runeItem = (rune: BlessingKind): ItemId => RUNES[rune].item;
