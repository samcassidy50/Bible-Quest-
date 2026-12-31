/**
 * Timing of the POWER UP a right answer sets off (drawn by scenes/fx/powerUpFx.ts): sparks stream
 * from the answer to the raised sword, it catches light, then the hero charges in.
 */
export interface PowerUpTiming {
  /** The answer's sparks flying to the sword (ms); the sword lights as this ends. */
  gatherMs: number;
  /** The lit sword held high under POWER UP! (ms). */
  holdMs: number;
  /** Text and light fading away (ms). */
  fadeMs: number;
  /** Sparks in the stream. */
  sparks: number;
}

/** The first right answer of a fight gets the whole show. */
const FULL: PowerUpTiming = { gatherMs: 480, holdMs: 480, fadeMs: 220, sparks: 26 };
/** Later ones are quicker, so the effect never slows the fight down. */
const QUICK: PowerUpTiming = { gatherMs: 320, holdMs: 280, fadeMs: 160, sparks: 18 };

/** The timing for the `nth` right answer of a fight, counting from 1. */
export function powerUpTiming(nth: number): PowerUpTiming {
  return nth <= 1 ? FULL : QUICK;
}

export function powerUpLength(t: PowerUpTiming): number {
  return t.gatherMs + t.holdMs + t.fadeMs;
}

/** How long the fight holds still as a powered blow lands (ms). */
export const HIT_STOP_MS = { normal: 70, ultimate: 120 } as const;

/** The charging hero leaves a golden afterimage every this many px. */
export const TRAIL_STEP = 55;

/** A point `u` (0..1) of the way along the curve from `from` to `to` that bends through `bend`. */
export function curvePoint(
  from: { x: number; y: number },
  bend: { x: number; y: number },
  to: { x: number; y: number },
  u: number,
): { x: number; y: number } {
  const v = 1 - u;
  return {
    x: v * v * from.x + 2 * v * u * bend.x + u * u * to.x,
    y: v * v * from.y + 2 * v * u * bend.y + u * u * to.y,
  };
}
