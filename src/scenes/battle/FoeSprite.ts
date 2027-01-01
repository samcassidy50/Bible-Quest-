import Phaser from 'phaser';
import type { FoeSpriteId } from '../../core/content/schema';
import type { Tint } from '../fx/heavyFx';
import {
  EXTRA_FRAMES,
  EXTRA_MOVES,
  GUARD_FRAMES,
  TRICK_IMPACT,
  type ExtraMove,
} from '../../core/anim/foeMoves';
import slimeBlueUrl from '../../assets/foes/slime-blue-smooth.png';
import slimeLavaUrl from '../../assets/foes/slime-lava-smooth.png';
import thornPlantUrl from '../../assets/foes/thorn-plant-smooth.png';
import fireSpiritUrl from '../../assets/foes/fire-spirit-smooth.png';
import rockRhinoUrl from '../../assets/foes/rock-rhino-smooth.png';
import stoneGolemUrl from '../../assets/foes/stone-golem-smooth.png';
import hisslingUrl from '../../assets/foes/hissling-smooth.png';
import viperUrl from '../../assets/foes/viper-smooth.png';
import gustUrl from '../../assets/foes/gust-smooth.png';
import thunderCloudUrl from '../../assets/foes/thunder-cloud-smooth.png';
import thunderCloudHeavyUrl from '../../assets/foes/thunder-cloud-heavy.webp';
import rockRhinoHeavyUrl from '../../assets/foes/rock-rhino-heavy.webp';
import grainScarabHeavyUrl from '../../assets/foes/grain-scarab-heavy.webp';
import waveHeavyUrl from '../../assets/foes/wave-heavy.webp';
import delugeHeavyUrl from '../../assets/foes/deluge-heavy.webp';
import viperHeavyUrl from '../../assets/foes/viper-heavy.webp';
import fireSpiritHeavyUrl from '../../assets/foes/fire-spirit-heavy.webp';
import shadeWispHeavyUrl from '../../assets/foes/shade-wisp-heavy.webp';
import surfWispHeavyUrl from '../../assets/foes/surf-wisp-heavy.webp';
import slimeLavaHeavyUrl from '../../assets/foes/slime-lava-heavy.webp';
import whirlwindHeavyUrl from '../../assets/foes/whirlwind-heavy.webp';
import stormWispHeavyUrl from '../../assets/foes/storm-wisp-heavy.webp';
import squallHeavyUrl from '../../assets/foes/squall-heavy.webp';
import gustHeavyUrl from '../../assets/foes/gust-heavy.webp';
import windWispHeavyUrl from '../../assets/foes/wind-wisp-heavy.webp';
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
 * How a foe without a `move` of its own (ExtraSheet) crosses the field: it replays the idle frames
 * quickly with a bounce (`hop`: slimes, beasts, the plant) or a gentle bob (`glide`: spirits,
 * winds, waves and serpents that float or slither).
 */
export type FoeGait = 'hop' | 'glide';

/**
 * Foe sheets: smooth redraws of the pixel guides in art/foe-guides/ and of the raw sheets in
 * art/foe-raw/ (see art/README.md). One row per state, facing left; keep cells, columns and frame
 * counts in sync with the scripts that build them.
 */
export interface Sheet {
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
   * of walking up first. Attack frames: 1 head dipping, 2 head down, 3 and 4 the run (with four
   * more in the spare cells of the hurt row: `RUN`), 5 the blow, 6 the horn tossed up.
   */
  charge?: boolean;
  /** How it moves when approaching the hero (default: hop). */
  gait?: FoeGait;
  /** Attack frame on which the blow lands (default: about 60% through the attack row). */
  impact?: number;
  /** How long its attack takes, in ms (default: 70 per frame, at least 400). */
  attackMs?: number;
  /**
   * Sheet pixels per painted pixel (default 1). `scale` is then the painted foes' own scale, so a
   * finer sheet steps through the same sizes on screen as the painted guides.
   */
  detail?: number;
  /**
   * Its own art for a charging turn and the heavy attack on the turn after it. Without one, the foe
   * trembles in a golden light and strikes with its ordinary attack.
   */
  heavy?: HeavySheet;
  /** Moves of its own: a walk, a guard, a second attack. */
  extra?: ExtraSheet;
}

/**
 * A third sheet, in the main one's cells and 8 columns: a row per move in the order of EXTRA_MOVES,
 * empty for one the foe does not have (left out of `moves`).
 */
interface ExtraSheet {
  url: string;
  moves: readonly ExtraMove[];
}

/**
 * A second sheet at the same pixel size as the main one, 8 columns by 3 rows. Charge row: 0-3 gather
 * strength once, 4-7 loop until its next turn. Heavy row: 0 crouch, 1 rear up, 2-4 the attack
 * (looping), 5 easing off, 6 and 7 spent. Hurt row: struck while charged, ending charged again. A foe
 * that `charge`s has a fourth row with the six steps of its run.
 */
interface HeavySheet {
  url: string;
  cell: number;
  feet: { x: number; y: number };
  /** Where the attack leaves the foe, in native pixels from its feet. */
  mouth: { x: number; y: number };
  /** How tall it stands once charged, in native pixels. */
  tall: number;
  style: HeavyStyle;
  /** Its colour (default gold). */
  tint?: Tint;
}

/**
 * How a heavy attack goes (Fighter.foeHeavy). From a distance: a lightning `bolt`, a `gale` of wind
 * or a `blast` (a ball of power). Up close: a head-down `ram`, a `leap`, or a wave's `crash`.
 */
export type HeavyStyle = 'bolt' | 'gale' | 'blast' | 'ram' | 'leap' | 'crash';

export const GOLD: Tint = { glow: '255,226,150', line: 0xffdc78 };
export const EMBER: Tint = { glow: '255,150,60', line: 0xff9a3c };
export const VIOLET: Tint = { glow: '190,110,255', line: 0xa050ff };
const AQUA: Tint = { glow: '110,225,255', line: 0x6fd8ff };
export const WIND: Tint = { glow: '200,240,255', line: 0xa9dcf5 };

/** Heavy sheets built by scripts/art/comfy/build_heavy.py, whose cells have room added all round. */
export function heavy(
  url: string,
  base: Pick<Sheet, 'cell' | 'feet'>,
  style: HeavyStyle,
  tint: Tint,
  tall: number,
  mouth: [number, number] = [0, 0],
): HeavySheet {
  return {
    url,
    cell: base.cell + 80,
    feet: { x: base.feet.x + 40, y: base.feet.y + 64 },
    mouth: { x: mouth[0], y: mouth[1] },
    tall,
    style,
    tint,
  };
}
const HEAVY_COLS = 8;
type HeavyRow = 'charge' | 'heavy' | 'hurt' | 'run';
const HEAVY_ROWS: HeavyRow[] = ['charge', 'heavy', 'hurt', 'run'];
/** The run of a foe that charges, one full cycle of its legs: which cell of the sheet each step is. */
const RUN: [FoeAnim, number][] = [
  ['attack', 3],
  ['attack', 4],
  ['hurt', 4],
  ['hurt', 5],
  ['hurt', 6],
  ['hurt', 7],
];
/** How long each step of the run shows, in ms: short enough for two cycles on the way to the hero. */
const RUN_MS = 45;
/** How long the foe takes to gather its strength, in ms. */
const GATHER_MS = 900;
/** How long a charged foe flinches when it is struck. */
const FLINCH_MS = 640;

const ALL_FRAMES = Array.from({ length: EXTRA_FRAMES }, (_, i) => i);
/** How long each frame of its own walk, its guard and its second attack shows, in ms. */
const WALK_FRAME_MS = 75;
const GUARD_FRAME_MS = 60;
const TRICK_FRAME_MS = 75;

/**
 * The painted layout (scripts/art/paint_foes.py), which the smooth sheets keep: the ground line is
 * eight painted pixels above the bottom of the cell.
 */
export const PAINTED = {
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
    bodyHeight: m.bodyHeight * 2,
    shadow: m.shadow * 2,
    front: (m.front ?? 0) * 2,
    reach: m.reach === undefined ? undefined : m.reach * 2,
    impact: m.impact,
    attackMs: m.attackMs,
  };
}

const SHEETS: Record<FoeSpriteId, Sheet> = {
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
    bodyHeight: 184,
    shadow: 128,
    front: 72,
    // AI-drafted faces on the same body (scripts/art/comfy/build_heavy_cloud.py).
    heavy: {
      url: thunderCloudHeavyUrl,
      cell: 352,
      feet: { x: 176, y: 320 },
      mouth: { x: -17, y: -76 },
      tall: 201,
      style: 'bolt',
    },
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
  'famine-cow': smooth(famineCowUrl, 128, [64, 120], {
    bodyHeight: 53,
    shadow: 60,
    front: 53,
    impact: 4,
  }),
  // A brand-new AI-drafted creature, side-on (drawn from a hand-made silhouette), animated in code.
  'stone-golem': smooth(stoneGolemUrl, 128, [64, 120], {
    bodyHeight: 74,
    shadow: 64,
    front: 40,
  }),
  // AI-drafted smooth wind wisp (redrawn by Qwen-Image-Edit, built by build_smooth_wisp.py).
  'wind-wisp': {
    ...PAINTED,
    ...GLIDE,
    url: windWispUrl,
    cell: 320,
    feet: { x: 160, y: 288 },
    detail: 4,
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
    bodyHeight: 224,
    shadow: 128,
    front: 120,
    reach: 230,
    impact: 5,
    attackMs: 1000,
  },
};

/** Charging and heavy-attack sheets built from each foe's own poses: url, style, colour, and where it leaves them. */
const HEAVY: Partial<
  Record<
    FoeSpriteId,
    [url: string, style: HeavyStyle, tint: Tint, tall: number, mouth?: [number, number]]
  >
> = {
  'rock-rhino': [rockRhinoHeavyUrl, 'ram', EMBER, 152],
  'grain-scarab': [grainScarabHeavyUrl, 'ram', GOLD, 129],
  wave: [waveHeavyUrl, 'crash', AQUA, 135],
  deluge: [delugeHeavyUrl, 'crash', AQUA, 201],
  viper: [viperHeavyUrl, 'leap', EMBER, 188],
  'fire-spirit': [fireSpiritHeavyUrl, 'leap', EMBER, 127],
  'shade-wisp': [shadeWispHeavyUrl, 'blast', VIOLET, 254, [-62, -140]],
  'surf-wisp': [surfWispHeavyUrl, 'blast', AQUA, 238, [-95, -115]],
  'slime-lava': [slimeLavaHeavyUrl, 'blast', EMBER, 162, [-105, -75]],
  whirlwind: [whirlwindHeavyUrl, 'bolt', GOLD, 202, [-17, -80]],
  'storm-wisp': [stormWispHeavyUrl, 'bolt', GOLD, 274, [-24, -145]],
  squall: [squallHeavyUrl, 'gale', WIND, 140, [-10, -76]],
  gust: [gustHeavyUrl, 'gale', WIND, 164, [-14, -90]],
  'wind-wisp': [windWispHeavyUrl, 'gale', WIND, 253, [-4, -120]],
};
for (const [id, [url, style, tint, tall, mouth]] of Object.entries(HEAVY)) {
  const sheet = SHEETS[id as FoeSpriteId];
  sheet.heavy = heavy(url, sheet, style, tint, tall, mouth);
}

const textureKey = (id: FoeSpriteId) => `foe-${id}`;

const heavyKey = (id: FoeSpriteId) => `foe-${id}-heavy`;

const extraKey = (id: FoeSpriteId) => `foe-${id}-extra`;

/**
 * Adds a foe that is not in the game yet, drawn from its pixel guide, and loads its sheets (dev and
 * e2e builds only: src/scenes/debug/guideFoes.ts). Returns its id for a `Fighter`.
 */
export function addGuideFoe(scene: Phaser.Scene, name: string, sheet: Sheet): FoeSpriteId {
  // Not a real FoeSpriteId, so no encounter can name it; nothing that looks one up needs to find it.
  const id = `guide-${name}` as FoeSpriteId;
  SHEETS[id] = sheet;
  if (!scene.textures.exists(textureKey(id)))
    scene.load.spritesheet(textureKey(id), sheet.url, {
      frameWidth: sheet.cell,
      frameHeight: sheet.cell,
    });
  return id;
}

export function loadFoeSheets(load: Phaser.Loader.LoaderPlugin): void {
  for (const id of Object.keys(SHEETS) as FoeSpriteId[]) {
    const size = { frameWidth: SHEETS[id].cell, frameHeight: SHEETS[id].cell };
    load.spritesheet(textureKey(id), SHEETS[id].url, size);
  }
}

/**
 * Loads the heavy-attack and extra-move sheets of these foes and drops the others: together they
 * are too big to keep in a phone's memory. Call from a scene's `preload`.
 */
export function loadHeavySheets(scene: Phaser.Scene, ids: Iterable<FoeSpriteId | undefined>): void {
  const wanted = new Set(ids);
  const want = (id: FoeSpriteId, key: string, url: string, cell: number) => {
    if (!wanted.has(id)) {
      if (scene.textures.exists(key)) scene.textures.remove(key);
    } else if (!scene.textures.exists(key)) {
      scene.load.spritesheet(key, url, { frameWidth: cell, frameHeight: cell });
      scene.load.once(`filecomplete-spritesheet-${key}`, () =>
        scene.textures.get(key).setFilter(Phaser.Textures.FilterMode.LINEAR),
      );
    }
  };
  for (const id of Object.keys(SHEETS) as FoeSpriteId[]) {
    const { cell, heavy, extra } = SHEETS[id];
    if (heavy) want(id, heavyKey(id), heavy.url, heavy.cell);
    if (extra) want(id, extraKey(id), extra.url, cell);
  }
}

/**
 * A sprite foe with its feet at the origin. Frames are stepped by tweens rather than Phaser
 * animations so they follow the scene's time scale (`?fast=1`) like everything else in battle.
 */
export class FoeSprite extends Phaser.GameObjects.Container {
  /** States played so far, oldest first (for tests); `move` marks each walk, `run` each charge. */
  readonly history: (FoeAnim | ExtraMove | 'run' | 'charge' | 'chargedHurt' | 'heavy')[] = [];
  private readonly sprite: Phaser.GameObjects.Sprite;
  private readonly sheet: Sheet;
  private readonly pixelScale: number;
  private stepper?: Phaser.Tweens.Tween;
  private bounce?: Phaser.Tweens.Tween;
  private looping = false;
  private dead = false;
  /** Holding its gathered strength: it rests in the charge loop instead of the idle one. */
  private charged = false;
  /** Behind its guard, waiting for the blow. */
  private guarding = false;
  private readonly texture: string;

  constructor(
    scene: Phaser.Scene,
    private readonly id: FoeSpriteId,
    size: number,
  ) {
    super(scene, 0, 0);
    this.texture = textureKey(id);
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
      .sprite(0, 0, this.texture, 0)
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

  /** Whether it has its own art for charging and for the heavy attack that follows. */
  get hasHeavy(): boolean {
    return this.sheet.heavy !== undefined && this.scene.textures.exists(heavyKey(this.id));
  }

  /** Whether it has its own art for this move. */
  has(move: ExtraMove): boolean {
    const extra = this.sheet.extra;
    return (extra?.moves.includes(move) ?? false) && this.scene.textures.exists(extraKey(this.id));
  }

  get heavyStyle(): HeavyStyle | undefined {
    return this.sheet.heavy?.style;
  }

  /** The colour of its gathered strength. */
  get tint(): Tint {
    return this.sheet.heavy?.tint ?? GOLD;
  }

  /** Whether it glides above the ground rather than standing on it. */
  get floats(): boolean {
    return this.sheet.gait === 'glide';
  }

  /** Where its heavy attack leaves it, in screen px from its feet. */
  get heavyOffset(): { x: number; y: number } {
    const m = this.sheet.heavy?.mouth ?? { x: 0, y: 0 };
    return { x: m.x * this.pixelScale, y: m.y * this.pixelScale };
  }

  /** Gathers its strength once, then holds it in a loop until `beginHeavy()`. */
  powerUp(): Promise<void> {
    if (this.dead || !this.hasHeavy) return Promise.resolve();
    this.history.push('charge');
    this.charged = true;
    return new Promise((resolve) => {
      this.step('charge', [0, 1, 2, 3], GATHER_MS / 4, false, () => {
        if (this.looping) this.idle();
        else this.showHeavy('charge', 4);
        resolve();
      });
    });
  }

  /** Loses the strength it gathered (a stone from the Sling), back to its ordinary look. */
  dropCharge(): void {
    this.charged = false;
  }

  /** Struck while charged: it flinches in its charged form, then flares up again. */
  private flinch(ms = FLINCH_MS): Promise<void> {
    this.history.push('chargedHurt');
    return new Promise((resolve) => {
      this.step('hurt', [0, 1, 2, 3, 4, 5, 6, 7], ms / HEAVY_COLS, false, () => {
        if (this.looping) this.idle();
        else this.showHeavy('charge', 4);
        resolve();
      });
    });
  }

  /** Lets its gathered strength go: from here the scene poses it with `heavyFrames()`. */
  beginHeavy(): void {
    this.history.push('heavy');
    this.charged = false;
  }

  /** Shows these frames of the heavy attack in turn, over and over until the next call. */
  heavyFrames(frames: number[], frameMs = 90): void {
    if (this.dead) return;
    this.step('heavy', frames, frameMs, true);
  }

  /** Whether its attack is a head-down charge across the field. */
  get charges(): boolean {
    return this.sheet.charge ?? false;
  }

  /** Runs at the hero, legs going, until the next call; `heavy` in its charged form. */
  gallop(heavy = false): void {
    if (this.dead) return;
    this.history.push('run');
    if (heavy) {
      this.step(
        'run',
        RUN.map((_, k) => k),
        RUN_MS,
        true,
      );
      return;
    }
    const show = (k: number) => this.show(...RUN[k % RUN.length]!);
    this.stepper?.remove();
    show(0);
    this.stepper = this.scene.tweens.addCounter({
      from: 0,
      to: RUN.length,
      duration: RUN.length * RUN_MS,
      repeat: -1,
      onUpdate: (tween) => show(Math.floor(tween.getValue() ?? 0)),
    });
  }

  /** Holds one frame of the attack row. */
  attackFrame(frame: number): void {
    if (this.dead) return;
    this.stepper?.remove();
    this.show('attack', frame);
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
    const tall = this.charged ? this.sheet.heavy?.tall : undefined;
    return (tall ?? this.sheet.bodyHeight) * this.pixelScale;
  }

  /** Starts the idle loop (and returns to it after other states). */
  idle(): void {
    this.looping = true;
    if (this.dead) return;
    if (this.charged) this.step('charge', [4, 5, 6, 7], 110, true);
    else this.run('idle', 110, true);
  }

  /**
   * Moves across the field until `stop()`: in its own way if it has one, else idle frames played
   * quickly with a hop or bob.
   * `dir` is the way it walks (-1 toward the hero on the left, 1 back); walking back it turns round.
   */
  move(dir: 1 | -1): void {
    if (this.dead) return;
    this.history.push('move');
    this.face(dir);
    this.bounce?.remove();
    if (this.has('move')) {
      this.sprite.y = 0;
      this.playExtra('move', ALL_FRAMES, WALK_FRAME_MS, true);
      return;
    }
    this.run('idle', 55, true);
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

  /** How long after its attack (or its second one) starts the blow lands. */
  impactMs(blow: 'attack' | 'trick' = 'attack'): number {
    if (blow === 'trick' && this.has('trick')) return TRICK_IMPACT * TRICK_FRAME_MS;
    return (this.naturalMs('attack') / this.sheet.frames.attack) * this.impactFrame;
  }

  /** Default length of a state played once. */
  naturalMs(anim: Exclude<FoeAnim, 'idle'>): number {
    if (anim === 'attack' && this.sheet.attackMs) return this.sheet.attackMs;
    return Math.max(400, this.sheet.frames[anim] * 70);
  }

  /** Plays a state once over `ms` (default: a natural pace). Resolves when it ends. */
  play(anim: Exclude<FoeAnim, 'idle'>, ms?: number, onFrame?: (k: number) => void): Promise<void> {
    if (this.dead) return Promise.resolve();
    if (anim === 'death') {
      this.dead = true;
      this.charged = false;
    }
    this.guarding = false;
    if (anim === 'hurt' && this.charged) return this.flinch(ms);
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

  /** Puts its guard up and holds it until `guardDown()`. Nothing for a foe without one, or a charged one. */
  guardUp(): void {
    if (this.dead || this.charged || !this.has('guard')) return;
    this.history.push('guard');
    this.guarding = true;
    this.playExtra('guard', GUARD_FRAMES.up, GUARD_FRAME_MS, false, undefined, () =>
      this.playExtra('guard', GUARD_FRAMES.hold, GUARD_FRAME_MS * 1.5, true),
    );
  }

  /** Whether its guard is up, so a blow lands on that instead of hurting it. */
  get guarded(): boolean {
    return this.guarding;
  }

  /** The blow lands on its guard: it holds a moment longer, then comes out again. */
  guardDown(): Promise<void> {
    if (!this.guarding) return Promise.resolve();
    this.guarding = false;
    const { hold, down } = GUARD_FRAMES;
    return new Promise((resolve) => {
      this.playExtra('guard', [...hold, ...down], GUARD_FRAME_MS * 1.5, false, undefined, () => {
        this.rest();
        resolve();
      });
    });
  }

  /** Plays its second attack once, calling `onImpact` on the frame where it lands. */
  trick(onImpact?: () => void): Promise<void> {
    if (this.dead) return Promise.resolve();
    this.history.push('trick');
    return new Promise((resolve) => {
      const frame = (k: number) => {
        if (k === TRICK_IMPACT) onImpact?.();
      };
      this.playExtra('trick', ALL_FRAMES, TRICK_FRAME_MS, false, frame, () => {
        this.rest();
        resolve();
      });
    });
  }

  /** Back to what it does between moves. */
  private rest(): void {
    if (this.dead) return;
    if (this.looping) this.idle();
    else this.show('idle', 0);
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
    const fx = this.sprite.flipX ? 1 - this.sprite.originX : this.sprite.originX;
    this.sprite.setFlipX(flip).setOrigin(flip ? 1 - fx : fx, this.sprite.originY);
  }

  private show(anim: FoeAnim, k: number): void {
    this.useSheet(this.texture, this.sheet);
    this.sprite.setFrame(ROWS.indexOf(anim) * this.sheet.cols + k);
  }

  private showHeavy(row: HeavyRow, k: number): void {
    this.useSheet(heavyKey(this.id), this.sheet.heavy!);
    this.sprite.setFrame(HEAVY_ROWS.indexOf(row) * HEAVY_COLS + k);
  }

  private showExtra(move: ExtraMove, k: number): void {
    this.useSheet(extraKey(this.id), this.sheet);
    this.sprite.setFrame(EXTRA_MOVES.indexOf(move) * EXTRA_FRAMES + k);
  }

  /** Swaps between the main sheet and the others, keeping the feet where they are. */
  private useSheet(key: string, { cell, feet }: Pick<Sheet, 'cell' | 'feet'>): void {
    if (this.sprite.texture.key === key) return;
    const fx = feet.x / cell;
    this.sprite.setTexture(key).setOrigin(this.sprite.flipX ? 1 - fx : fx, feet.y / cell);
  }

  /** Steps through frames of the heavy sheet, once or over and over. */
  private step(
    row: HeavyRow,
    frames: readonly number[],
    frameMs: number,
    loop: boolean,
    done?: () => void,
  ): void {
    this.stepThrough((k) => this.showHeavy(row, k), frames, frameMs, loop, undefined, done);
  }

  /** Steps through frames of one of its extra moves, reporting each one shown. */
  private playExtra(
    move: ExtraMove,
    frames: readonly number[],
    frameMs: number,
    loop: boolean,
    onFrame?: (k: number) => void,
    done?: () => void,
  ): void {
    this.stepThrough((k) => this.showExtra(move, k), frames, frameMs, loop, onFrame, done);
  }

  private stepThrough(
    show: (frame: number) => void,
    frames: readonly number[],
    frameMs: number,
    loop: boolean,
    onFrame?: (frame: number) => void,
    done?: () => void,
  ): void {
    this.stepper?.remove();
    show(frames[0]!);
    onFrame?.(frames[0]!);
    if (loop && frames.length < 2) return;
    let shown = 0;
    this.stepper = this.scene.tweens.addCounter({
      from: 0,
      to: frames.length,
      duration: frames.length * frameMs,
      repeat: loop ? -1 : 0,
      onUpdate: (tween) => {
        const k = Math.min(frames.length - 1, Math.floor(tween.getValue() ?? 0));
        show(frames[k]!);
        // A big time step can skip frames; report each one so no event is missed.
        for (; shown < k; shown++) onFrame?.(frames[shown + 1]!);
      },
      onComplete: () => done?.(),
    });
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
