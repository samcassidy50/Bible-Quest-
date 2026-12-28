import { describe, expect, it } from 'vitest';
import { curvePoint, HIT_STOP_MS, powerUpLength, powerUpTiming } from '../../src/core/anim/powerUp';
import { HERO_CLIPS } from '../../src/core/anim/heroClips';

describe('power up', () => {
  it('plays in full once a fight, then a shorter version', () => {
    const first = powerUpLength(powerUpTiming(1));
    const second = powerUpLength(powerUpTiming(2));
    expect(second).toBeLessThan(first * 0.75);
    expect(powerUpTiming(9)).toEqual(powerUpTiming(2));
    expect(first).toBeLessThanOrEqual(1200);
  });

  it('has the sword raised by the time the sparks reach it', () => {
    expect(HERO_CLIPS.powerUp.duration).toBeLessThanOrEqual(powerUpTiming(2).gatherMs);
  });

  it('holds still longer for the ultimate, but never long enough to feel stuck', () => {
    expect(HIT_STOP_MS.ultimate).toBeGreaterThan(HIT_STOP_MS.normal);
    expect(HIT_STOP_MS.ultimate).toBeLessThan(200);
  });

  it('bends a spark from the answer to the sword', () => {
    const from = { x: 0, y: 100 };
    const bend = { x: 50, y: -100 };
    const to = { x: 100, y: 0 };
    expect(curvePoint(from, bend, to, 0)).toEqual(from);
    expect(curvePoint(from, bend, to, 1)).toEqual(to);
    expect(curvePoint(from, bend, to, 0.5)).toEqual({ x: 50, y: -25 });
  });
});
