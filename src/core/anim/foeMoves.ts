import type { Rng } from '../rng';

/**
 * Moves of its own that a foe may have besides idle, attack, hurt and death (`EXTRAS` in
 * scripts/art/paint_foes.py), in the order of their sheet's rows. Each is eight frames:
 * `move` gets it about (a loop), `guard` is its defence and `trick` a quick second attack.
 */
export const EXTRA_MOVES = ['move', 'guard', 'trick'] as const;
export type ExtraMove = (typeof EXTRA_MOVES)[number];
export const EXTRA_FRAMES = 8;

/** The guard's frames: put up, held (a loop), and taken down again. */
export const GUARD_FRAMES = { up: [0, 1, 2], hold: [3, 4, 5], down: [6, 7] } as const;

/** The trick's frame on which its blow lands. */
export const TRICK_IMPACT = 4;

/** How often an ordinary hit is the trick, once the foe has shown its main attack. */
export const TRICK_CHANCE = 0.4;

/**
 * Which look a foe's next ordinary hit has (the damage is the same). `last` is the look of its hit
 * before, if it has struck yet: a foe opens with its main attack and never plays the trick twice
 * running, so the main attack stays the one players know it by.
 */
export function nextBlow(rng: Rng, last?: 'attack' | 'trick'): 'attack' | 'trick' {
  if (last !== 'attack') return 'attack';
  return rng.next() < TRICK_CHANCE ? 'trick' : 'attack';
}

/** A foe puts its guard up against a hit that its armor takes whole, unless a stone stuns it. */
export function guardsAgainst(
  damage: number,
  armorDamage: number,
  stun: string | null = null,
): boolean {
  return damage > 0 && armorDamage === damage && stun === null;
}
