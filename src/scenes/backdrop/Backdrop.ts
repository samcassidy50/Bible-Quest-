import Phaser from 'phaser';
import type { Setting } from '../../core/content/schema';
import { createRng, type Rng } from '../../core/rng';
import { updateTestState } from '../../services/testHooks';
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

type G = Phaser.GameObjects.Graphics;
export type Weather = 'storm' | 'clearing';

/** Sky colours (top, middle, horizon) behind a passage whose picture is missing or still loading. */
const SKIES: Record<string, [number, number, number]> = {
  deep: [0x04050c, 0x0b1a26, 0x1d3c47],
  light: [0x1d2b5a, 0x7a5a8e, 0xffc56b],
  garden: [0x4f9fe0, 0x8cc8ef, 0xd9f2fb],
  wilderness: [0x3b2a3a, 0x8a4a3a, 0xe0944e],
  'flood-storm': [0x151a24, 0x2a3240, 0x4c5868],
  'flood-clearing': [0x5f86b4, 0x9db8d4, 0xf6dcae],
  babel: [0x3f74b8, 0x8fb4d8, 0xf8dca2],
  shore: [0x2f78c8, 0x8fc8ec, 0xf0f8ec],
  grove: [0x27356e, 0x8494c4, 0xfbe0a8],
  fields: [0x1c1830, 0x6a4660, 0xf8d888],
  shipyard: [0x1a202e, 0x5a6676, 0xf6e6ae],
  wilds: [0x3576c4, 0x8ebee6, 0xf6f0cc],
  sodom: [0x0e0c22, 0x603054, 0xf0ac68],
  plain: [0x3a4a7a, 0x967c9a, 0xfce2aa],
  brimstone: [0x140a0e, 0x702416, 0xf49a40],
  canaan: [0x4a7cc0, 0xa2c0d6, 0xf6e6b4],
  dothan: [0x3e78c4, 0xa0c6de, 0xf8dc9c],
  caravan: [0x2a2a5a, 0x8a5872, 0xf8d07a],
  estate: [0x2e70c8, 0x8cbce2, 0xf2e6b8],
  prison: [0x14121a, 0x302a30, 0x5a4e48],
  nile: [0x4a86c8, 0xa6c8d8, 0xf8e2a4],
  palace: [0x0e1a3a, 0xac865a, 0xe2c290],
  granary: [0x5a7ab0, 0xbab8b4, 0xf8d07a],
  goshen: [0x3a5a96, 0x9c9ca4, 0xf8d080],
  jordan: [0x3f7cc4, 0x8cbadc, 0xf2e6be],
  cana: [0x3f7cc4, 0x8cbadc, 0xf2e6be],
  temple: [0x3f7cc4, 0x8cbadc, 0xf2e6be],
  well: [0x3f7cc4, 0x8cbadc, 0xf2e6be],
  galilee: [0x3f7cc4, 0x8cbadc, 0xf2e6be],
  'lake-storm': [0x080a1c, 0x1d2648, 0x485874],
  jerusalem: [0x3f7cc4, 0x8cbadc, 0xf2e6be],
  sheepfold: [0x46508e, 0xbc9ca4, 0xfce0a0],
  bethany: [0x3f7cc4, 0x8cbadc, 0xf2e6be],
  'upper-room': [0x241810, 0x4e3726, 0x9a7654],
  vineyard: [0x3f7cc4, 0x8cbadc, 0xf2e6be],
  gethsemane: [0x080a1c, 0x1d2648, 0x485874],
  courtyard: [0x080a1c, 0x1d2648, 0x485874],
  golgotha: [0x17131f, 0x4e3a42, 0xc49a70],
  'garden-tomb': [0x3a4a8a, 0xd0a4a8, 0xfff2c8],
  cave: [0x06050b, 0x151226, 0x2e2547],
};

/**
 * Environment behind the reading and the battle (docs/DESIGN.md §2.1): the smooth picture of
 * `passage` (./sceneArt), in parallax (its sky hangs back, its land drifts and its ground runs
 * past), with small living effects drawn in code on top. The effects follow `setting` and
 * `weather`. Until the picture is loaded there is only a plain sky.
 */
export class Backdrop {
  private readonly key: string;
  private readonly sky: G;
  private readonly fx: Phaser.GameObjects.Container;
  private readonly flash: Phaser.GameObjects.Rectangle;
  private fxTimers: Phaser.Time.TimerEvent[] = [];
  /** The effects' looping tweens: Phaser would keep them running after their objects are gone. */
  private fxTweens: Phaser.Tweens.Tween[] = [];
  /** The layers of the passage's smooth picture (none while it is not loaded). */
  private readonly picture: { layer: SceneLayer; tile: Phaser.GameObjects.TileSprite }[];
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
    this.sky = scene.add.graphics().setDepth(-30);
    this.fx = scene.add.container(0, 0).setDepth(-24);
    this.flash = scene.add.rectangle(0, 0, 10, 10, 0xffffff, 0).setOrigin(0).setDepth(-23);
    this.picture = layers.map((layer) => ({
      layer,
      tile: scene.add
        .tileSprite(0, 0, 10, 10, sceneKey(passage!, layer))
        .setOrigin(0)
        .setDepth(SCENE_LAYERS[layer].depth),
    }));
  }

  /** Re-lays out every layer for the current screen size and ground line. */
  layout(W: number, H: number, groundY: number): void {
    this.W = W;
    this.H = H;
    this.groundY = groundY;
    if (this.picture.length) this.placePicture();
    else this.drawSky();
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
    for (const { layer, tile } of this.picture) {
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
    for (const { layer, tile } of this.picture)
      tile.tilePositionX = (start + this.ran * SCENE_LAYERS[layer].speed) / tile.tileScaleX;
  }

  /** Parallax: the ground moves fastest, distant layers slowest. */
  scroll(dt: number): void {
    this.ran += dt;
    this.slidePicture();
  }

  destroy(): void {
    this.stopFx();
    for (const o of [this.sky, this.fx, this.flash, ...this.picture.map((p) => p.tile)])
      o.destroy();
  }

  /** A plain sky over a dark ground. */
  private drawSky(): void {
    const { W, H, groundY: gy } = this;
    const [top, middle, horizon] = SKIES[this.key]!;
    const g = this.sky.clear();
    g.fillGradientStyle(top, top, middle, middle, 1).fillRect(0, 0, W, gy * 0.55);
    g.fillGradientStyle(middle, middle, horizon, horizon, 1).fillRect(0, gy * 0.55, W, gy * 0.45);
    g.fillStyle(top, 1).fillRect(0, gy, W, H - gy);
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
        break;
      }
      case 'light': {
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
