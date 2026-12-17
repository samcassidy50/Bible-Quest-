import { describe, expect, it } from 'vitest';
import { REVIVE_PRAYER, prayerTap } from '../../src/core/content/prayer';

describe('Revive prayer', () => {
  it('is a short, tappable part of the Lord’s Prayer', () => {
    expect(REVIVE_PRAYER.reference).toBe('Matthew 6:9-10');
    expect(REVIVE_PRAYER.phrases.length).toBeGreaterThanOrEqual(3);
    expect(REVIVE_PRAYER.phrases.length).toBeLessThanOrEqual(6);
    for (const phrase of REVIVE_PRAYER.phrases) {
      expect(phrase.trim()).toBe(phrase);
      // Short enough to read on one line beside the hero.
      expect(phrase.length).toBeLessThanOrEqual(32);
    }
    expect(REVIVE_PRAYER.phrases[0]).toMatch(/^Our Father in heaven/);
  });
});

describe('prayerTap', () => {
  it('prays the next phrase on a tap elsewhere or on a phrase not yet prayed', () => {
    expect(prayerTap(0, null, 5)).toEqual({ kind: 'pray', line: 0 });
    expect(prayerTap(2, 2, 5)).toEqual({ kind: 'pray', line: 2 });
    expect(prayerTap(2, 4, 5)).toEqual({ kind: 'pray', line: 2 });
  });

  it('reads a phrase already prayed again', () => {
    expect(prayerTap(3, 0, 5)).toEqual({ kind: 'replay', line: 0 });
    expect(prayerTap(3, 2, 5)).toEqual({ kind: 'replay', line: 2 });
    expect(prayerTap(5, 4, 5)).toEqual({ kind: 'replay', line: 4 });
  });

  it('does nothing once every phrase is prayed and the tap missed them', () => {
    expect(prayerTap(5, null, 5)).toBeNull();
    expect(prayerTap(5, 7, 5)).toBeNull();
    expect(prayerTap(1, -1, 5)).toEqual({ kind: 'pray', line: 1 });
  });
});
