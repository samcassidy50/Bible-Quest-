import type { BladeTips } from './heroBlade';
import type { HeroFrame } from './heroSheet';

/**
 * Timing and placement for the sword glow a right answer lights (drawn by scenes/hero/HeroSprite).
 * The glow art is a second sheet painted by scripts/art/paint_blade_glow.py.
 */
export const BLADE_GLOW = {
  /** Fade in after a right answer, fade out after the strike lands (ms). */
  fadeInMs: 220,
  fadeOutMs: 450,
  /** One full brighten-dim cycle of the resting glow (ms). */
  pulseMs: 900,
  /** Glow strength at the dimmest and brightest point of the pulse. */
  pulseMin: 0.6,
  pulseMax: 1,
  /** A spark leaves the tip this often: resting, and while a swing plays (a trail). */
  sparkEveryMs: 140,
  sparkEverySwingMs: 28,
  /** How long a spark lives and how far it drifts up (native px). */
  sparkLifeMs: 420,
  sparkRise: 6,
} as const;

/** Glow strength at a moment of the resting pulse, in [pulseMin, pulseMax]. */
export function glowPulse(ms: number): number {
  const wave = 0.5 - 0.5 * Math.cos((2 * Math.PI * ms) / BLADE_GLOW.pulseMs);
  return BLADE_GLOW.pulseMin + (BLADE_GLOW.pulseMax - BLADE_GLOW.pulseMin) * wave;
}

/** Milliseconds between sparks: a trail while a swing plays, a slow drip at rest. */
export function sparkInterval(swinging: boolean): number {
  return swinging ? BLADE_GLOW.sparkEverySwingMs : BLADE_GLOW.sparkEveryMs;
}

/**
 * Where the sword tip is relative to the sprite's origin, in the sprite's parent space. A
 * negative scaleX (facing left) mirrors it.
 */
export function bladeTip(
  tips: BladeTips,
  frame: HeroFrame,
  scaleX: number,
  scaleY: number,
): { x: number; y: number } {
  const [x, y] = tips[frame];
  return { x: x * scaleX, y: y * scaleY };
}
