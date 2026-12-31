import Phaser from 'phaser';
import arrowUrl from '../../assets/ui/arrow.webp';
import panelUrl from '../../assets/ui/panel-smooth.webp';
import star64Url from '../../assets/ui/star-64.webp';
import star192Url from '../../assets/ui/star-192.webp';
import starEmpty64Url from '../../assets/ui/star-empty-64.webp';
import starEmpty192Url from '../../assets/ui/star-empty-192.webp';

/**
 * The interface's pieces, all smooth: cards and menus are a cream panel in a gold rim whose middle
 * stretches to any size, buttons are drawn here in the same gold rim, and the stars and the hint
 * arrow are pictures. scripts/art/paint_ui.py paints the pictures. (The game's interface used to
 * be pixel art, hence this file's name.)
 */
export const UI = {
  panel: 'ui-panel',
  button: 'ui-button',
  arrow: 'ui-arrow',
} as const;

/** The unit the win and blessing cards are laid out in, in design px. */
export const UI_SCALE = 3;

/** The panel: picture pixels per design px, and the design px at each edge that never stretch. */
const PANEL_DENSITY = 2;
const PANEL_SLICE = 28;

/** Each star at two sizes: shrinking the big one a lot would make it shimmer. */
const STAR_CELLS = [64, 192];
const starKey = (lit: boolean, cell: number): string => `ui-star${lit ? '' : '-empty'}-${cell}`;

const URLS: Record<string, string> = {
  [UI.panel]: panelUrl,
  [UI.arrow]: arrowUrl,
  [starKey(true, 64)]: star64Url,
  [starKey(true, 192)]: star192Url,
  [starKey(false, 64)]: starEmpty64Url,
  [starKey(false, 192)]: starEmpty192Url,
};

/** What `panelBox` returns. */
export type UiBox = Phaser.GameObjects.Image | Phaser.GameObjects.NineSlice;

/** Text colour on a panel. */
export const PANEL_INK = '#4a2c12';

export function loadPixelUi(load: Phaser.Loader.LoaderPlugin): void {
  for (const [key, url] of Object.entries(URLS)) load.image(key, url);
}

/** A star `size` px across: gold when earned, dull stone when not. */
export function starImage(
  scene: Phaser.Scene,
  x: number,
  y: number,
  size: number,
  lit: boolean,
): Phaser.GameObjects.Image {
  const cell = STAR_CELLS.find((c) => c >= size * 1.5) ?? STAR_CELLS[STAR_CELLS.length - 1]!;
  return scene.add.image(x, y, starKey(lit, cell)).setDisplaySize(size, size);
}

/** Canvas pixels per design px of a drawn button, so it stays sharp on phones. */
const BUTTON_DENSITY = 2;
const INK = '#4a2210';

/** `color` moved towards white (amount above 0) or black (below 0), as a CSS colour. */
function shade(color: number, amount: number): string {
  const c = Phaser.Display.Color.IntegerToColor(color);
  const to = amount > 0 ? 255 : 0;
  const mix = (v: number) => Math.round(v + (to - v) * Math.abs(amount));
  return `rgb(${mix(c.red)},${mix(c.green)},${mix(c.blue)})`;
}

/**
 * Draws (once per size and colour) a button: a glossy face of `fill` in a gold rim between two
 * dark lines. The rim is thinner on small buttons, to leave room for their words.
 */
export function buttonTexture(
  scene: Phaser.Scene,
  width: number,
  height: number,
  fill: number,
): string {
  const w = Math.round(width);
  const h = Math.round(height);
  const key = `${UI.button}-${w}x${h}-${fill.toString(16)}`;
  if (scene.textures.exists(key)) return key;
  const canvas = scene.textures.createCanvas(key, w * BUTTON_DENSITY, h * BUTTON_DENSITY)!;
  const ctx = canvas.getContext();
  ctx.scale(BUTTON_DENSITY, BUTTON_DENSITY);
  const line = Phaser.Math.Clamp(h * 0.035, 1, 2);
  const rim = Phaser.Math.Clamp(h * 0.075, 1.5, 4);
  const corner = Math.min(14, h / 2.6);
  /** The button's outline, `inset` px in from its edge. */
  const trace = (inset: number) => {
    const r = Math.max(1, corner - inset * 0.7);
    const [x0, y0, x1, y1] = [inset, inset, w - inset, h - inset];
    ctx.beginPath();
    ctx.moveTo(x0 + r, y0);
    ctx.arcTo(x1, y0, x1, y1, r);
    ctx.arcTo(x1, y1, x0, y1, r);
    ctx.arcTo(x0, y1, x0, y0, r);
    ctx.arcTo(x0, y0, x1, y0, r);
    ctx.closePath();
  };
  const down = (...stops: [number, string][]) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    for (const [at, color] of stops) g.addColorStop(at, color);
    return g;
  };
  const paint = (inset: number, style: string | CanvasGradient) => {
    trace(inset);
    ctx.fillStyle = style;
    ctx.fill();
  };
  paint(0, INK);
  paint(line, down([0, '#fff0b0'], [0.35, '#f3b43a'], [0.75, '#c97f1c'], [1, '#8a4a10']));
  paint(line + rim, INK);
  const face = line * 1.75 + rim;
  paint(face, down([0, shade(fill, 0.3)], [0.5, shade(fill, 0.04)], [1, shade(fill, -0.25)]));
  // The gloss: the upper half a little lighter, ending in a clean line.
  ctx.save();
  trace(face);
  ctx.clip();
  ctx.fillStyle = 'rgba(255,255,255,0.14)';
  ctx.fillRect(0, 0, w, h * 0.46);
  ctx.restore();
  canvas.refresh();
  return key;
}

/** A button's body (no words, not tappable: see Button.ts), centred on (x, y). */
export function buttonBox(
  scene: Phaser.Scene,
  x: number,
  y: number,
  width: number,
  height: number,
  fill: number,
): Phaser.GameObjects.Image {
  return scene.add
    .image(x, y, buttonTexture(scene, width, height, fill))
    .setScale(1 / BUTTON_DENSITY);
}

/** A cream panel in a gold rim, centred on (x, y) unless an origin is set. */
export function panelBox(
  scene: Phaser.Scene,
  x: number,
  y: number,
  width: number,
  height: number,
): UiBox {
  const d = PANEL_DENSITY;
  const s = PANEL_SLICE * d;
  // Without WebGL there are no nine-slices: the whole picture stretches instead.
  if (scene.renderer.type !== Phaser.WEBGL)
    return scene.add.image(x, y, UI.panel).setDisplaySize(width, height);
  return scene.add
    .nineslice(x, y, UI.panel, undefined, width * d, height * d, s, s, s, s)
    .setScale(1 / d);
}
