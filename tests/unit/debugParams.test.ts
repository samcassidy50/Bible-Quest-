import { describe, expect, it } from 'vitest';
import { parseDebugParams } from '../../src/core/debugParams';

/** What an empty or junk query parses to. */
const DEFAULTS = {
  fast: false,
  freeze: false,
  bakeoff: false,
  fps: false,
  narrationOff: false,
  autoCollect: false,
  unlockAll: false,
  oneShot: false,
  habitsOff: false,
};

describe('parseDebugParams', () => {
  it('?habits=off turns foe habits off', () => {
    expect(parseDebugParams('?habits=off').habitsOff).toBe(true);
    expect(parseDebugParams('?habits=on').habitsOff).toBe(false);
  });

  it('returns safe defaults for an empty query', () => {
    expect(parseDebugParams('')).toEqual(DEFAULTS);
  });

  it('parses all supported params', () => {
    expect(
      parseDebugParams(
        '?scene=battle&encounter=gen-001&seed=42&autoAnswer=correct&fast=1&freeze=true&fps=1&narration=off&autoCollect=1',
      ),
    ).toEqual({
      ...DEFAULTS,
      scene: 'battle',
      encounter: 'gen-001',
      seed: 42,
      autoAnswer: 'correct',
      fast: true,
      freeze: true,
      fps: true,
      narrationOff: true,
      autoCollect: true,
    });
  });

  it('ignores unknown or malformed values', () => {
    expect(
      parseDebugParams(
        '?scene=hacker&encounter=<script>&seed=-5&autoAnswer=maybe&fast=yes&narration=loud',
      ),
    ).toEqual(DEFAULTS);
  });
});

describe('parseDebugParams: battle params', () => {
  it('parses specials, dropping unknown ids and duplicates', () => {
    expect(parseDebugParams('?specials=sword,laser,shield,sword').specials).toEqual([
      'sword',
      'shield',
    ]);
    expect(parseDebugParams('?specials=').specials).toEqual([]);
  });

  it('parses faith as a small integer only', () => {
    expect(parseDebugParams('?faith=5').faith).toBe(5);
    expect(parseDebugParams('?faith=abc').faith).toBeUndefined();
    expect(parseDebugParams('?faith=999').faith).toBeUndefined();
  });
});

describe('parseDebugParams: hero viewer', () => {
  it('accepts a simple clip name only', () => {
    expect(parseDebugParams('?scene=rig&clip=slash')).toMatchObject({
      scene: 'rig',
      clip: 'slash',
    });
    expect(parseDebugParams('?clip=<b>').clip).toBeUndefined();
  });
});

describe('parseDebugParams: energy', () => {
  it('parses a small energy number only', () => {
    expect(parseDebugParams('?energy=10').energy).toBe(10);
    expect(parseDebugParams('?energy=lots').energy).toBeUndefined();
  });

  it('parses a starting health of at least 1', () => {
    expect(parseDebugParams('?hp=10').hp).toBe(10);
    expect(parseDebugParams('?hp=0').hp).toBeUndefined();
    expect(parseDebugParams('?hp=low').hp).toBeUndefined();
  });

  it('parses oneShot', () => {
    expect(parseDebugParams('?oneShot=1').oneShot).toBe(true);
    expect(parseDebugParams('?oneShot=yes').oneShot).toBe(false);
  });
});

describe('parseDebugParams: hero', () => {
  it('accepts only the two heroes', () => {
    expect(parseDebugParams('?hero=girl').hero).toBe('girl');
    expect(parseDebugParams('?hero=boy').hero).toBe('boy');
    expect(parseDebugParams('?hero=dragon').hero).toBeUndefined();
    expect(parseDebugParams('?heroArt=pixel').heroArt).toBe('pixel');
    expect(parseDebugParams('?heroArt=smooth').heroArt).toBeUndefined();
    expect(parseDebugParams('').heroArt).toBeUndefined();
    expect(parseDebugParams('?scene=heroSelect').scene).toBe('heroSelect');
    expect(parseDebugParams('?scene=heroName').scene).toBe('heroName');
  });
});

describe('parseDebugParams: map', () => {
  it('accepts only known maps', () => {
    expect(parseDebugParams('?map=egypt').map).toBe('egypt');
    expect(parseDebugParams('?map=genesis').map).toBe('genesis');
    expect(parseDebugParams('?map=narnia').map).toBeUndefined();
  });
});

describe('parseDebugParams: name', () => {
  it('cleans the name and ignores one with no letters', () => {
    expect(parseDebugParams('?name=Sam').name).toBe('Sam');
    expect(parseDebugParams('?name=%20Mary%20Ann7').name).toBe('Mary Ann');
    expect(parseDebugParams('?name=123').name).toBeUndefined();
    expect(parseDebugParams('').name).toBeUndefined();
  });
});

describe('parseDebugParams bakeoff', () => {
  it('turns on the foe gallery bake-off with ?bakeoff=1', () => {
    expect(parseDebugParams('?scene=foes&bakeoff=1').bakeoff).toBe(true);
  });
});
