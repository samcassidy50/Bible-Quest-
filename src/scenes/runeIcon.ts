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
import runes32Url from '../assets/items/runes-smooth-32.webp';
import runes64Url from '../assets/items/runes-smooth-64.webp';
import runes128Url from '../assets/items/runes-smooth-128.webp';
import runes256Url from '../assets/items/runes-smooth-256.webp';

/**
 * Blessing gems and recipe scrolls: smooth pictures painted by scripts/art/paint_runes.py (keep
 * ORDER, the scrolls after it and the cell sizes in sync with that script). A gem's colour and
 * crystal shape both show the item it fits, so they read without colour too, and a white mark on a
 * dark badge shows its kind. sword: ruby · shield: sapphire · breastplate: emerald · sandals: topaz.
 */
const ORDER: ItemId[] = ['sword', 'shield', 'breastplate', 'sandals'];
/** The same pictures at several sizes, smallest first: shrinking a big one a lot would make it shimmer. */
const SHEETS = [
  { cell: 32, url: runes32Url },
  { cell: 64, url: runes64Url },
  { cell: 128, url: runes128Url },
  { cell: 256, url: runes256Url },
];
/** How much of its cell a picture fills. */
const FILL = 0.92;
/** Smallest display size that still gets the kind mark. */
const MARK_FROM = 30;
const textureKey = (cell: number): string => `runes-${cell}`;

export function loadRunesSheet(load: Phaser.Loader.LoaderPlugin): void {
  for (const { cell, url } of SHEETS)
    load.spritesheet(textureKey(cell), url, { frameWidth: cell, frameHeight: cell });
}

/** One picture of the sheet, centred, `size` px across. */
function picture(scene: Phaser.Scene, frame: number, size: number): Phaser.GameObjects.Sprite {
  const across = size / FILL;
  const { cell } = SHEETS.find((s) => s.cell >= across) ?? SHEETS[SHEETS.length - 1]!;
  return scene.add.sprite(0, 0, textureKey(cell), frame).setScale(across / cell);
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
 * Draws a gem at (x, y), about `size` px across. Pass a blessing for a full gem with its mark, or only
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
  const gem = picture(scene, ORDER.indexOf(item), size);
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
  // The scrolls follow the gems in the sheet, the unknown one last.
  const frame = ORDER.length + (item ? ORDER.indexOf(item) : ORDER.length);
  return scene.add.container(x, y, [picture(scene, frame, size)]);
}

/** "#rrggbb" for text in an item's blessing colour. */
export const runeHex = (item: ItemId): string =>
  `#${ITEMS[item].color.toString(16).padStart(6, '0')}`;

export const runeItem = (rune: BlessingKind): ItemId => RUNES[rune].item;
