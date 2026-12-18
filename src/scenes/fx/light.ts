import Phaser from 'phaser';

/**
 * Soft light, painted once onto canvas textures: beams from the sky, round glows and sun rays.
 * Every edge falls off along a smooth curve instead of stopping at a hard line. Canvas blur
 * filters don't work on iOS Safari, so the softness is painted with gradients.
 */

/** Warm white of heavenly light, as `r,g,b`. */
export const LIGHT_RGB = '255,244,208';
/** Golden glow, as `r,g,b`. */
export const GOLD_RGB = '255,226,150';

/** Bell-shaped falloff: 1 at the centre (u = 0), easing to exactly 0 at the edge (u = 1). */
export function falloff(u: number, sharpness = 4): number {
  const e = Math.exp(-sharpness);
  return Math.max(0, (Math.exp(-sharpness * u * u) - e) / (1 - e));
}

/** Adds gradient stops that follow `falloff` from the centre (0) to the edge (1). */
function addFalloffStops(
  g: CanvasGradient,
  rgb: string,
  alpha: number,
  sharpness: number,
  mirrored: boolean,
): void {
  const STOPS = 12;
  for (let i = 0; i <= STOPS; i++) {
    const u = i / STOPS;
    const color = `rgba(${rgb},${(alpha * falloff(u, sharpness)).toFixed(4)})`;
    if (mirrored) {
      g.addColorStop(0.5 + u / 2, color);
      g.addColorStop(0.5 - u / 2, color);
    } else {
      g.addColorStop(u, color);
    }
  }
}

export interface BeamSpec {
  /** Horizontal centre of the beam on the canvas. */
  cx: number;
  /** Top and bottom rows the beam spans. */
  top: number;
  bottom: number;
  /** Half-widths at the top and the bottom (the beam is brightest inside, fading past them). */
  topHalf: number;
  footHalf: number;
  /** Opacity of the core at the top and the bottom. */
  alphaTop: number;
  alphaBottom: number;
  /** `r,g,b`; default LIGHT_RGB. */
  rgb?: string;
  /** How far past the half-width the light fades out, as a multiple of it (default 1.6). */
  spread?: number;
  /** Fraction of the height over which the bottom eases out (default 0.08). */
  fadeEnd?: number;
}

/**
 * Paints a beam of light row by row: each row is a horizontal gradient with a soft bell-shaped
 * profile, so the sides melt into the dark instead of ending in a line.
 */
export function paintBeam(ctx: CanvasRenderingContext2D, spec: BeamSpec): void {
  const { cx, top, bottom, topHalf, footHalf, alphaTop, alphaBottom } = spec;
  const rgb = spec.rgb ?? LIGHT_RGB;
  const spread = spec.spread ?? 1.6;
  const fadeEnd = spec.fadeEnd ?? 0.08;
  const h = bottom - top;
  const ROW = 2;
  for (let y = 0; y < h; y += ROW) {
    const t = y / h;
    const half = Phaser.Math.Linear(topHalf, footHalf, t) * spread;
    let a = Phaser.Math.Linear(alphaTop, alphaBottom, t);
    if (fadeEnd > 0 && t > 1 - fadeEnd) a *= Phaser.Math.Easing.Sine.Out((1 - t) / fadeEnd);
    if (a <= 0.002) continue;
    const g = ctx.createLinearGradient(cx - half, 0, cx + half, 0);
    addFalloffStops(g, rgb, a, 3, true);
    ctx.fillStyle = g;
    ctx.fillRect(cx - half, top + y, half * 2, ROW);
  }
}

/**
 * A beam texture (origin at its top centre): `width` must leave room for `footHalf * spread`
 * on each side. Painted once per size and reused.
 */
export function beamTexture(
  textures: Phaser.Textures.TextureManager,
  spec: Omit<BeamSpec, 'cx' | 'top' | 'bottom'> & { height: number },
): { key: string; width: number } {
  const width = Math.ceil(spec.footHalf * (spec.spread ?? 1.6) * 2) + 4;
  const key = `fx-beam:${JSON.stringify(spec)}`;
  if (!textures.exists(key)) {
    const tex = textures.createCanvas(key, width, Math.ceil(spec.height))!;
    paintBeam(tex.getContext(), { ...spec, cx: width / 2, top: 0, bottom: spec.height });
    tex.refresh();
  }
  return { key, width };
}

/**
 * Adds a beam of light falling from the top of the screen (origin at its top centre).
 * Additive blend so it lifts whatever it falls on rather than painting over it.
 */
export function addBeam(
  scene: Phaser.Scene,
  x: number,
  spec: Omit<BeamSpec, 'cx' | 'top' | 'bottom'> & { height: number },
): Phaser.GameObjects.Image {
  const { key } = beamTexture(scene.textures, spec);
  return scene.add.image(x, 0, key).setOrigin(0.5, 0).setBlendMode(Phaser.BlendModes.ADD);
}

const GLOW_SIZE = 256;

/** A round glow, 256 px across, bright at the centre and fading smoothly to nothing. */
export function glowTexture(textures: Phaser.Textures.TextureManager, rgb = LIGHT_RGB): string {
  const key = `fx-glow:${rgb}`;
  if (textures.exists(key)) return key;
  const tex = textures.createCanvas(key, GLOW_SIZE, GLOW_SIZE)!;
  const ctx = tex.getContext();
  const r = GLOW_SIZE / 2;
  const g = ctx.createRadialGradient(r, r, 0, r, r, r);
  addFalloffStops(g, rgb, 1, 3.5, false);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, GLOW_SIZE, GLOW_SIZE);
  tex.refresh();
  return key;
}

/**
 * Adds a soft glow `diameter` px across (where it fades to nothing; it looks about half that).
 * Pass `height` for an oval. Additive unless `blend` says otherwise.
 */
export function addGlow(
  scene: Phaser.Scene,
  x: number,
  y: number,
  diameter: number,
  alpha: number,
  opts: { rgb?: string; height?: number; blend?: Phaser.BlendModes } = {},
): Phaser.GameObjects.Image {
  return scene.add
    .image(x, y, glowTexture(scene.textures, opts.rgb))
    .setDisplaySize(diameter, opts.height ?? diameter)
    .setAlpha(alpha)
    .setBlendMode(opts.blend ?? Phaser.BlendModes.ADD);
}

const RAY_LENGTH = 640;
const RAY_WIDTH = 120;

/**
 * One sun ray pointing right from its origin (left middle): it widens as it goes, fades with
 * distance from the sun, and its sides are soft.
 */
export function rayTexture(textures: Phaser.Textures.TextureManager, rgb = GOLD_RGB): string {
  const key = `fx-ray:${rgb}`;
  if (textures.exists(key)) return key;
  const tex = textures.createCanvas(key, RAY_LENGTH, RAY_WIDTH)!;
  const ctx = tex.getContext();
  const mid = RAY_WIDTH / 2;
  const COL = 2;
  for (let x = 0; x < RAY_LENGTH; x += COL) {
    const t = x / RAY_LENGTH;
    const half = Phaser.Math.Linear(6, mid, t);
    // Faint right at the sun (its own glow covers that), strongest a little out, then fading.
    const a = Math.min(1, t * 8) * Math.pow(1 - t, 1.6);
    const g = ctx.createLinearGradient(0, mid - half, 0, mid + half);
    addFalloffStops(g, rgb, a, 3, true);
    ctx.fillStyle = g;
    ctx.fillRect(x, mid - half, COL, half * 2);
  }
  tex.refresh();
  return key;
}

const ORB_SIZE = 128;

/** Colours of an orb of light, each as `r,g,b`: its white-hot heart, its body and its rim. */
export interface OrbColors {
  heart: string;
  body: string;
  rim: string;
}

/**
 * A ball of light 128 px across: a white-hot heart melting into its body colour, which glows out
 * to a soft rim instead of ending at a hard edge. Painted once per colour set.
 */
export function orbTexture(textures: Phaser.Textures.TextureManager, colors: OrbColors): string {
  const key = `fx-orb:${colors.heart}|${colors.body}|${colors.rim}`;
  if (textures.exists(key)) return key;
  const tex = textures.createCanvas(key, ORB_SIZE, ORB_SIZE)!;
  const ctx = tex.getContext();
  const r = ORB_SIZE / 2;
  const g = ctx.createRadialGradient(r, r, 0, r, r, r);
  g.addColorStop(0, `rgba(${colors.heart},1)`);
  g.addColorStop(0.18, `rgba(${colors.heart},1)`);
  g.addColorStop(0.36, `rgba(${colors.body},1)`);
  // From the body out to the rim the light thins along the same bell curve as every other glow.
  const STOPS = 10;
  for (let i = 0; i <= STOPS; i++) {
    const u = i / STOPS;
    const stop = 0.48 + u * 0.52;
    const rgb = u < 0.35 ? colors.body : colors.rim;
    g.addColorStop(stop, `rgba(${rgb},${(0.95 * falloff(u, 3)).toFixed(4)})`);
  }
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, ORB_SIZE, ORB_SIZE);
  tex.refresh();
  return key;
}
