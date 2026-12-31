import Phaser from 'phaser';
import type { Setting } from '../../core/content/schema';
import { createRng, type Rng } from '../../core/rng';
import { updateTestState } from '../../services/testHooks';
import { addGlow, GOLD_RGB, rayTexture } from '../fx/light';
import {
  hasBirds,
  loadedLayers,
  SCENE_GROUND_Y,
  SCENE_H,
  SCENE_LANDMARK_X,
  SCENE_LAYERS,
  SCENE_TILE_W,
  sceneKey,
  type SceneLayer,
} from './sceneArt';

/** Width of the repeating parallax tiles. */
const T = 1024;
const FAR_H = 300;
const MID_H = 280;
const GROUND_H = 320;
/**
 * Transparent rows under the far and middle layers. Tile sprites repeat vertically too, so a
 * solid bottom row would bleed a 1px seam onto the layer's top edge.
 */
const PAD = 4;

type G = Phaser.GameObjects.Graphics;
export type Weather = 'storm' | 'clearing';

// ── Painted layers ───────────────────────────────────────────────────────────

/**
 * Painted layers are drawn in native units (a 512-wide strip, a 560-wide sky) shown 3x larger,
 * like the hero. A layer painted at a finer resolution is simply a larger image: the game
 * derives its scale from its width, so one native unit always covers 3 design pixels.
 */
const BACKDROP_PX = 3;
const STRIP_DESIGN_W = 512 * BACKDROP_PX;
const SKY_DESIGN_W = 560 * BACKDROP_PX;
/** Transparent rows (native) under the painted far and middle strips. */
const IMG_PAD = 2;
type Layer = 'sky' | 'far' | 'mid' | 'ground' | 'landmark';
type Strip = 'far' | 'mid' | 'ground';

/**
 * Pixel-art layers painted by scripts/art/paint_backdrops.py, named `<env>-<layer>.png`.
 * Any layer without an image falls back to the code-drawn version below.
 */
const IMAGE_URLS = import.meta.glob<string>(
  // (The hearth is only the guide of the Forge's painting: menus/forgeFire.ts.)
  ['../../assets/backdrops/*.png', '!../../assets/backdrops/forge-hearth.png'],
  {
    eager: true,
    query: '?url',
    import: 'default',
  },
);
const IMAGES = Object.entries(IMAGE_URLS).map(([path, url]) => ({
  key: `bdimg-${path
    .split('/')
    .pop()!
    .replace(/\.png$/, '')}`,
  url,
}));
const imageKey = (env: string, layer: Layer) => `bdimg-${env}-${layer}`;

/** Where each painted landmark stands: x as a fraction of the width, bottom below the ground line. */
const LANDMARK_AT: Record<string, { x: number; dy: number }> = {
  'flood-storm': { x: 0.78, dy: -48 }, // riding high enough that the waves only hide its keel
  'flood-clearing': { x: 0.78, dy: -48 },
  babel: { x: 0.72, dy: -6 },
  grove: { x: 0.76, dy: -27 }, // the tree, rooted behind the undergrowth
  fields: { x: 0.8, dy: -30 },
  shipyard: { x: 0.78, dy: -30 },
  sodom: { x: 0.74, dy: -24 }, // the city gate, standing on the street behind the houses
  canaan: { x: 0.76, dy: -24 }, // Jacob's tent, pitched behind the olive trees
  dothan: { x: 0.7, dy: -22 }, // the dry pit
  caravan: { x: 0.78, dy: -24 }, // a loaded camel by a palm
  estate: { x: 0.76, dy: -30 }, // the great house's painted doorway
  palace: { x: 0.6, dy: -10 }, // Pharaoh's throne on its steps
  granary: { x: 0.8, dy: -28 }, // the tall storehouse
  goshen: { x: 0.76, dy: -26 }, // the family's homestead
  temple: { x: 0.76, dy: -24 }, // the temple, rising behind its porch
  well: { x: 0.74, dy: -26 }, // Jacob's well
  galilee: { x: 0.76, dy: -22 }, // a fishing boat drawn up on the shore
  jerusalem: { x: 0.76, dy: -24 }, // the city gate
  sheepfold: { x: 0.75, dy: -24 }, // the fold with its one gate
  bethany: { x: 0.76, dy: -26 }, // the rock tomb behind the olives
  'upper-room': { x: 0.72, dy: -10 }, // the supper table
  'garden-tomb': { x: 0.75, dy: -26 }, // the open tomb
};

/** The light painted into a sky (native sky pixels, 560x200): effects gather around it. */
const SKY_LIGHT: Record<string, [number, number]> = {
  deep: [306, 99], // the light hovering over the waters
  light: [330, 100], // the rising sun, clear of the far hills
};

/** Queues every painted backdrop layer on a loader (call from a scene's preload). */
export function loadBackdropImages(load: Phaser.Loader.LoaderPlugin): void {
  for (const { key, url } of IMAGES) load.image(key, url);
}

/** Keeps the painted layers crisp when scaled up (call once they have loaded). */
export function useNearestFilterForBackdrops(textures: Phaser.Textures.TextureManager): void {
  for (const { key } of IMAGES)
    if (textures.exists(key)) textures.get(key).setFilter(Phaser.Textures.FilterMode.NEAREST);
}

interface Look {
  sky: [number, number, number]; // top, middle, horizon
}

const LOOKS: Record<string, Look> = {
  deep: { sky: [0x04050c, 0x0b1a26, 0x1d3c47] },
  light: { sky: [0x1d2b5a, 0x7a5a8e, 0xffc56b] },
  garden: { sky: [0x4f9fe0, 0x8cc8ef, 0xd9f2fb] },
  wilderness: { sky: [0x3b2a3a, 0x8a4a3a, 0xe0944e] },
  'flood-storm': { sky: [0x151a24, 0x2a3240, 0x4c5868] },
  'flood-clearing': { sky: [0x5f86b4, 0x9db8d4, 0xf6dcae] },
  babel: { sky: [0x3f74b8, 0x8fb4d8, 0xf8dca2] },
  // These are always painted; the colours only show if an image fails to load.
  shore: { sky: [0x2f78c8, 0x8fc8ec, 0xf0f8ec] },
  grove: { sky: [0x27356e, 0x8494c4, 0xfbe0a8] },
  fields: { sky: [0x1c1830, 0x6a4660, 0xf8d888] },
  shipyard: { sky: [0x1a202e, 0x5a6676, 0xf6e6ae] },
  wilds: { sky: [0x3576c4, 0x8ebee6, 0xf6f0cc] },
  sodom: { sky: [0x0e0c22, 0x603054, 0xf0ac68] },
  plain: { sky: [0x3a4a7a, 0x967c9a, 0xfce2aa] },
  brimstone: { sky: [0x140a0e, 0x702416, 0xf49a40] },
  canaan: { sky: [0x4a7cc0, 0xa2c0d6, 0xf6e6b4] },
  dothan: { sky: [0x3e78c4, 0xa0c6de, 0xf8dc9c] },
  caravan: { sky: [0x2a2a5a, 0x8a5872, 0xf8d07a] },
  estate: { sky: [0x2e70c8, 0x8cbce2, 0xf2e6b8] },
  prison: { sky: [0x14121a, 0x302a30, 0x5a4e48] },
  nile: { sky: [0x4a86c8, 0xa6c8d8, 0xf8e2a4] },
  palace: { sky: [0x0e1a3a, 0xac865a, 0xe2c290] },
  granary: { sky: [0x5a7ab0, 0xbab8b4, 0xf8d07a] },
  goshen: { sky: [0x3a5a96, 0x9c9ca4, 0xf8d080] },
  jordan: { sky: [0x3f7cc4, 0x8cbadc, 0xf2e6be] },
  cana: { sky: [0x3f7cc4, 0x8cbadc, 0xf2e6be] },
  temple: { sky: [0x3f7cc4, 0x8cbadc, 0xf2e6be] },
  well: { sky: [0x3f7cc4, 0x8cbadc, 0xf2e6be] },
  galilee: { sky: [0x3f7cc4, 0x8cbadc, 0xf2e6be] },
  'lake-storm': { sky: [0x080a1c, 0x1d2648, 0x485874] },
  jerusalem: { sky: [0x3f7cc4, 0x8cbadc, 0xf2e6be] },
  sheepfold: { sky: [0x46508e, 0xbc9ca4, 0xfce0a0] },
  bethany: { sky: [0x3f7cc4, 0x8cbadc, 0xf2e6be] },
  'upper-room': { sky: [0x241810, 0x4e3726, 0x9a7654] },
  vineyard: { sky: [0x3f7cc4, 0x8cbadc, 0xf2e6be] },
  gethsemane: { sky: [0x080a1c, 0x1d2648, 0x485874] },
  courtyard: { sky: [0x080a1c, 0x1d2648, 0x485874] },
  golgotha: { sky: [0x17131f, 0x4e3a42, 0xc49a70] },
  'garden-tomb': { sky: [0x3a4a8a, 0xd0a4a8, 0xfff2c8] },
  cave: { sky: [0x06050b, 0x151226, 0x2e2547] },
};

/** Draws `fn` at x and again one tile left/right when near an edge, so tiles repeat seamlessly. */
function wrapDraw(x: number, margin: number, fn: (x: number) => void): void {
  fn(x);
  if (x < margin) fn(x + T);
  if (x > T - margin) fn(x - T);
}

/** A smooth tileable ridge line: sum of sines whose periods divide the tile width. */
function ridge(
  g: G,
  color: number,
  alpha: number,
  base: number,
  amps: [number, number][],
  h: number,
  phase = 0,
): void {
  const pts: Phaser.Math.Vector2[] = [new Phaser.Math.Vector2(0, h)];
  for (let x = 0; x <= T; x += 8) {
    let y = base;
    amps.forEach(([k, a], i) => (y -= a * Math.sin((2 * Math.PI * k * x) / T + phase + i)));
    pts.push(new Phaser.Math.Vector2(x, y));
  }
  pts.push(new Phaser.Math.Vector2(T, h));
  g.fillStyle(color, alpha).fillPoints(pts, true);
}

/**
 * Environment behind the reading and the battle (docs/DESIGN.md §2.1): a sky with its own light
 * and landmarks, three parallax layers that tile seamlessly, and small living effects.
 * All art is original: painted layers where they exist, drawn in code otherwise.
 *
 * With a `passage` whose smooth picture is loaded (./sceneArt), that picture takes the place of the
 * sky and every layer, in parallax: its sky hangs back, its land drifts and its ground runs past.
 */
export class Backdrop {
  private readonly key: string;
  private readonly sky: G;
  private readonly landmarks: G;
  private readonly far: Phaser.GameObjects.TileSprite;
  private readonly mid: Phaser.GameObjects.TileSprite;
  private readonly ground: Phaser.GameObjects.TileSprite;
  private readonly fx: Phaser.GameObjects.Container;
  private readonly flash: Phaser.GameObjects.Rectangle;
  /** Painted layers (pixel-art images); a missing one is drawn in code instead. */
  private readonly skyImage?: Phaser.GameObjects.Image;
  private readonly landmarkImage?: Phaser.GameObjects.Image;
  private readonly painted: Record<Layer, boolean>;
  /** Design pixels per painted image pixel (see BACKDROP_PX). */
  private readonly px: number;
  private fxTimers: Phaser.Time.TimerEvent[] = [];
  /** The effects' looping tweens: Phaser would keep them running after their objects are gone. */
  private fxTweens: Phaser.Tweens.Tween[] = [];
  /** The layers of the passage's smooth picture, when it has one. */
  private readonly picture?: { layer: SceneLayer; tile: Phaser.GameObjects.TileSprite }[];
  /** How long the picture has been scrolling (ms of running). */
  private ran = 0;
  private W = 0;
  private H = 0;
  private groundY = 0;

  constructor(
    private readonly scene: Phaser.Scene,
    readonly setting: Setting,
    readonly weather: Weather | undefined,
    private readonly freeze = false,
    private readonly passage?: string,
  ) {
    this.key = setting === 'flood' ? `flood-${weather ?? 'storm'}` : setting;
    const layers = passage ? loadedLayers(scene.textures, passage) : [];
    updateTestState({ backdropPicture: layers.length ? passage : null });
    const has = (layer: Layer) => scene.textures.exists(imageKey(this.key, layer));
    this.painted = {
      sky: has('sky'),
      far: has('far'),
      mid: has('mid'),
      ground: has('ground'),
      landmark: has('landmark'),
    };
    this.px = this.imageScale();
    this.makeTextures();
    this.sky = scene.add.graphics().setDepth(-30);
    if (this.painted.sky)
      this.skyImage = scene.add
        .image(0, 0, imageKey(this.key, 'sky'))
        .setOrigin(0.5, 1)
        .setDepth(-29);
    this.landmarks = scene.add.graphics().setDepth(-27);
    if (this.painted.landmark)
      this.landmarkImage = scene.add
        .image(0, 0, imageKey(this.key, 'landmark'))
        .setOrigin(0.5, 1)
        .setScale(this.px)
        .setDepth(-27);
    this.far = this.strip('far', FAR_H + PAD, 1, -28);
    this.mid = this.strip('mid', MID_H + PAD, 1, -26);
    this.ground = this.strip('ground', GROUND_H, 0, -25);
    this.fx = scene.add.container(0, 0).setDepth(-24);
    this.flash = scene.add.rectangle(0, 0, 10, 10, 0xffffff, 0).setOrigin(0).setDepth(-23);
    if (passage && layers.length) {
      this.picture = layers.map((layer) => ({
        layer,
        tile: scene.add
          .tileSprite(0, 0, 10, 10, sceneKey(passage, layer))
          .setOrigin(0)
          .setDepth(SCENE_LAYERS[layer].depth),
      }));
      for (const o of [this.sky, this.skyImage, this.landmarks, this.landmarkImage])
        o?.setVisible(false);
      for (const o of [this.far, this.mid, this.ground]) o.setVisible(false);
    }
  }

  /** A tiling layer: the painted strip scaled up crisply, or the code-drawn texture. */
  private strip(layer: Strip, codeH: number, originY: number, depth: number) {
    const key = this.painted[layer] ? imageKey(this.key, layer) : `bd-${this.key}-${layer}`;
    const h = this.painted[layer] ? this.scene.textures.getFrame(key).height * this.px : codeH;
    const s = this.scene.add.tileSprite(0, 0, 10, h, key).setOrigin(0, originY).setDepth(depth);
    if (this.painted[layer]) s.setTileScale(this.px);
    return s;
  }

  /** Design pixels per image pixel: 3 for chunky pixel art, 1 for layers painted at full size. */
  private imageScale(): number {
    const width = (layer: Layer) => this.scene.textures.getFrame(imageKey(this.key, layer)).width;
    const strip = (['ground', 'mid', 'far'] as const).find((l) => this.painted[l]);
    if (strip) return STRIP_DESIGN_W / width(strip);
    if (this.painted.sky) return SKY_DESIGN_W / width('sky');
    return BACKDROP_PX;
  }

  /** Height of a painted layer, in design pixels. */
  private paintedH(layer: Layer): number {
    return this.scene.textures.getFrame(imageKey(this.key, layer)).height * this.px;
  }

  /** Colour of one pixel of a painted layer (to extend its edges past the image). */
  private pixel(layer: Layer, x: number, y: number): number {
    return this.scene.textures.getPixel(x, y, imageKey(this.key, layer))?.color ?? 0;
  }

  /** Re-lays out every layer for the current screen size and ground line. */
  layout(W: number, H: number, groundY: number): void {
    this.W = W;
    this.H = H;
    this.groundY = groundY;
    if (this.picture) {
      this.placePicture();
      this.flash.setSize(W, H);
      this.startFx();
      return;
    }
    this.drawSky();
    this.drawLandmarks();
    const gy = Math.round(groundY);
    const pad = IMG_PAD * BACKDROP_PX;
    if (this.painted.far) this.far.setPosition(0, gy - 15 + pad).setSize(W, this.far.height);
    else this.far.setPosition(0, gy - 18 + PAD).setSize(W, FAR_H + PAD);
    if (this.painted.mid) this.mid.setPosition(0, gy + 15 + pad).setSize(W, this.mid.height);
    else this.mid.setPosition(0, gy + 12 + PAD).setSize(W, MID_H + PAD);
    if (this.painted.ground) this.ground.setPosition(0, gy - 15).setSize(W, this.ground.height);
    else this.ground.setPosition(0, gy - 14).setSize(W, Math.max(GROUND_H, H - gy + 14));
    this.flash.setSize(W, H);
    this.startFx();
  }

  /** Design pixels per picture pixel: big enough to reach the top and the bottom of the screen. */
  get pictureScale(): number {
    const { H, groundY } = this;
    return Math.max(groundY / SCENE_GROUND_Y, (H - groundY) / (SCENE_H - SCENE_GROUND_Y));
  }

  /** Fits the picture's ground line to the screen's. */
  private placePicture(): void {
    const k = this.pictureScale;
    for (const { layer, tile } of this.picture!) {
      const image = this.scene.textures.getFrame(sceneKey(this.passage!, layer));
      const scale = (SCENE_TILE_W / image.width) * k; // the sky is stored at half size
      tile
        .setPosition(0, this.groundY + (SCENE_LAYERS[layer].top - SCENE_GROUND_Y) * k)
        .setSize(this.W, image.height * scale)
        // From the middle of the first pixel row to the middle of the last: at the very edges the
        // repeating picture blends its top and bottom rows, which shows as a thin line.
        .setTileScale(scale, (scale * image.height) / (image.height - 1));
      tile.tilePositionY = 0.5;
    }
    this.slidePicture();
  }

  /** Parallax. The picture starts with its landmark towards the right, clear of the hero. */
  private slidePicture(): void {
    const start = SCENE_LANDMARK_X * SCENE_TILE_W * this.pictureScale - this.W * 0.74;
    for (const { layer, tile } of this.picture!)
      tile.tilePositionX = (start + this.ran * SCENE_LAYERS[layer].speed) / tile.tileScaleX;
  }

  /** Which layers are painted images rather than drawn in code (exposed to tests). */
  get paintedLayers(): Layer[] {
    return (Object.keys(this.painted) as Layer[]).filter((l) => this.painted[l]);
  }

  /** Parallax: the ground moves fastest, distant layers slowest (same screen speed either way). */
  scroll(dt: number): void {
    if (this.picture) {
      this.ran += dt;
      this.slidePicture();
      return;
    }
    const k = (layer: Strip) => (this.painted[layer] ? 1 / this.px : 1);
    this.far.tilePositionX += dt * 0.02 * k('far');
    this.mid.tilePositionX += dt * 0.07 * k('mid');
    this.ground.tilePositionX += dt * 0.3 * k('ground');
  }

  destroy(): void {
    this.stopFx();
    for (const o of [
      this.sky,
      this.skyImage,
      this.landmarks,
      this.landmarkImage,
      this.far,
      this.mid,
      this.ground,
      this.fx,
      this.flash,
      ...(this.picture ?? []).map((p) => p.tile),
    ])
      o?.destroy();
  }

  // ── Sky and landmarks (not tiled) ──────────────────────────────────────────

  /** Lays out the painted sky (centred, bottom just under the ground line) and fills around it. */
  private placePaintedSky(): void {
    const { W, groundY: gy } = this;
    const img = this.skyImage!;
    const scale = Math.max(this.px, W / img.width);
    img.setScale(scale).setPosition(Math.round(W / 2), Math.round(gy) + 12);
    const g = this.sky.clear();
    g.fillStyle(this.pixel('sky', 0, 0), 1).fillRect(0, 0, W, img.y - img.height * scale + 1);
    this.fillUnderGround(g);
  }

  /** Where an effect's light source is: on the painted sky if there is one, else the fallback. */
  private lightAt(fallbackX: number, fallbackY: number): { x: number; y: number } {
    const at = SKY_LIGHT[this.key];
    const img = this.skyImage;
    if (!img || !at) return { x: fallbackX, y: fallbackY };
    return {
      x: img.x + (at[0] - 280) * (img.displayWidth / 560),
      y: img.y - (200 - at[1]) * (img.displayHeight / 200),
    };
  }

  /** Below a painted ground strip (tall screens), continue its bottom colour. */
  private fillUnderGround(g: G): void {
    if (!this.painted.ground) return;
    const bottom = Math.round(this.groundY) - 15 + this.paintedH('ground');
    const c = this.pixel(
      'ground',
      0,
      this.scene.textures.getFrame(imageKey(this.key, 'ground')).height - 1,
    );
    if (bottom < this.H) g.fillStyle(c, 1).fillRect(0, bottom - 1, this.W, this.H - bottom + 1);
  }

  private drawSky(): void {
    if (this.painted.sky) return this.placePaintedSky();
    const { W, groundY: gy } = this;
    const [top, middle, horizon] = LOOKS[this.key]!.sky;
    const g = this.sky.clear();
    g.fillGradientStyle(top, top, middle, middle, 1).fillRect(0, 0, W, gy * 0.55);
    g.fillGradientStyle(middle, middle, horizon, horizon, 1).fillRect(
      0,
      gy * 0.55 - 1,
      W,
      gy * 0.45 + 40,
    );

    const rng = createRng(3);
    switch (this.key) {
      case 'deep':
        // Soft light hovering over the waters.
        for (let r = 140; r > 0; r -= 14)
          g.fillStyle(0xfff3c4, 0.05).fillCircle(W * 0.56, gy * 0.42, r);
        g.fillStyle(0xfffbe6, 0.5).fillCircle(W * 0.56, gy * 0.42, 10);
        break;
      case 'light': {
        // Darkness to the west giving way to dawn; the sun rising in the east.
        g.fillGradientStyle(0x050812, 0x050812, 0x050812, 0x050812, 0.75, 0, 0.75, 0).fillRect(
          0,
          0,
          W * 0.5,
          gy + 40,
        );
        for (let i = 0; i < 40; i++)
          g.fillStyle(0xffffff, 0.4 + rng.next() * 0.5).fillCircle(
            rng.next() * W * 0.35,
            rng.next() * gy * 0.6,
            1 + rng.next() * 1.5,
          );
        const sx = W * 0.64;
        const sy = gy - 30;
        for (let r = 260; r > 90; r -= 20) g.fillStyle(0xffe08a, 0.06).fillCircle(sx, sy, r);
        g.fillStyle(0xfff3c0, 1).fillCircle(sx, sy, 88);
        g.fillStyle(0xffffff, 0.6).fillCircle(sx, sy, 60);
        break;
      }
      case 'garden':
        g.fillStyle(0xfff6c8, 0.9).fillCircle(W * 0.82, gy * 0.22, 44);
        for (let r = 120; r > 44; r -= 16)
          g.fillStyle(0xfff6c8, 0.06).fillCircle(W * 0.82, gy * 0.22, r);
        break;
      case 'wilderness':
        for (let r = 200; r > 60; r -= 20)
          g.fillStyle(0xffb070, 0.07).fillCircle(W * 0.3, gy - 50, r);
        g.fillStyle(0xffc08a, 0.85).fillCircle(W * 0.3, gy - 50, 58);
        g.fillStyle(0x8a4a3a, 0.35).fillRect(0, gy - 70, W, 18); // haze bands
        g.fillStyle(0x8a4a3a, 0.25).fillRect(0, gy - 110, W, 12);
        break;
      case 'flood-storm':
        for (let i = 0; i < 26; i++) {
          const x = rng.next() * W;
          const y = rng.next() * gy * 0.45;
          g.fillStyle(i % 2 ? 0x0e121a : 0x232b38, 0.75).fillEllipse(
            x,
            y,
            220 + rng.next() * 260,
            70 + rng.next() * 60,
          );
        }
        break;
      case 'flood-clearing':
        for (let i = 0; i < 14; i++) {
          const x = rng.next() * W;
          const y = rng.next() * gy * 0.35;
          g.fillStyle(0xe8edf2, 0.55).fillEllipse(
            x,
            y,
            180 + rng.next() * 200,
            50 + rng.next() * 40,
          );
        }
        g.fillStyle(0xfff6c8, 0.9).fillCircle(W * 0.18, gy * 0.25, 40);
        break;
      case 'babel':
        for (let r = 150; r > 50; r -= 16)
          g.fillStyle(0xfff4d0, 0.07).fillCircle(W * 0.2, gy * 0.24, r);
        g.fillStyle(0xfffbe8, 1).fillCircle(W * 0.2, gy * 0.24, 46);
        break;
    }
    this.fillUnderGround(g);
  }

  private drawLandmarks(): void {
    const { W, groundY: gy } = this;
    const g = this.landmarks.clear();
    if (this.landmarkImage) {
      const at = LANDMARK_AT[this.key] ?? { x: 0.75, dy: 0 };
      this.landmarkImage.setPosition(Math.round(W * at.x), Math.round(gy + at.dy));
      return;
    }
    if (this.key === 'flood-clearing') {
      // Rainbow over the calming water.
      const bands = [0xe74c3c, 0xf39c12, 0xf1c40f, 0x2ecc71, 0x3498db, 0x5b4bd8, 0x8e44ad];
      const cx = W * 0.58;
      const cy = gy + 40;
      bands.forEach((c, i) => {
        g.lineStyle(14, c, 0.42)
          .beginPath()
          .arc(cx, cy, 380 - i * 13, Math.PI, 0)
          .strokePath();
      });
    }
    if (this.setting === 'flood') {
      // A great wooden ship on the water.
      const x = W * 0.8;
      const y = gy - 26;
      const s = 1;
      g.fillStyle(0x5a3a1e, 1).fillPoints(
        [
          new Phaser.Math.Vector2(x - 170 * s, y - 40),
          new Phaser.Math.Vector2(x + 170 * s, y - 40),
          new Phaser.Math.Vector2(x + 135 * s, y + 10),
          new Phaser.Math.Vector2(x - 135 * s, y + 10),
        ],
        true,
      );
      g.lineStyle(2, 0x2e1c0c, 0.8);
      for (let k = 0; k < 3; k++)
        g.lineBetween(x - 160 + k * 6, y - 30 + k * 14, x + 160 - k * 6, y - 30 + k * 14);
      g.fillStyle(0x6e4a28, 1).fillRect(x - 110, y - 82, 220, 42);
      g.fillStyle(0x4a2e14, 1).fillTriangle(x - 124, y - 82, x + 124, y - 82, x, y - 118);
      g.fillStyle(0x2e1c0c, 1).fillRect(x - 12, y - 70, 24, 22);
    }
    if (this.setting === 'babel') {
      // A tall stepped tower of brick reaching toward the sky.
      const x = W * 0.72;
      const base = gy - 10;
      const tiers = 7;
      for (let i = 0; i < tiers; i++) {
        const w = 300 - i * 38;
        const h = 44;
        const y = base - (i + 1) * h;
        g.fillStyle(i % 2 ? 0xa86a3c : 0x9a5e32, 1).fillRect(x - w / 2, y, w, h);
        g.lineStyle(2, 0x5a3418, 0.6).strokeRect(x - w / 2, y, w, h);
        g.lineStyle(1, 0x5a3418, 0.35);
        for (let bx = x - w / 2 + 14; bx < x + w / 2; bx += 22)
          g.lineBetween(bx, y + 4, bx, y + h - 4);
        g.fillStyle(0x3a2210, 0.8).fillRect(x - 8, y + 14, 16, 22);
      }
      g.lineStyle(6, 0x8a5430, 1).lineBetween(x - 150, base, x + 30, base - 3 * 44); // ramp
      // Scaffolding at the unfinished top.
      g.lineStyle(3, 0x6b4423, 0.9);
      const topY = base - tiers * 44;
      g.lineBetween(x - 40, topY, x - 40, topY - 60)
        .lineBetween(x + 40, topY, x + 40, topY - 50)
        .lineBetween(x - 50, topY - 40, x + 50, topY - 40);
    }
  }

  // ── Tiled layers ───────────────────────────────────────────────────────────

  /** Code-drawn textures for every tiling layer that has no painted image. */
  private makeTextures(): void {
    const rng = createRng(this.key.length * 97 + 13);
    const make = (name: Strip, h: number, draw: (g: G, rng: Rng) => void) => {
      if (this.painted[name] || this.scene.textures.exists(`bd-${this.key}-${name}`)) return;
      const g = this.scene.make.graphics({}, false);
      draw(g, rng);
      g.generateTexture(`bd-${this.key}-${name}`, T, h);
      g.destroy();
    };
    make('far', FAR_H + PAD, (g, r) => this.drawFar(g, r));
    make('mid', MID_H + PAD, (g, r) => this.drawMid(g, r));
    make('ground', GROUND_H, (g, r) => this.drawGround(g, r));
  }

  private drawFar(g: G, rng: Rng): void {
    const h = FAR_H;
    switch (this.key) {
      case 'deep':
        ridge(
          g,
          0x0c2129,
          1,
          h - 70,
          [
            [2, 18],
            [5, 8],
          ],
          h,
        );
        ridge(
          g,
          0x10303a,
          1,
          h - 40,
          [
            [3, 12],
            [7, 6],
          ],
          h,
          1,
        );
        break;
      case 'light':
        ridge(
          g,
          0x3c3260,
          1,
          h - 120,
          [
            [2, 60],
            [5, 25],
            [9, 10],
          ],
          h,
        );
        ridge(
          g,
          0x55447a,
          1,
          h - 70,
          [
            [3, 30],
            [7, 14],
          ],
          h,
          2,
        );
        break;
      case 'garden':
        ridge(
          g,
          0x9fcfb0,
          1,
          h - 110,
          [
            [2, 40],
            [4, 18],
          ],
          h,
        );
        ridge(
          g,
          0x7bbf8c,
          1,
          h - 60,
          [
            [3, 26],
            [6, 10],
          ],
          h,
          1.5,
        );
        break;
      case 'wilderness': {
        // Flat-topped mesas.
        ridge(g, 0x7a4a3a, 0.6, h - 50, [[4, 8]], h);
        for (let i = 0; i < 5; i++) {
          const x = i * (T / 5) + rng.next() * 80;
          const w = 120 + rng.next() * 90;
          const top = h - 120 - rng.next() * 70;
          wrapDraw(x, w, (xx) =>
            g
              .fillStyle(0x6b3e30, 1)
              .fillRect(xx, top, w, h - top)
              .fillTriangle(xx - 30, h, xx, top, xx, h)
              .fillTriangle(xx + w, top, xx + w + 30, h, xx + w, h),
          );
        }
        break;
      }
      case 'flood-storm':
        ridge(
          g,
          0x232c38,
          1,
          h - 90,
          [
            [2, 40],
            [5, 16],
          ],
          h,
        );
        ridge(
          g,
          0x2b4655,
          1,
          h - 34,
          [
            [6, 6],
            [11, 4],
          ],
          h,
          1,
        ); // floodwater covering the land
        break;
      case 'flood-clearing':
        ridge(
          g,
          0x6f8f86,
          1,
          h - 90,
          [
            [2, 36],
            [5, 14],
          ],
          h,
        );
        ridge(
          g,
          0x6a9ab0,
          1,
          h - 34,
          [
            [6, 4],
            [11, 2],
          ],
          h,
          1,
        );
        break;
      case 'babel':
        ridge(
          g,
          0xe6c48c,
          1,
          h - 70,
          [
            [2, 26],
            [5, 10],
          ],
          h,
        );
        ridge(
          g,
          0xd8b07a,
          1,
          h - 40,
          [
            [3, 16],
            [7, 6],
          ],
          h,
          2,
        );
        break;
    }
  }

  private drawMid(g: G, rng: Rng): void {
    const h = MID_H;
    switch (this.key) {
      case 'deep':
        ridge(
          g,
          0x123540,
          1,
          h - 60,
          [
            [4, 14],
            [9, 7],
            [15, 3],
          ],
          h,
        );
        g.lineStyle(2, 0x3f7684, 0.55);
        for (let i = 0; i < 26; i++) {
          const x = rng.next() * T;
          const y = h - 70 + rng.next() * 50;
          wrapDraw(x, 30, (xx) =>
            g
              .beginPath()
              .arc(xx, y, 14, Math.PI * 1.1, Math.PI * 1.9)
              .strokePath(),
          );
        }
        break;
      case 'light':
        ridge(
          g,
          0x6e5a36,
          1,
          h - 70,
          [
            [3, 26],
            [6, 10],
          ],
          h,
        );
        g.lineStyle(3, 0xf2c46a, 0.6);
        for (let x = 0; x < T; x += 6) {
          const y =
            h -
            70 -
            26 * Math.sin((2 * Math.PI * 3 * x) / T) -
            10 * Math.sin((2 * Math.PI * 6 * x) / T + 1);
          g.lineBetween(x, y, x + 6, y);
        }
        break;
      case 'garden':
        ridge(
          g,
          0x56a85e,
          1,
          h - 40,
          [
            [3, 12],
            [7, 6],
          ],
          h,
        );
        for (let i = 0; i < 9; i++) {
          const x = (i + rng.next() * 0.6) * (T / 9);
          const s = 0.8 + rng.next() * 0.5;
          wrapDraw(x, 80, (xx) => this.fruitTree(g, xx, h - 30, s, rng));
        }
        break;
      case 'wilderness':
        ridge(
          g,
          0x8a5a36,
          1,
          h - 34,
          [
            [4, 8],
            [9, 4],
          ],
          h,
        );
        for (let i = 0; i < 6; i++) {
          const x = (i + rng.next() * 0.6) * (T / 6);
          wrapDraw(x, 90, (xx) => this.deadTree(g, xx, h - 30, 0.8 + rng.next() * 0.5));
        }
        for (let i = 0; i < 14; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 30, (xx) => this.thornBush(g, xx, h - 28, 0x4a2e1a));
        }
        break;
      case 'flood-storm':
        ridge(
          g,
          0x2a4a5c,
          1,
          h - 60,
          [
            [4, 22],
            [9, 10],
            [15, 5],
          ],
          h,
        );
        g.fillStyle(0xd8e4ea, 0.55);
        for (let i = 0; i < 18; i++) {
          const x = rng.next() * T;
          const y = h - 72 + rng.next() * 30;
          wrapDraw(x, 30, (xx) => g.fillEllipse(xx, y, 34, 7));
        }
        break;
      case 'flood-clearing':
        ridge(
          g,
          0x5a8fa6,
          1,
          h - 46,
          [
            [4, 6],
            [9, 3],
          ],
          h,
        );
        g.fillStyle(0xffffff, 0.5);
        for (let i = 0; i < 30; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 10, (xx) => g.fillRect(xx, h - 46 + rng.next() * 40, 8, 2));
        }
        break;
      case 'babel':
        ridge(g, 0xcf9f68, 1, h - 30, [[3, 8]], h);
        for (let i = 0; i < 10; i++) {
          const x = (i + rng.next() * 0.5) * (T / 10);
          const w = 50 + rng.next() * 50;
          const bh = 40 + rng.next() * 70;
          wrapDraw(x, w, (xx) => {
            g.fillStyle(i % 2 ? 0xb07a4a : 0xa06c3e, 1).fillRect(xx, h - 30 - bh, w, bh);
            g.fillStyle(0x5a3418, 0.7)
              .fillRect(xx + w * 0.3, h - 30 - bh + 12, 8, 12)
              .fillRect(xx + w * 0.62, h - 30 - bh + 12, 8, 12);
            g.lineStyle(2, 0x6b4423, 0.6).strokeRect(xx, h - 30 - bh, w, bh);
          });
        }
        break;
    }
  }

  private drawGround(g: G, rng: Rng): void {
    const h = GROUND_H;
    const band = (top: number, edge: number, rest: number) => {
      g.fillStyle(rest, 1).fillRect(0, 0, T, h);
      g.fillStyle(edge, 1).fillRect(0, 0, T, top);
    };
    switch (this.key) {
      case 'deep':
        band(14, 0x33424a, 0x1b2327);
        for (let i = 0; i < 40; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 40, (xx) =>
            g
              .fillStyle(0x2a363c, 1)
              .fillEllipse(
                xx,
                30 + rng.next() * (h - 40),
                40 + rng.next() * 60,
                10 + rng.next() * 12,
              ),
          );
        }
        g.fillStyle(0x5b8a96, 0.25);
        for (let i = 0; i < 16; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 40, (xx) => g.fillEllipse(xx, 40 + rng.next() * 120, 70, 8)); // wet sheen
        }
        break;
      case 'light':
        band(12, 0xd8b878, 0xb89a62);
        for (let i = 0; i < 50; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 10, (xx) => this.grassTuft(g, xx, 20 + rng.next() * (h - 30), 0x8a8a3a));
        }
        break;
      case 'garden': {
        band(12, 0x7fd06e, 0x5aa954);
        for (let i = 0; i < 40; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 10, (xx) => this.grassTuft(g, xx, 18 + rng.next() * (h - 30), 0x3f8a3f));
        }
        const petals = [0xff8fb1, 0xffffff, 0xffd84a, 0xc49bff];
        for (let i = 0; i < 60; i++) {
          const x = rng.next() * T;
          const c = petals[i % petals.length]!;
          wrapDraw(x, 8, (xx) => g.fillStyle(c, 1).fillCircle(xx, 16 + rng.next() * (h - 30), 3.5));
        }
        break;
      }
      case 'wilderness':
        band(10, 0xb07a46, 0x9a6a3e);
        g.lineStyle(2, 0x5a3a20, 0.7);
        for (let i = 0; i < 40; i++) {
          let x = rng.next() * T;
          let y = 20 + rng.next() * (h - 40);
          for (let k = 0; k < 4; k++) {
            const nx = x + (rng.next() - 0.5) * 40;
            const ny = y + 6 + rng.next() * 12;
            const a = x;
            const b = y;
            wrapDraw(a, 50, (xx) => g.lineBetween(xx, b, xx + (nx - a), ny));
            x = nx;
            y = ny;
          }
        }
        for (let i = 0; i < 16; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 20, (xx) => this.thistle(g, xx, 30 + rng.next() * (h - 60)));
        }
        break;
      case 'flood-storm':
        band(12, 0x5a4a38, 0x45382a);
        g.fillStyle(0x6f8a96, 0.4);
        for (let i = 0; i < 22; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 40, (xx) =>
            g.fillEllipse(xx, 30 + rng.next() * (h - 40), 60 + rng.next() * 50, 9),
          );
        }
        break;
      case 'flood-clearing':
        band(12, 0x8fae5a, 0x6f8c48);
        for (let i = 0; i < 40; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 10, (xx) => this.grassTuft(g, xx, 20 + rng.next() * (h - 30), 0x4f6e34));
        }
        g.fillStyle(0xa8c8d8, 0.4);
        for (let i = 0; i < 10; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 40, (xx) => g.fillEllipse(xx, 40 + rng.next() * 120, 70, 8));
        }
        break;
      case 'babel':
        band(10, 0xead0a0, 0xe0bf86);
        g.lineStyle(2, 0xc49c62, 0.5);
        for (let i = 0; i < 30; i++) {
          const x = rng.next() * T;
          const y = 20 + rng.next() * (h - 40);
          wrapDraw(x, 30, (xx) =>
            g
              .beginPath()
              .arc(xx, y, 20, Math.PI * 1.15, Math.PI * 1.85)
              .strokePath(),
          );
        }
        for (let i = 0; i < 26; i++) {
          const x = rng.next() * T;
          wrapDraw(x, 20, (xx) => {
            const y = 26 + rng.next() * (h - 50);
            g.fillStyle(0xa4552e, 1).fillRect(xx, y, 22, 10);
            g.lineStyle(1, 0x5a2a14, 0.7).strokeRect(xx, y, 22, 10);
          });
        }
        break;
    }
  }

  private fruitTree(g: G, x: number, base: number, s: number, rng: Rng): void {
    g.fillStyle(0x6b4423, 1).fillRect(x - 7 * s, base - 70 * s, 14 * s, 70 * s);
    const leaves = [0x3f9b4a, 0x4fb058, 0x369044];
    for (let k = 0; k < 5; k++) {
      g.fillStyle(leaves[k % 3]!, 1).fillCircle(
        x + (k - 2) * 18 * s,
        base - 90 * s - (k % 2) * 20 * s,
        32 * s,
      );
    }
    for (let k = 0; k < 6; k++) {
      g.fillStyle(k % 2 ? 0xe74c3c : 0xf4c95d, 1).fillCircle(
        x + (rng.next() - 0.5) * 80 * s,
        base - 80 * s - rng.next() * 50 * s,
        4.5 * s,
      );
    }
  }

  private deadTree(g: G, x: number, base: number, s: number): void {
    g.lineStyle(9 * s, 0x3a2a20, 1).lineBetween(x, base, x - 6 * s, base - 90 * s);
    g.lineStyle(5 * s, 0x3a2a20, 1)
      .lineBetween(x - 4 * s, base - 60 * s, x - 40 * s, base - 95 * s)
      .lineBetween(x - 5 * s, base - 75 * s, x + 30 * s, base - 110 * s)
      .lineBetween(x - 6 * s, base - 90 * s, x - 14 * s, base - 125 * s);
    g.lineStyle(3 * s, 0x3a2a20, 1).lineBetween(
      x + 18 * s,
      base - 95 * s,
      x + 40 * s,
      base - 100 * s,
    );
  }

  private thornBush(g: G, x: number, base: number, color: number): void {
    g.lineStyle(2, color, 0.9);
    for (let k = -3; k <= 3; k++) {
      g.lineBetween(x, base, x + k * 6, base - 18 + Math.abs(k) * 2);
      g.lineBetween(
        x + k * 6,
        base - 18 + Math.abs(k) * 2,
        x + k * 6 + 3,
        base - 22 + Math.abs(k) * 2,
      );
    }
  }

  private thistle(g: G, x: number, y: number): void {
    g.lineStyle(2, 0x5a6a3a, 1).lineBetween(x, y, x, y - 22);
    g.lineBetween(x, y - 10, x - 7, y - 16).lineBetween(x, y - 14, x + 7, y - 20);
    g.fillStyle(0x6a7a3a, 1).fillCircle(x, y - 24, 5);
    g.fillStyle(0x9b5ab8, 1).fillTriangle(x - 5, y - 26, x + 5, y - 26, x, y - 34);
  }

  private grassTuft(g: G, x: number, y: number, color: number): void {
    g.lineStyle(2, color, 0.9)
      .lineBetween(x, y, x - 4, y - 8)
      .lineBetween(x, y, x, y - 10)
      .lineBetween(x, y, x + 4, y - 8);
  }

  // ── Living effects ─────────────────────────────────────────────────────────

  /** Ends the code effects: their timers, their looping tweens and their objects. */
  private stopFx(): void {
    this.fxTimers.forEach((t) => t.remove());
    this.fxTimers = [];
    this.fxTweens.forEach((t) => t.destroy());
    this.fxTweens = [];
    this.fx.removeAll(true);
  }

  private startFx(): void {
    // Every layout (a resize too) starts the effects afresh.
    this.stopFx();
    const { W, groundY: gy } = this;
    const rng = createRng(21);
    const add = <O extends Phaser.GameObjects.GameObject>(o: O) => {
      this.fx.add(o);
      return o;
    };
    const loop = (targets: object, props: Record<string, unknown>) => {
      if (!this.freeze) {
        this.fxTweens.push(
          this.scene.tweens.add({
            ...props,
            targets,
            repeat: -1,
          } as Phaser.Types.Tweens.TweenBuilderConfig),
        );
      }
    };

    switch (this.key) {
      case 'deep': {
        for (let i = 0; i < 6; i++) {
          const m = add(
            this.scene.add.ellipse(
              rng.next() * W,
              gy - 40 - rng.next() * 80,
              360,
              60,
              0xcfe3ea,
              0.06,
            ),
          );
          loop(m, {
            x: m.x + 160,
            duration: 9000 + rng.next() * 6000,
            yoyo: true,
            ease: 'Sine.inOut',
          });
        }
        if (this.picture) break; // its light is painted, and drifts with the scenery
        const hover = this.lightAt(W * 0.56, gy * 0.42);
        for (let i = 0; i < 14; i++) {
          const d = add(
            this.scene.add.circle(
              hover.x + (rng.next() - 0.5) * 260,
              hover.y + rng.next() * 120,
              2,
              0xfff3c4,
              0.7,
            ),
          );
          loop(d, {
            y: d.y - 60,
            alpha: 0,
            duration: 3000 + rng.next() * 3000,
            delay: rng.next() * 2000,
          });
        }
        break;
      }
      case 'light': {
        if (!this.picture) {
          const sun = this.lightAt(W * 0.64, gy - 30);
          // A soft bloom around the sun, and rays that fade with distance and have no hard sides.
          const bloom = add(addGlow(this.scene, sun.x, sun.y, 520, 0.3, { rgb: GOLD_RGB }));
          loop(bloom, { alpha: 0.2, duration: 4000, yoyo: true, ease: 'Sine.inOut' });
          const rays = add(this.scene.add.container(sun.x, sun.y));
          const ray = rayTexture(this.scene.textures);
          for (let i = 0; i < 14; i++) {
            const r = this.scene.add
              .image(0, 0, ray)
              .setOrigin(0, 0.5)
              .setRotation((i / 14) * Math.PI * 2 + rng.next() * 0.15)
              .setScale(0.8 + rng.next() * 0.5, 0.6 + rng.next() * 0.6)
              .setAlpha(0.1 + rng.next() * 0.08)
              .setBlendMode(Phaser.BlendModes.ADD);
            rays.add(r);
            loop(r, {
              alpha: r.alpha * 0.4,
              duration: 2500 + rng.next() * 3000,
              yoyo: true,
              ease: 'Sine.inOut',
              delay: rng.next() * 2000,
            });
          }
          loop(rays, { angle: 360, duration: 90000 });
        }
        for (let i = 0; i < 16; i++) {
          const s = add(
            this.scene.add.star(
              W * 0.4 + rng.next() * W * 0.6,
              rng.next() * gy,
              4,
              1.5,
              5,
              0xfff6c8,
              0.8,
            ),
          );
          loop(s, {
            alpha: 0.1,
            duration: 800 + rng.next() * 1200,
            yoyo: true,
            delay: rng.next() * 1000,
          });
        }
        break;
      }
      case 'garden':
        // Drifting clouds, unless the painted sky has its own.
        for (let i = 0; i < (this.painted.sky ? 0 : 5); i++) {
          const c = add(
            this.scene.add.ellipse(
              rng.next() * W,
              40 + rng.next() * gy * 0.3,
              160 + rng.next() * 120,
              46,
              0xffffff,
              0.85,
            ),
          );
          loop(c, { x: c.x + W * 0.3, duration: 40000 + rng.next() * 20000, yoyo: true });
        }
        for (let i = 0; i < 6; i++) {
          const colors = [0xff8fb1, 0xffd84a, 0xc49bff];
          const b = add(this.scene.add.container(rng.next() * W, gy - 40 - rng.next() * 120));
          const wing = this.scene.add.ellipse(0, 0, 10, 14, colors[i % 3]!, 0.9);
          const wing2 = this.scene.add.ellipse(6, 0, 10, 14, colors[i % 3]!, 0.9);
          b.add([wing, wing2]);
          loop([wing, wing2], { scaleX: 0.2, duration: 160, yoyo: true });
          loop(b, {
            x: b.x + 120 - rng.next() * 240,
            y: b.y - 40,
            duration: 4000 + rng.next() * 3000,
            yoyo: true,
            ease: 'Sine.inOut',
          });
        }
        break;
      case 'wilderness':
        for (let i = 0; i < 18; i++) {
          const d = add(
            this.scene.add.circle(
              rng.next() * W,
              gy - rng.next() * 160,
              2 + rng.next() * 2,
              0xd9a066,
              0.5,
            ),
          );
          loop(d, {
            x: d.x - 300,
            y: d.y + 20,
            alpha: 0,
            duration: 4000 + rng.next() * 3000,
            delay: rng.next() * 3000,
          });
        }
        break;
      case 'flood-storm': {
        for (let i = 0; i < 70; i++) {
          const x = rng.next() * (W + 200);
          const y = rng.next() * this.H;
          const r = add(
            this.scene.add
              .line(0, 0, x, y, x - 10, y + 30, 0xb8c8d8, 0.45)
              .setOrigin(0, 0)
              .setLineWidth(1.5),
          );
          loop(r, { x: -80, y: this.H, duration: 700 + rng.next() * 400, delay: rng.next() * 700 });
        }
        if (!this.freeze) {
          const strike = () => {
            this.flash.setFillStyle(0xffffff, 0.35);
            this.scene.tweens.add({ targets: this.flash, fillAlpha: 0, duration: 400 });
            this.fxTimers.push(this.scene.time.delayedCall(3500 + rng.next() * 4000, strike));
          };
          this.fxTimers.push(this.scene.time.delayedCall(2500, strike));
        }
        break;
      }
      case 'flood-clearing':
        for (let i = 0; i < 18; i++) {
          const s = add(
            this.scene.add.star(rng.next() * W, gy + rng.next() * 30, 4, 1, 4, 0xffffff, 0.8),
          );
          loop(s, {
            alpha: 0,
            duration: 700 + rng.next() * 900,
            yoyo: true,
            delay: rng.next() * 1000,
          });
        }
        break;
      case 'babel':
        for (let i = 0; i < 12; i++) {
          const d = add(
            this.scene.add.circle(rng.next() * W, gy - rng.next() * 60, 2, 0xf3dcae, 0.6),
          );
          loop(d, {
            x: d.x + 200,
            alpha: 0,
            duration: 5000 + rng.next() * 3000,
            delay: rng.next() * 3000,
          });
        }
        break;
      case 'shore': {
        // Sunlight glittering on the sea, and gulls crossing the sky.
        for (let i = 0; i < 16; i++) {
          const s = add(
            this.scene.add.star(rng.next() * W, gy - 66 - rng.next() * 44, 4, 1, 4, 0xffffff, 0.85),
          );
          loop(s, {
            alpha: 0,
            duration: 700 + rng.next() * 900,
            yoyo: true,
            delay: rng.next() * 1000,
          });
        }
        for (let i = 0; i < (hasBirds(this.passage) ? 4 : 0); i++) {
          const b = add(this.scene.add.container(rng.next() * W, 70 + rng.next() * gy * 0.3));
          const left = this.scene.add.rectangle(-5, 0, 10, 2.5, 0x34588a, 0.85).setAngle(22);
          const right = this.scene.add.rectangle(5, 0, 10, 2.5, 0x34588a, 0.85).setAngle(-22);
          b.add([left, right]);
          loop(left, { angle: -18, duration: 320 + i * 30, yoyo: true, ease: 'Sine.inOut' });
          loop(right, { angle: 18, duration: 320 + i * 30, yoyo: true, ease: 'Sine.inOut' });
          loop(b, {
            x: b.x + (i % 2 ? -1 : 1) * W * 0.35,
            y: b.y - 30 + rng.next() * 60,
            duration: 14000 + rng.next() * 8000,
            yoyo: true,
            ease: 'Sine.inOut',
          });
        }
        break;
      }
      case 'grove':
        // Fireflies in the shade, and leaves drifting down from the tree.
        for (let i = 0; i < 16; i++) {
          const fly = add(
            this.scene.add.circle(
              rng.next() * W,
              gy - 20 - rng.next() * 190,
              2 + rng.next() * 1.5,
              0xfff2a0,
              0.9,
            ),
          );
          loop(fly, {
            x: fly.x + 40 - rng.next() * 80,
            y: fly.y - 20 + rng.next() * 40,
            alpha: 0.05,
            duration: 1600 + rng.next() * 2200,
            yoyo: true,
            ease: 'Sine.inOut',
            delay: rng.next() * 2000,
          });
        }
        for (let i = 0; i < 7; i++) {
          const leaf = add(
            this.scene.add.ellipse(
              W * (0.58 + rng.next() * 0.36),
              gy - 300 + rng.next() * 60,
              9,
              5,
              i % 2 ? 0xd8a03a : 0x6cb25a,
              0.95,
            ),
          );
          loop(leaf, {
            x: leaf.x - 60 - rng.next() * 60,
            y: gy - 8,
            angle: 300,
            alpha: 0.2,
            duration: 5200 + rng.next() * 3000,
            delay: rng.next() * 5000,
          });
        }
        break;
      case 'fields':
        // Chaff and dust lifting off the furrows in the evening wind.
        for (let i = 0; i < 16; i++) {
          const d = add(
            this.scene.add.circle(
              rng.next() * W,
              gy - rng.next() * 140,
              1.5 + rng.next() * 2,
              i % 3 ? 0xe6cc68 : 0xb0745a,
              0.5,
            ),
          );
          loop(d, {
            x: d.x + 260,
            y: d.y - 24,
            alpha: 0,
            duration: 4500 + rng.next() * 3000,
            delay: rng.next() * 3000,
          });
        }
        break;
      case 'shipyard': {
        // A rising wind carries sawdust across the yard; far-off lightning warns of what is coming.
        for (let i = 0; i < 20; i++) {
          const d = add(
            this.scene.add.circle(
              rng.next() * W,
              gy - rng.next() * 170,
              1.5 + rng.next() * 2,
              i % 3 ? 0xecd09a : 0x8a7a52,
              0.55,
            ),
          );
          loop(d, {
            x: d.x - 340,
            y: d.y + 26,
            alpha: 0,
            duration: 3000 + rng.next() * 2600,
            delay: rng.next() * 3000,
          });
        }
        if (!this.freeze) {
          const flicker = () => {
            this.flash.setFillStyle(0xdfe8ff, 0.16);
            this.scene.tweens.add({ targets: this.flash, fillAlpha: 0, duration: 500 });
            this.fxTimers.push(this.scene.time.delayedCall(6000 + rng.next() * 6000, flicker));
          };
          this.fxTimers.push(this.scene.time.delayedCall(4000, flicker));
        }
        break;
      }
      case 'wilds':
        // Birds wheeling over the young earth, and butterflies in the long grass.
        this.birds(add, loop, rng, 0x2e4e78, 5);
        for (let i = 0; i < 6; i++) {
          const colors = [0xffffff, 0xffd84a, 0xc49bff];
          const b = add(this.scene.add.container(rng.next() * W, gy - 10 - rng.next() * 60));
          const wing = this.scene.add.ellipse(0, 0, 8, 11, colors[i % 3]!, 0.9);
          const wing2 = this.scene.add.ellipse(5, 0, 8, 11, colors[i % 3]!, 0.9);
          b.add([wing, wing2]);
          loop([wing, wing2], { scaleX: 0.2, duration: 150, yoyo: true });
          loop(b, {
            x: b.x + 140 - rng.next() * 280,
            y: b.y - 30,
            duration: 4000 + rng.next() * 3000,
            yoyo: true,
            ease: 'Sine.inOut',
          });
        }
        break;
      case 'sodom':
        // Sparks lifting from the lamps and torches as night falls.
        for (let i = 0; i < 14; i++) {
          const d = add(
            this.scene.add.circle(
              rng.next() * W,
              gy - rng.next() * 120,
              1.5 + rng.next() * 1.5,
              i % 2 ? 0xffd278 : 0xf08a3a,
              0.8,
            ),
          );
          loop(d, {
            y: d.y - 70,
            x: d.x + 20 - rng.next() * 40,
            alpha: 0,
            duration: 2600 + rng.next() * 2400,
            delay: rng.next() * 3000,
          });
        }
        break;
      case 'plain':
        // Morning mist lifting off the plain, and birds heading for the hills.
        for (let i = 0; i < 5; i++) {
          const m = add(
            this.scene.add.ellipse(
              rng.next() * W,
              gy - 10 - rng.next() * 40,
              420,
              46,
              0xf6dcc8,
              0.12,
            ),
          );
          loop(m, {
            x: m.x + 180,
            alpha: 0.03,
            duration: 10000 + rng.next() * 6000,
            yoyo: true,
            ease: 'Sine.inOut',
          });
        }
        this.birds(add, loop, rng, 0x4a3e5e, 3);
        break;
      case 'canaan':
      case 'goshen':
      case 'jordan':
      case 'cana':
      case 'temple':
      case 'well':
      case 'galilee':
      case 'jerusalem':
      case 'sheepfold':
      case 'bethany':
      case 'vineyard':
      case 'garden-tomb':
        // Birds over the hill country, over Goshen's fields at evening, or over John's land.
        this.birds(add, loop, rng, 0x3a4e72, 4);
        break;
      case 'dothan':
      case 'caravan':
      case 'granary':
        // Dust and chaff blowing across dry ground.
        for (let i = 0; i < 16; i++) {
          const d = add(
            this.scene.add.circle(
              rng.next() * W,
              gy - rng.next() * 140,
              1.5 + rng.next() * 2,
              this.key === 'granary' && i % 2 ? 0xe8c860 : 0xd8b07a,
              0.5,
            ),
          );
          loop(d, {
            x: d.x - 280,
            y: d.y + 18,
            alpha: 0,
            duration: 4200 + rng.next() * 3000,
            delay: rng.next() * 3000,
          });
        }
        break;
      case 'estate':
      case 'nile':
        // Sunlight glinting on the river, and birds overhead.
        for (let i = 0; i < (this.key === 'nile' ? 12 : 0); i++) {
          const s = add(
            this.scene.add.star(rng.next() * W, gy - 70 - rng.next() * 60, 4, 1, 4, 0xffffff, 0.85),
          );
          loop(s, {
            alpha: 0,
            duration: 700 + rng.next() * 900,
            yoyo: true,
            delay: rng.next() * 1000,
          });
        }
        this.birds(add, loop, rng, 0x3a4a5e, 3);
        break;
      case 'cave':
        // Water dripping from the stalactites, and specks of crystal light drifting up.
        for (let i = 0; i < 7; i++) {
          const d = add(
            this.scene.add.rectangle(rng.next() * W, 70 + rng.next() * 70, 3, 7, 0x8fe8dc, 0.8),
          );
          loop(d, {
            y: gy - 4,
            alpha: 0.2,
            duration: 900 + rng.next() * 500,
            ease: 'Quad.in',
            delay: rng.next() * 4000,
            repeatDelay: 1500 + rng.next() * 3500,
          });
        }
        for (let i = 0; i < 16; i++) {
          const m = add(
            this.scene.add.circle(
              rng.next() * W,
              gy - 20 - rng.next() * 240,
              1.5 + rng.next() * 1.5,
              i % 3 ? 0x6cd8cc : 0xb488e4,
              0.7,
            ),
          );
          loop(m, {
            x: m.x + 20 - rng.next() * 40,
            y: m.y - 50,
            alpha: 0.05,
            duration: 2500 + rng.next() * 3000,
            yoyo: true,
            ease: 'Sine.inOut',
            delay: rng.next() * 2000,
          });
        }
        break;
      case 'lake-storm':
        // Spray torn off the waves by the wind.
        for (let i = 0; i < 22; i++) {
          const d = add(
            this.scene.add.circle(
              rng.next() * W,
              gy - rng.next() * 90,
              1.5 + rng.next() * 1.5,
              0xa8c4d0,
              0.6,
            ),
          );
          loop(d, {
            x: d.x - 260,
            y: d.y - 30,
            alpha: 0,
            duration: 1300 + rng.next() * 1200,
            delay: rng.next() * 1800,
          });
        }
        break;
      case 'prison':
      case 'palace':
      case 'upper-room':
      case 'courtyard':
        // Dust motes drifting in the light (the prison), or specks in the glow of a fire or lamps.
        for (let i = 0; i < 18; i++) {
          const m = add(
            this.scene.add.circle(
              this.key === 'prison' ? W * (0.6 + rng.next() * 0.25) : rng.next() * W,
              gy - 40 - rng.next() * 260,
              1.5 + rng.next(),
              this.key === 'prison' ? 0xe8e0c8 : 0xf8c060,
              0.6,
            ),
          );
          loop(m, {
            x: m.x + 30 - rng.next() * 60,
            y: m.y - 40,
            alpha: 0.05,
            duration: 3000 + rng.next() * 3000,
            yoyo: true,
            ease: 'Sine.inOut',
            delay: rng.next() * 2000,
          });
        }
        break;
      case 'brimstone': {
        // Burning sulfur raining down, embers rising, the sky flaring red.
        for (let i = 0; i < 22; i++) {
          const x = rng.next() * (W + 300);
          const y = -40 - rng.next() * gy;
          const f = add(
            this.scene.add
              .line(0, 0, x, y, x + 14, y - 40, i % 3 ? 0xf8a83a : 0xfff0a0, 0.85)
              .setOrigin(0, 0)
              .setLineWidth(2.5),
          );
          loop(f, {
            x: -gy * 0.35,
            y: gy + 80,
            duration: 1400 + rng.next() * 900,
            delay: rng.next() * 2000,
          });
        }
        for (let i = 0; i < 18; i++) {
          const e = add(
            this.scene.add.circle(
              rng.next() * W,
              gy + rng.next() * 40,
              1.5 + rng.next() * 1.5,
              0xf07828,
              0.9,
            ),
          );
          loop(e, {
            y: e.y - 140 - rng.next() * 80,
            x: e.x - 30,
            alpha: 0,
            duration: 2400 + rng.next() * 2000,
            delay: rng.next() * 2500,
          });
        }
        if (!this.freeze) {
          const flare = () => {
            this.flash.setFillStyle(0xff7a30, 0.14);
            this.scene.tweens.add({ targets: this.flash, fillAlpha: 0, duration: 700 });
            this.fxTimers.push(this.scene.time.delayedCall(3000 + rng.next() * 4000, flare));
          };
          this.fxTimers.push(this.scene.time.delayedCall(1500, flare));
        }
        break;
      }
    }
  }

  /** A few birds flapping slowly across the sky. */
  private birds(
    add: <O extends Phaser.GameObjects.GameObject>(o: O) => O,
    loop: (targets: object, props: Record<string, unknown>) => void,
    rng: Rng,
    color: number,
    n: number,
  ): void {
    if (!hasBirds(this.passage)) return;
    const { W, groundY: gy } = this;
    for (let i = 0; i < n; i++) {
      const b = add(this.scene.add.container(rng.next() * W, 70 + rng.next() * gy * 0.35));
      const left = this.scene.add.rectangle(-5, 0, 10, 2.5, color, 0.85).setAngle(22);
      const right = this.scene.add.rectangle(5, 0, 10, 2.5, color, 0.85).setAngle(-22);
      b.add([left, right]);
      loop(left, { angle: -18, duration: 320 + i * 30, yoyo: true, ease: 'Sine.inOut' });
      loop(right, { angle: 18, duration: 320 + i * 30, yoyo: true, ease: 'Sine.inOut' });
      loop(b, {
        x: b.x + (i % 2 ? -1 : 1) * W * 0.35,
        y: b.y - 30 + rng.next() * 60,
        duration: 14000 + rng.next() * 8000,
        yoyo: true,
        ease: 'Sine.inOut',
      });
    }
  }
}
