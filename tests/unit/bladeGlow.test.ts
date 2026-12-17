import { describe, expect, it } from 'vitest';
import { BLADE_GLOW, bladeTip, glowPulse, sparkInterval } from '../../src/core/anim/bladeGlow';
import { BOY_BLADE_TIPS, GIRL_BLADE_TIPS } from '../../src/core/anim/heroBlade';
import { HERO_FRAMES, HERO_SHEET, type HeroFrame } from '../../src/core/anim/heroSheet';
import { HERO_GIRL_SHEET } from '../../src/core/anim/heroGirlSheet';

const FRAMES = Object.keys(HERO_FRAMES) as HeroFrame[];

describe('blade glow', () => {
  it('pulses between its dimmest and brightest, starting dim', () => {
    expect(glowPulse(0)).toBeCloseTo(BLADE_GLOW.pulseMin);
    expect(glowPulse(BLADE_GLOW.pulseMs / 2)).toBeCloseTo(BLADE_GLOW.pulseMax);
    expect(glowPulse(BLADE_GLOW.pulseMs)).toBeCloseTo(BLADE_GLOW.pulseMin);
    for (let ms = 0; ms < 3000; ms += 37) {
      const v = glowPulse(ms);
      expect(v).toBeGreaterThanOrEqual(BLADE_GLOW.pulseMin - 1e-9);
      expect(v).toBeLessThanOrEqual(BLADE_GLOW.pulseMax + 1e-9);
    }
  });

  it('throws sparks much faster while swinging', () => {
    expect(sparkInterval(true)).toBeLessThan(sparkInterval(false) / 2);
  });

  it('mirrors the tip when the hero faces left and scales it with the sprite', () => {
    const [x, y] = BOY_BLADE_TIPS.slash_3;
    expect(bladeTip(BOY_BLADE_TIPS, 'slash_3', 3, 3)).toEqual({ x: x * 3, y: y * 3 });
    expect(bladeTip(BOY_BLADE_TIPS, 'slash_3', -3, 3)).toEqual({ x: -x * 3, y: y * 3 });
  });

  it('has a sword tip inside the cell for every frame of both heroes', () => {
    const heroes = [
      { tips: BOY_BLADE_TIPS, sheet: HERO_SHEET },
      { tips: GIRL_BLADE_TIPS, sheet: HERO_GIRL_SHEET },
    ];
    for (const { tips, sheet } of heroes) {
      for (const frame of FRAMES) {
        const [x, y] = tips[frame];
        expect(x + sheet.originX).toBeGreaterThanOrEqual(0);
        expect(x + sheet.originX).toBeLessThan(sheet.frameWidth);
        expect(y + sheet.originY).toBeGreaterThanOrEqual(0);
        expect(y + sheet.originY).toBeLessThan(sheet.frameHeight);
      }
    }
  });

  it('points the slash sword forward (to the right) at the moment of impact', () => {
    expect(BOY_BLADE_TIPS.slash_3[0]).toBeGreaterThan(20);
    expect(GIRL_BLADE_TIPS.slash_3[0]).toBeGreaterThan(20);
  });
});
