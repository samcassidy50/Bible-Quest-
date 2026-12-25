import Phaser from 'phaser';
import type { FoeSpriteId } from '../../core/content/schema';
import { RIG_FOE_IDS, rigFoe, type RigFoeId } from '../../core/content/rigFoe';
import slimeBlueUrl from '../../assets/foes/slime-blue-smooth.png';
import slimeLavaUrl from '../../assets/foes/slime-lava-smooth.png';
import thornPlantUrl from '../../assets/foes/thorn-plant-smooth.png';
import fireSpiritUrl from '../../assets/foes/fire-spirit-smooth.png';
import rockRhinoUrl from '../../assets/foes/rock-rhino-smooth.png';
import stoneGolemUrl from '../../assets/foes/stone-golem.png';
import hisslingUrl from '../../assets/foes/hissling-smooth.png';
import viperUrl from '../../assets/foes/viper-smooth.png';
import gustUrl from '../../assets/foes/gust-smooth.png';
import thunderCloudUrl from '../../assets/foes/thunder-cloud-smooth.png';
import famineCowUrl from '../../assets/foes/famine-cow-smooth.png';
import waveUrl from '../../assets/foes/wave-smooth.png';
import delugeUrl from '../../assets/foes/deluge-smooth.png';
import squallUrl from '../../assets/foes/squall-smooth.png';
import whirlwindUrl from '../../assets/foes/whirlwind-smooth.png';
import grainScarabUrl from '../../assets/foes/grain-scarab-smooth.png';
import grabsackUrl from '../../assets/foes/grabsack-smooth.png';
import peckingCrowUrl from '../../assets/foes/pecking-crow-smooth.png';
import emptyBasketUrl from '../../assets/foes/empty-basket-smooth.png';
import chainSnarlUrl from '../../assets/foes/chain-snarl.png';
import windWispUrl from '../../assets/foes/wind-wisp-smooth.png';
import flameWispUrl from '../../assets/foes/flame-wisp-smooth.png';
import stormWispUrl from '../../assets/foes/storm-wisp-smooth.png';
import leafWispUrl from '../../assets/foes/leaf-wisp-smooth.png';
import shadeWispUrl from '../../assets/foes/shade-wisp-smooth.png';
import surfWispUrl from '../../assets/foes/surf-wisp-smooth.png';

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
  /**
   * How far its blow lands in front of its feet, in native pixels, for a foe that strikes from a
   * distance (default: it walks right up, by `front`).
   */
  reach?: number;
  /**
   * Set for a foe that flies up and fires a beam instead of walking up: where the beam leaves it,
   * in native pixels from its feet, and which attack frames loop in each of its three poses
   * (crouch, rising, casting), as [first frame, count].
   */
  beam?: { x: number; y: number; poses: [number, number][] };
  /**
   * Set for a foe that lowers its head and charges: it runs at the hero from its own spot instead
   * of walking up first. Attack frames: 1 head dipping, 2 head down, 3 and 4 the gallop, 5 the
   * blow, 6 the horn tossed up.
   */
  charge?: boolean;
  /** How it moves when approaching the hero (default: hop). */
  gait?: FoeGait;
  /** Attack frame on which the blow lands (default: about 60% through the attack row). */
  impact?: number;
  /** How long its attack takes, in ms (default: 70 per frame, at least 400). */
  attackMs?: number;
  /** High-resolution art, drawn smooth rather than as chunky pixels: scaled with linear filtering. */
  smooth?: boolean;
  /**
   * Sheet pixels per painted pixel (default 1). `scale` is then the painted foes' own scale, so a
   * finer sheet steps through the same sizes on screen as the pixel art it replaces.
   */
  detail?: number;
}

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

/**
 * AI-drafted smooth redraws (scripts/art/comfy/smooth_redraw.py): the painted layout at two sheet
 * pixels per painted one, in a square window that may be wider than the painted 128px. Every number
 * passed in is in painted pixels.
 */
function smooth(
  url: string,
  window: number,
  feet: [number, number],
  m: {
    bodyHeight: number;
    shadow: number;
    front?: number;
    reach?: number;
    impact?: number;
    attackMs?: number;
  },
): Sheet {
  return {
    ...PAINTED,
    url,
    cell: window * 2,
    feet: { x: feet[0] * 2, y: feet[1] * 2 },
    detail: 2,
    smooth: true,
    bodyHeight: m.bodyHeight * 2,
    shadow: m.shadow * 2,
    front: (m.front ?? 0) * 2,
    reach: m.reach === undefined ? undefined : m.reach * 2,
    impact: m.impact,
    attackMs: m.attackMs,
  };
}

const HAND_SHEETS: Record<Exclude<FoeSpriteId, RigFoeId>, Sheet> = {
  // The third-party slimes, plant and flame, redrawn smooth from their pack sheets' poses.
  'slime-blue': smooth(slimeBlueUrl, 144, [72, 120], {
    bodyHeight: 56,
    shadow: 52,
    impact: 5,
    attackMs: 770,
  }),
  'slime-lava': smooth(slimeLavaUrl, 152, [76, 121], {
    bodyHeight: 56,
    shadow: 52,
    impact: 5,
    attackMs: 630,
  }),
  'thorn-plant': smooth(thornPlantUrl, 136, [68, 128], {
    bodyHeight: 58,
    shadow: 46,
    impact: 5,
    attackMs: 420,
  }),
  'fire-spirit': {
    // it hovers just above the ground
    ...smooth(fireSpiritUrl, 136, [68, 128], {
      bodyHeight: 69,
      shadow: 29,
      impact: 5,
      attackMs: 980,
    }),
    ...GLIDE,
  },
  hissling: smooth(hisslingUrl, 128, [64, 120], { bodyHeight: 54, shadow: 52, front: 26 }),
  viper: {
    ...smooth(viperUrl, 136, [68, 128], { bodyHeight: 90, shadow: 84, front: 46 }),
    ...GLIDE,
  },
  // Its cells are wide for the blast of wind, which lands well ahead of the body.
  gust: {
    ...smooth(gustUrl, 184, [92, 148], { bodyHeight: 60, shadow: 30 }),
    ...GLIDE,
    reach: 155,
  },
  // AI-drafted thunder cloud, drawn on the old storm cloud's poses: its idle and attack frames
  // redrawn smooth by Qwen-Image-Edit (scripts/art/comfy/gen_qwen_edit.py + build_smooth_foe.py),
  // at twice the painted foes' resolution, so every native size here is doubled.
  'thunder-cloud': {
    ...PAINTED,
    ...GLIDE,
    url: thunderCloudUrl,
    cell: 256,
    feet: { x: 128, y: 240 },
    scale: 1.5,
    smooth: true,
    bodyHeight: 184,
    shadow: 128,
    front: 72,
  },
  wave: { ...smooth(waveUrl, 128, [64, 120], { bodyHeight: 54, shadow: 60, front: 26 }), ...GLIDE },
  deluge: {
    ...smooth(delugeUrl, 136, [68, 128], { bodyHeight: 78, shadow: 96, front: 46 }),
    ...GLIDE,
  },
  // AI-drafted smooth squall: one body redrawn by Qwen-Image-Edit and animated in code
  // (scripts/art/comfy/build_smooth_squall.py), at twice the painted foes' resolution, so every
  // native size here is doubled.
  squall: {
    ...PAINTED,
    ...GLIDE,
    url: squallUrl,
    cell: 256,
    feet: { x: 128, y: 240 },
    scale: 1.5,
    smooth: true,
    bodyHeight: 108,
    shadow: 80,
    front: 48,
  },
  whirlwind: {
    ...smooth(whirlwindUrl, 136, [68, 128], { bodyHeight: 96, shadow: 40, front: 34 }),
    ...GLIDE,
  },
  'grain-scarab': {
    ...smooth(grainScarabUrl, 136, [68, 128], {
      bodyHeight: 59,
      shadow: 92,
      front: 50,
      reach: 66,
    }),
    charge: true,
  },
  // Greed: a coin pouch that hops (no feet) and grabs with a stretchy arm, so it stops a way off.
  grabsack: smooth(grabsackUrl, 136, [68, 127], { bodyHeight: 45, shadow: 40, front: 32 }),
  // The crow glides in and pecks on attack frame 4; the basket hops and snaps its lid on frame 4.
  'pecking-crow': {
    ...smooth(peckingCrowUrl, 136, [68, 126], {
      bodyHeight: 80,
      shadow: 56,
      front: 49,
      impact: 4,
    }),
    ...GLIDE,
  },
  'empty-basket': smooth(emptyBasketUrl, 136, [68, 126], {
    bodyHeight: 45,
    shadow: 54,
    front: 50,
    impact: 4,
  }),
  // AI-drafted smooth padlock on a heap of chain: its parts redrawn by Qwen-Image-Edit and posed in
  // code (scripts/art/comfy/build_smooth_snarl.py), 1.5 sheet pixels per
  // painted one (drawn at 2x, it is as big as a painted foe at 3x). Its whip needs a bigger cell,
  // and lands on frame 4 far in front of it.
  'chain-snarl': {
    ...PAINTED,
    ...GLIDE,
    url: chainSnarlUrl,
    cell: 288,
    feet: { x: 180, y: 276 },
    scale: 2,
    smooth: true,
    bodyHeight: 141,
    shadow: 123,
    front: 75,
    reach: 159,
    impact: 4,
  },
  'rock-rhino': {
    ...smooth(rockRhinoUrl, 136, [68, 128], {
      bodyHeight: 70,
      shadow: 90,
      front: 50,
      reach: 66,
    }),
    charge: true,
  },
  // A brand-new AI-drafted creature, side-on (drawn from a hand-made silhouette), animated in code.
  'stone-golem': { ...PAINTED, url: stoneGolemUrl, bodyHeight: 74, shadow: 64, front: 40 },
  // AI-drafted (art/foe-raw), cut by scripts/art/process_generated_foes.py into the painted layout;
  // it hovers, so its lowest wisp sits above the ground line.
  // AI-drafted smooth wind wisp (redrawn by Qwen-Image-Edit, built by build_smooth_wisp.py).
  'wind-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: windWispUrl,
    cell: 320,
    feet: { x: 160, y: 288 },
    detail: 4,
    smooth: true,
    bodyHeight: 244,
    shadow: 136,
    front: 88,
  },
  // AI-drafted smooth flame wisp (redrawn by Qwen-Image-Edit, built by build_smooth_wisp.py). It
  // flies up and fires a beam from its hands.
  'flame-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: flameWispUrl,
    cell: 320,
    frames: { idle: 8, attack: 8, hurt: 4, death: 6 },
    feet: { x: 160, y: 288 },
    detail: 4,
    smooth: true,
    bodyHeight: 248,
    shadow: 136,
    front: 96,
    impact: 4,
    beam: {
      x: -92,
      y: -98,
      poses: [
        [0, 1],
        [1, 3],
        [4, 4],
      ],
    },
  },
  // AI-drafted smooth storm wisp (Qwen-Image-Edit, built by build_smooth_wisp.py); its lightning
  // flickers while it stands. The blast is fully out on frame 4.
  'storm-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: stormWispUrl,
    cell: 320,
    frames: { idle: 8, attack: 8, hurt: 4, death: 6 },
    feet: { x: 160, y: 288 },
    detail: 4,
    smooth: true,
    bodyHeight: 252,
    shadow: 144,
    front: 120,
    impact: 4,
  },
  // AI-drafted smooth leaf wisp (Qwen-Image-Edit, built by build_smooth_wisp.py). It gathers an
  // orb and shoots it from its hand: the shot leaves on attack frame 3 and arrives on frame 4.
  'leaf-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: leafWispUrl,
    cell: 440,
    frames: { idle: 8, attack: 5, hurt: 4, death: 6 },
    feet: { x: 280, y: 408 },
    detail: 4,
    smooth: true,
    bodyHeight: 244,
    shadow: 136,
    front: 112,
    reach: 240,
    impact: 4,
    attackMs: 750,
  },
  // AI-drafted smooth shade wisp: redrawn by Qwen-Image-Edit from its original sheet, the idle swayed
  // in code (scripts/art/comfy/build_smooth_wisp.py), four sheet pixels per painted one. It throws its
  // orb from a distance: released on attack frame 3, it reaches the hero on frame 4 and bursts.
  'shade-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: shadeWispUrl,
    cell: 400,
    frames: { idle: 8, attack: 7, hurt: 4, death: 6 },
    feet: { x: 240, y: 368 },
    detail: 4,
    smooth: true,
    bodyHeight: 256,
    shadow: 136,
    front: 112,
    reach: 235,
    impact: 4,
    attackMs: 850,
  },
  // AI-drafted smooth surf wisp (Qwen-Image-Edit, built by build_smooth_wisp.py). It stands on its
  // splash; the ball leaves it on attack frame 6, where the hit lands, so it stops short of the hero.
  'surf-wisp': {
    ...PAINTED,
    url: surfWispUrl,
    cell: 420,
    frames: { idle: 8, attack: 8, hurt: 4, death: 6 },
    feet: { x: 260, y: 388 },
    detail: 4,
    smooth: true,
    bodyHeight: 224,
    shadow: 128,
    front: 120,
    reach: 230,
    impact: 5,
    attackMs: 1000,
  },
};

const SHEETS = HAND_SHEETS as Record<FoeSpriteId, Sheet>;

/**
 * Rig foes (scripts/art/foe_rig/build.py): every sheet has the painted layout, and their numbers
 * come from the generated registry, so a new one needs no edit here. Bake-off variants (the
 * other finisher's sheet) live in assets/foes/variants/<id>@<finisher>.png.
 */
const RIG_URLS = import.meta.glob<string>('../../assets/foes/*.png', {
  eager: true,
  import: 'default',
});
const VARIANT_URLS = import.meta.glob<string>('../../assets/foes/variants/*.png', {
  eager: true,
  import: 'default',
});

for (const id of RIG_FOE_IDS) {
  const foe = rigFoe(id)!;
  const url = RIG_URLS[`../../assets/foes/${id}.png`];
  if (!url) continue;
  SHEETS[id] = {
    ...PAINTED,
    url,
    bodyHeight: foe.bodyHeight,
    shadow: foe.shadow,
    front: foe.front,
    gait: foe.gait,
    impact: foe.impact,
  };
}

// The famine cow's smooth redraw stands in for its rig sheet; its numbers stay the rig's.
const cow = rigFoe('famine-cow')!;
SHEETS['famine-cow'] = {
  ...smooth(famineCowUrl, 128, [64, 120], cow),
  gait: cow.gait,
};

/** A finisher's sheet kept for comparison, e.g. `frames` for a foe whose game sheet is `parts`. */
export type FoeVariant = 'parts' | 'frames';

const textureKey = (id: FoeSpriteId, variant?: FoeVariant) =>
  variant ? `foe-${id}@${variant}` : `foe-${id}`;

function variantUrl(id: FoeSpriteId, variant: FoeVariant): string | undefined {
  return VARIANT_URLS[`../../assets/foes/variants/${id}@${variant}.png`];
}

export function loadFoeSheets(load: Phaser.Loader.LoaderPlugin): void {
  for (const id of Object.keys(SHEETS) as FoeSpriteId[]) {
    const size = { frameWidth: SHEETS[id].cell, frameHeight: SHEETS[id].cell };
    load.spritesheet(textureKey(id), SHEETS[id].url, size);
    for (const v of rigFoe(id)?.variants ?? []) {
      const url = variantUrl(id, v);
      if (url) load.spritesheet(textureKey(id, v), url, size);
    }
  }
}

export function useNearestFilterForFoes(textures: Phaser.Textures.TextureManager): void {
  for (const id of Object.keys(SHEETS) as FoeSpriteId[])
    for (const key of [
      textureKey(id),
      ...(rigFoe(id)?.variants ?? []).map((v) => textureKey(id, v)),
    ])
      if (textures.exists(key))
        textures
          .get(key)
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

  constructor(scene: Phaser.Scene, id: FoeSpriteId, size: number, variant?: FoeVariant) {
    super(scene, 0, 0);
    this.sheet = SHEETS[id];
    // Whole-number scale keeps the pixels even; bosses (size > 1) are a step bigger.
    this.pixelScale = Math.round(this.sheet.scale * Math.max(1, size)) / (this.sheet.detail ?? 1);
    const shadow = scene.add.ellipse(
      0,
      0,
      this.sheet.shadow * this.pixelScale,
      this.sheet.shadow * 0.2 * this.pixelScale,
      0x000000,
      0.3,
    );
    this.sprite = scene.add
      .sprite(0, 0, textureKey(id, variant), 0)
      .setOrigin(this.sheet.feet.x / this.sheet.cell, this.sheet.feet.y / this.sheet.cell)
      .setScale(this.pixelScale);
    this.add([shadow, this.sprite]);
  }

  /** Screen distance from the feet to the foe's leading edge. */
  get frontReach(): number {
    return (this.sheet.front ?? 0) * this.pixelScale;
  }

  /** Screen distance from the feet at which its blow lands, for foes that strike from afar. */
  get attackReach(): number | undefined {
    return this.sheet.reach === undefined ? undefined : this.sheet.reach * this.pixelScale;
  }

  /** Where its beam starts, in screen px from its feet; undefined for a foe without one. */
  get beamOffset(): { x: number; y: number } | undefined {
    const b = this.sheet.beam;
    return b && { x: b.x * this.pixelScale, y: b.y * this.pixelScale };
  }

  /** Whether its attack is a head-down charge across the field. */
  get charges(): boolean {
    return this.sheet.charge ?? false;
  }

  /** Shows these attack frames in turn, `frameMs` each, over and over until the next call. */
  attackFrames(frames: number[], frameMs = 90): void {
    if (this.dead) return;
    this.stepper?.remove();
    this.show('attack', frames[0]!);
    if (frames.length < 2) return;
    this.stepper = this.scene.tweens.addCounter({
      from: 0,
      to: frames.length,
      duration: frames.length * frameMs,
      repeat: -1,
      onUpdate: (tween) =>
        this.show('attack', frames[Math.floor(tween.getValue() ?? 0) % frames.length]!),
    });
  }

  /** Records the start of an attack that is posed frame by frame (for tests). */
  beginAttack(): void {
    this.history.push('attack');
  }

  /** The drawn body, apart from the shadow: a flying foe lifts it off the ground. */
  get art(): Phaser.GameObjects.Sprite {
    return this.sprite;
  }

  /** Holds one pose of a beam foe's attack, its flames looping, while the scene moves it. */
  pose(k: number): void {
    if (this.dead) return;
    if (k === 0) this.history.push('move', 'attack');
    this.stepper?.remove();
    const [first, count] = this.sheet.beam!.poses[k]!;
    this.show('attack', first);
    if (count < 2) return;
    this.stepper = this.scene.tweens.addCounter({
      from: 0,
      to: count,
      duration: count * 90,
      repeat: -1,
      onUpdate: (tween) =>
        this.show('attack', first + Math.min(count - 1, Math.floor(tween.getValue() ?? 0))),
    });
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
    if (anim === 'attack' && this.sheet.attackMs) return this.sheet.attackMs;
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

  /** Brings a foe that has died back to its idle loop (the foe gallery replays the whole cycle). */
  revive(): void {
    this.dead = false;
    this.idle();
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
