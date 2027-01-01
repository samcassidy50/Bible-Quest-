import { TUNING } from './tuning';

/**
 * Tap to block (docs/DESIGN.md §2.2): as a foe strikes, a ring closes on the hero, and a tap as it
 * closes softens the blow. Never needed to win, and it never replaces the Shield, which stops an
 * attack completely.
 */
export type BlockGrade = 'none' | 'good' | 'perfect';

/**
 * How well a tap was timed. `offsetMs` is when it came relative to the moment the ring closes
 * (negative = early). Taps can only be late by `lateMs`, when the blow lands. With `easy` (Settings
 * → Easy blocking) any tap while the ring is up is at least a good block.
 */
export function gradeBlock(offsetMs: number, easy = false): BlockGrade {
  const { perfectMs, earlyMs, lateMs } = TUNING.block;
  if (offsetMs > lateMs) return 'none';
  if (Math.abs(offsetMs) <= perfectMs) return 'perfect';
  return easy || offsetMs >= -earlyMs ? 'good' : 'none';
}

/**
 * When to show the ring for an attack that lands in `blowMs`: the foe first holds for `holdMs`
 * (a quick attack), or the ring waits for `delayMs` (a slow one), and then it closes in `leadMs`.
 * So the ring always closes at the same pace, whatever the attack.
 */
export function timeRing(
  blowMs: number,
  learning: boolean,
): { holdMs: number; delayMs: number; leadMs: number } {
  const { ringMs, learnRingMs, lateMs } = TUNING.block;
  const ring = learning ? learnRingMs : ringMs;
  return {
    holdMs: Math.max(0, ring - blowMs),
    delayMs: Math.max(0, blowMs - ring),
    leadMs: ring - lateMs,
  };
}

/** Damage left after a tapped block: a blow that lands always does at least 1. */
export function softenDamage(damage: number, grade: BlockGrade): number {
  if (grade === 'none') return damage;
  return Math.max(1, Math.round(damage * (1 - TUNING.block.softens[grade])));
}
