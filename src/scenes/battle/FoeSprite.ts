import Phaser from 'phaser';
import type { FoeSpriteId } from '../../core/content/schema';
import slimeBlueUrl from '../../assets/foes/slime-blue.png';
import slimeLavaUrl from '../../assets/foes/slime-lava.png';
import thornPlantUrl from '../../assets/foes/thorn-plant.png';
import fireSpiritUrl from '../../assets/foes/fire-spirit.png';
import shadowWolfUrl from '../../assets/foes/shadow-wolf.png';
import minotaurUrl from '../../assets/foes/minotaur.png';
import rockRhinoUrl from '../../assets/foes/rock-rhino.png';
import stoneGolemUrl from '../../assets/foes/stone-golem.png';
import hisslingUrl from '../../assets/foes/hissling.png';
import serpentUrl from '../../assets/foes/serpent.png';
import viperUrl from '../../assets/foes/viper.png';
import gustUrl from '../../assets/foes/gust.png';
import stormCloudUrl from '../../assets/foes/storm-cloud.png';
import thunderCloudUrl from '../../assets/foes/thunder-cloud.png';
import waveUrl from '../../assets/foes/wave.png';
import floodSurgeUrl from '../../assets/foes/flood-surge.png';
import delugeUrl from '../../assets/foes/deluge.png';
import squallUrl from '../../assets/foes/squall.png';
import tempestUrl from '../../assets/foes/tempest.png';
import whirlwindUrl from '../../assets/foes/whirlwind.png';
import grainScarabUrl from '../../assets/foes/grain-scarab.png';
import duskHoundUrl from '../../assets/foes/dusk-hound.png';
import nightBatUrl from '../../assets/foes/night-bat.png';
import spikedSlimeUrl from '../../assets/foes/spiked-slime.png';
import windWispUrl from '../../assets/foes/wind-wisp.png';
import flameWispUrl from '../../assets/foes/flame-wisp.png';
import tideWispUrl from '../../assets/foes/tide-wisp.png';
import stormWispUrl from '../../assets/foes/storm-wisp.png';
import leafWispUrl from '../../assets/foes/leaf-wisp.png';
import shadeWispUrl from '../../assets/foes/shade-wisp.png';
import surfWispUrl from '../../assets/foes/surf-wisp.png';

export type FoeAnim = 'idle' | 'attack' | 'hurt' | 'death';
const ROWS: FoeAnim[] = ['idle', 'attack', 'hurt', 'death'];

/**
 * How a foe crosses the field. No sheet has a run row, so moving replays the idle frames
 * quickly with a bounce (`hop`: slimes, beasts, the plant) or a gentle bob (`glide`: spirits,
 * winds, waves and serpents that float or slither).
 */
export type FoeGait = 'hop' | 'glide';

/**
 * Foe sheets: third-party packs cut by scripts/art/process_foes.py, and original foes painted by
 * scripts/art/paint_foes.py (see art/README.md). One row per state, facing left; keep cells, columns and frame counts in sync with that
 * script's output.
 */
interface Sheet {
  url: string;
  /** Square cell size in native pixels. */
  cell: number;
  cols: number;
  frames: Record<FoeAnim, number>;
  /** Where the foe touches the ground inside a cell. */
  feet: { x: number; y: number };
  /** Height of the resting foe in native pixels, for placing the HP bar. */
  bodyHeight: number;
  /** Screen pixels per native pixel (the hero is 3). Bosses are a step bigger. */
  scale: number;
  /** Width of the ground shadow in native pixels. */
  shadow: number;
  /** How far the foe (weapon included) sticks out toward the hero, in native pixels from its feet. */
  front?: number;
  /** How it moves when approaching the hero (default: hop). */
  gait?: FoeGait;
  /** Attack frame on which the blow lands (default: about 60% through the attack row). */
  impact?: number;
  /** High-resolution art, drawn smooth rather than as chunky pixels: scaled with linear filtering. */
  smooth?: boolean;
}

/** The slimes are tiny, so they are shown at twice the hero's pixel size. */
const SLIME = { cell: 64, feet: { x: 33.5, y: 40 }, bodyHeight: 28, scale: 6, shadow: 26 };

/**
 * The 128px packs draw their feet flush with the bottom edge of the cell. Standing them one pixel
 * past that edge puts their soles on the same line as the hero's, instead of sunk into the
 * ground strip.
 */
const GROUNDED = 129;

/**
 * Original foes painted by scripts/art/paint_foes.py: every sheet has the same layout, with the
 * ground line eight pixels above the bottom of the cell.
 */
const PAINTED = {
  cell: 128,
  cols: 8,
  frames: { idle: 8, attack: 8, hurt: 4, death: 8 },
  feet: { x: 64, y: 120 },
  scale: 3,
};

const GLIDE = { gait: 'glide' as const };

const SHEETS: Record<FoeSpriteId, Sheet> = {
  'slime-blue': {
    ...SLIME,
    url: slimeBlueUrl,
    cols: 11,
    frames: { idle: 6, attack: 11, hurt: 5, death: 10 },
  },
  // The original slime redrawn at 4x resolution, frame by frame (scripts/art/comfy/upscale_sheet.py).
  'slime-lava': {
    ...SLIME,
    url: slimeLavaUrl,
    cell: 256,
    feet: { x: 134, y: 160 },
    bodyHeight: 112,
    scale: 1.5,
    smooth: true,
    shadow: 104,
    cols: 10,
    frames: { idle: 6, attack: 9, hurt: 5, death: 10 },
  },
  // Restyled at twice the resolution (scripts/art/comfy/restyle_sheet.py): 256px cells, so every
  // measure is double the original sheet's and the scale is halved.
  'thorn-plant': {
    url: thornPlantUrl,
    cell: 256,
    cols: 6,
    frames: { idle: 5, attack: 6, hurt: 3, death: 2 },
    feet: { x: 128, y: GROUNDED * 2 },
    bodyHeight: 116,
    scale: 1.5,
    smooth: true,
    shadow: 92,
  },
  'fire-spirit': {
    url: fireSpiritUrl,
    cell: 256, // restyled at twice the resolution (restyle_sheet.py), so measures are double
    cols: 14,
    frames: { idle: 6, attack: 14, hurt: 3, death: 5 },
    feet: { x: 128, y: 202 }, // it hovers just above the ground
    bodyHeight: 104,
    scale: 2,
    shadow: 44,
    gait: 'glide',
  },
  'shadow-wolf': {
    url: shadowWolfUrl,
    cell: 128,
    cols: 8,
    frames: { idle: 8, attack: 6, hurt: 2, death: 2 },
    feet: { x: 54, y: GROUNDED },
    bodyHeight: 60,
    scale: 3,
    shadow: 64,
  },
  minotaur: {
    url: minotaurUrl,
    cell: 128,
    cols: 10,
    frames: { idle: 10, attack: 5, hurt: 3, death: 5 },
    feet: { x: 70, y: GROUNDED },
    bodyHeight: 93,
    scale: 3,
    shadow: 54,
    front: 30,
  },
  hissling: { ...PAINTED, url: hisslingUrl, bodyHeight: 54, shadow: 52, front: 26 },
  serpent: { ...PAINTED, ...GLIDE, url: serpentUrl, bodyHeight: 90, shadow: 84, front: 46 },
  // AI-drafted restyle of the serpent (scripts/art/comfy/), drawn on the serpent's own poses, so
  // it shares the serpent's cell geometry.
  viper: { ...PAINTED, ...GLIDE, url: viperUrl, bodyHeight: 90, shadow: 84, front: 46 },
  gust: { ...PAINTED, ...GLIDE, url: gustUrl, bodyHeight: 60, shadow: 30 },
  'storm-cloud': {
    ...PAINTED,
    ...GLIDE,
    url: stormCloudUrl,
    bodyHeight: 92,
    shadow: 64,
    front: 36,
  },
  // AI-drafted restyle of the storm cloud (scripts/art/comfy/), drawn on its poses, so it shares
  // its cell geometry.
  'thunder-cloud': {
    ...PAINTED,
    ...GLIDE,
    url: thunderCloudUrl,
    bodyHeight: 92,
    shadow: 64,
    front: 36,
  },
  wave: { ...PAINTED, ...GLIDE, url: waveUrl, bodyHeight: 54, shadow: 60, front: 26 },
  'flood-surge': {
    ...PAINTED,
    ...GLIDE,
    url: floodSurgeUrl,
    bodyHeight: 78,
    shadow: 96,
    front: 46,
  },
  // AI-drafted restyle of the flood surge (scripts/art/comfy/), drawn on its poses, so it shares
  // its cell geometry.
  deluge: {
    ...PAINTED,
    ...GLIDE,
    url: delugeUrl,
    bodyHeight: 78,
    shadow: 96,
    front: 46,
  },
  squall: { ...PAINTED, ...GLIDE, url: squallUrl, bodyHeight: 54, shadow: 40, front: 24 },
  tempest: { ...PAINTED, ...GLIDE, url: tempestUrl, bodyHeight: 96, shadow: 40, front: 34 },
  // AI-drafted restyle of the tempest (scripts/art/comfy/), drawn on its poses, so it shares its
  // cell geometry.
  whirlwind: { ...PAINTED, ...GLIDE, url: whirlwindUrl, bodyHeight: 96, shadow: 40, front: 34 },
  // A brand-new AI-drafted creature (scripts/art/comfy/), not a restyle: one generated image
  // animated in code (build_from_scratch.py). It scuttles, so it keeps the default gait.
  'grain-scarab': { ...PAINTED, url: grainScarabUrl, bodyHeight: 59, shadow: 92, front: 50 },
  // A brand-new AI-drafted creature (scripts/art/comfy/), side-on, animated in code like the grain scarab.
  'rock-rhino': { ...PAINTED, url: rockRhinoUrl, bodyHeight: 70, shadow: 90, front: 50 },
  // A brand-new AI-drafted creature, side-on (drawn from a hand-made silhouette), animated in code.
  'stone-golem': { ...PAINTED, url: stoneGolemUrl, bodyHeight: 74, shadow: 64, front: 40 },
  'dusk-hound': {
    url: duskHoundUrl,
    cell: 32,
    cols: 12,
    frames: { idle: 6, attack: 11, hurt: 6, death: 12 },
    feet: { x: 16, y: 33 }, // its paws sit on the bottom edge of the cell
    bodyHeight: 23,
    scale: 7,
    shadow: 30,
    front: 14,
  },
  'night-bat': {
    url: nightBatUrl,
    cell: 64,
    cols: 11,
    frames: { idle: 4, attack: 7, hurt: 5, death: 11 },
    feet: { x: 32, y: 54 }, // it flies, so it hangs above the ground line
    bodyHeight: 19,
    scale: 8,
    shadow: 14,
    gait: 'glide',
  },
  'spiked-slime': {
    url: spikedSlimeUrl,
    cell: 64,
    cols: 6,
    frames: { idle: 4, attack: 4, hurt: 4, death: 6 },
    feet: { x: 30, y: 48 },
    bodyHeight: 18,
    scale: 8,
    shadow: 22,
  },
  // AI-drafted (art/foe-raw), cut by scripts/art/process_generated_foes.py into the painted layout;
  // it hovers, so its lowest wisp sits above the ground line.
  'wind-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: windWispUrl,
    feet: { x: 64, y: 112 },
    bodyHeight: 61,
    shadow: 34,
    front: 22,
  },
  'flame-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: flameWispUrl,
    frames: { idle: 8, attack: 8, hurt: 4, death: 6 },
    feet: { x: 64, y: 112 },
    bodyHeight: 62,
    shadow: 34,
    front: 24,
  },
  // Stands on its own puddle, so its feet are on the ground line.
  'tide-wisp': {
    ...PAINTED,
    url: tideWispUrl,
    frames: { idle: 8, attack: 5, hurt: 4, death: 6 },
    bodyHeight: 58,
    shadow: 34,
    front: 30,
  },
  // The blast is fully out on frame 4.
  'storm-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: stormWispUrl,
    feet: { x: 64, y: 112 },
    bodyHeight: 63,
    shadow: 36,
    front: 30,
    impact: 4,
  },
  // Hovering green spirit: its orb flies off on the last attack frame.
  'leaf-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: leafWispUrl,
    frames: { idle: 8, attack: 4, hurt: 4, death: 6 },
    feet: { x: 64, y: 112 },
    bodyHeight: 61,
    shadow: 34,
    front: 28,
    impact: 3,
  },
  'shade-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: shadeWispUrl,
    frames: { idle: 8, attack: 4, hurt: 4, death: 6 },
    feet: { x: 64, y: 112 },
    bodyHeight: 64,
    shadow: 34,
    front: 28,
    impact: 3,
  },
  // Stands on its splash; the blast is out from attack frame 4.
  'surf-wisp': {
    ...PAINTED,
    url: surfWispUrl,
    frames: { idle: 8, attack: 8, hurt: 4, death: 6 },
    bodyHeight: 56,
    shadow: 32,
    front: 30,
    impact: 4,
  },
};

const textureKey = (id: FoeSpriteId) => `foe-${id}`;

export function loadFoeSheets(load: Phaser.Loader.LoaderPlugin): void {
  for (const id of Object.keys(SHEETS) as FoeSpriteId[])
    load.spritesheet(textureKey(id), SHEETS[id].url, {
      frameWidth: SHEETS[id].cell,
      frameHeight: SHEETS[id].cell,
    });
}

export function useNearestFilterForFoes(textures: Phaser.Textures.TextureManager): void {
  for (const id of Object.keys(SHEETS) as FoeSpriteId[])
    if (textures.exists(textureKey(id)))
      textures
        .get(textureKey(id))
        .setFilter(
          SHEETS[id].smooth
            ? Phaser.Textures.FilterMode.LINEAR
            : Phaser.Textures.FilterMode.NEAREST,
        );
}

/**
 * A sprite foe with its feet at the origin. Frames are stepped by tweens rather than Phaser
 * animations so they follow the scene's time scale (`?fast=1`) like everything else in battle.
 */
export class FoeSprite extends Phaser.GameObjects.Container {
  /** States played so far, oldest first (for tests); `move` marks each walk across the field. */
  readonly history: (FoeAnim | 'move')[] = [];
  private readonly sprite: Phaser.GameObjects.Sprite;
  private readonly sheet: Sheet;
  private readonly pixelScale: number;
  private stepper?: Phaser.Tweens.Tween;
  private bounce?: Phaser.Tweens.Tween;
  private looping = false;
  private dead = false;

  constructor(scene: Phaser.Scene, id: FoeSpriteId, size: number) {
    super(scene, 0, 0);
    this.sheet = SHEETS[id];
    // Whole-number scale keeps the pixels even; bosses (size > 1) are a step bigger.
    this.pixelScale = Math.round(this.sheet.scale * Math.max(1, size));
    const shadow = scene.add.ellipse(
      0,
      0,
      this.sheet.shadow * this.pixelScale,
      this.sheet.shadow * 0.2 * this.pixelScale,
      0x000000,
      0.3,
    );
    this.sprite = scene.add
      .sprite(0, 0, textureKey(id), 0)
      .setOrigin(this.sheet.feet.x / this.sheet.cell, this.sheet.feet.y / this.sheet.cell)
      .setScale(this.pixelScale);
    this.add([shadow, this.sprite]);
  }

  /** Screen distance from the feet to the foe's leading edge. */
  get frontReach(): number {
    return (this.sheet.front ?? 0) * this.pixelScale;
  }

  get bodyHeight(): number {
    return this.sheet.bodyHeight * this.pixelScale;
  }

  /** Starts the idle loop (and returns to it after other states). */
  idle(): void {
    this.looping = true;
    if (!this.dead) this.run('idle', 110, true);
  }

  /**
   * Moves across the field: idle frames played quickly with a hop or bob, until `stop()`.
   * `dir` is the way it walks (-1 toward the hero on the left, 1 back); walking back it turns round.
   */
  move(dir: 1 | -1): void {
    if (this.dead) return;
    this.history.push('move');
    this.face(dir);
    this.run('idle', 55, true);
    this.bounce?.remove();
    const hop = (this.sheet.gait ?? 'hop') === 'hop';
    this.bounce = this.scene.tweens.add({
      targets: this.sprite,
      y: -(hop ? 7 : 3) * this.pixelScale,
      duration: hop ? 150 : 260,
      yoyo: true,
      repeat: -1,
      ease: hop ? 'Quad.out' : 'Sine.inOut',
    });
  }

  /** Ends a `move`: lands, faces the hero again and returns to idle. */
  stop(): void {
    this.bounce?.remove();
    this.bounce = undefined;
    this.sprite.y = 0;
    this.face(-1);
    if (this.dead) return;
    if (this.looping) this.idle();
    else this.show('idle', 0);
  }

  /** Frame of the attack row on which the blow lands. */
  get impactFrame(): number {
    return this.sheet.impact ?? Math.round(this.sheet.frames.attack * 0.6);
  }

  /** Default length of a state played once. */
  naturalMs(anim: Exclude<FoeAnim, 'idle'>): number {
    return Math.max(400, this.sheet.frames[anim] * 70);
  }

  /** Plays a state once over `ms` (default: a natural pace). Resolves when it ends. */
  play(anim: Exclude<FoeAnim, 'idle'>, ms?: number, onFrame?: (k: number) => void): Promise<void> {
    if (this.dead) return Promise.resolve();
    if (anim === 'death') this.dead = true;
    this.history.push(anim);
    return new Promise((resolve) => {
      this.run(anim, (ms ?? this.naturalMs(anim)) / this.sheet.frames[anim], false, onFrame, () => {
        if (!this.dead) {
          if (this.looping) this.idle();
          else this.show('idle', 0);
        }
        resolve();
      });
    });
  }

  /** Sheets face left; facing right mirrors the cell about the feet so the foe stays put. */
  private face(dir: 1 | -1): void {
    const flip = dir === 1;
    if (this.sprite.flipX === flip) return;
    const fx = this.sheet.feet.x / this.sheet.cell;
    this.sprite.setFlipX(flip).setOrigin(flip ? 1 - fx : fx, this.sprite.originY);
  }

  private show(anim: FoeAnim, k: number): void {
    this.sprite.setFrame(ROWS.indexOf(anim) * this.sheet.cols + k);
  }

  private run(
    anim: FoeAnim,
    frameMs: number,
    loop: boolean,
    onFrame?: (k: number) => void,
    done?: () => void,
  ): void {
    this.stepper?.remove();
    const n = this.sheet.frames[anim];
    let shown = 0;
    this.show(anim, 0);
    onFrame?.(0);
    this.stepper = this.scene.tweens.addCounter({
      from: 0,
      to: n,
      duration: n * frameMs,
      repeat: loop ? -1 : 0,
      onUpdate: (tween) => {
        const k = Math.min(n - 1, Math.floor(tween.getValue() ?? 0));
        if (k === shown) return;
        // A big time step can skip frames; report each one so no event is missed.
        for (let j = shown + 1; j <= k; j++) onFrame?.(j);
        shown = k;
        this.show(anim, k);
      },
      onRepeat: () => {
        shown = 0;
      },
      onComplete: () => done?.(),
    });
  }

  destroy(fromScene?: boolean): void {
    this.stepper?.remove();
    this.bounce?.remove();
    super.destroy(fromScene);
  }
}
