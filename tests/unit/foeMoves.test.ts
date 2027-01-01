import { describe, expect, it } from 'vitest';
import {
  EXTRA_FRAMES,
  GUARD_FRAMES,
  TRICK_IMPACT,
  guardsAgainst,
  nextBlow,
} from '../../src/core/anim/foeMoves';
import { createRng } from '../../src/core/rng';

describe('extra foe moves', () => {
  it('opens with the main attack, mixes in the trick, and never plays it twice running', () => {
    for (const seed of [1, 2, 3]) {
      const rng = createRng(seed);
      const blows: ('attack' | 'trick')[] = [];
      for (let i = 0; i < 200; i++) blows.push(nextBlow(rng, blows.at(-1)));
      expect(blows[0]).toBe('attack');
      const tricks = blows.filter((b) => b === 'trick').length;
      expect(tricks).toBeGreaterThan(30);
      expect(tricks).toBeLessThan(80);
      expect(blows.some((b, i) => b === 'trick' && blows[i + 1] === 'trick')).toBe(false);
    }
  });

  it('guards only against a hit that armor takes whole', () => {
    expect(guardsAgainst(10, 10)).toBe(true);
    expect(guardsAgainst(10, 4)).toBe(false); // the armor broke
    expect(guardsAgainst(10, 0)).toBe(false);
    expect(guardsAgainst(0, 0)).toBe(false); // it was not hit
    expect(guardsAgainst(10, 10, 'stunned')).toBe(false);
  });

  it('uses each frame of the guard once', () => {
    const { up, hold, down } = GUARD_FRAMES;
    expect([...up, ...hold, ...down]).toEqual(Array.from({ length: EXTRA_FRAMES }, (_, i) => i));
    expect(TRICK_IMPACT).toBeLessThan(EXTRA_FRAMES);
  });
});
