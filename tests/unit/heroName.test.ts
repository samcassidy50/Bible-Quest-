import { describe, expect, it } from 'vitest';
import {
  cleanHeroName,
  displayName,
  FALLBACK_HERO_NAME,
  HERO_NAME_MAX,
  keepNameChars,
  NAME_LINES,
  nameLine,
  withName,
} from '../../src/core/progress/heroName';
import { loadSave, newSave, resetProgress, updateSettings } from '../../src/core/progress/progress';

describe('cleanHeroName', () => {
  it('keeps an ordinary name', () => {
    expect(cleanHeroName('Sam')).toBe('Sam');
  });

  it('trims and collapses spaces', () => {
    expect(cleanHeroName('  Mary   Ann  ')).toBe('Mary Ann');
  });

  it('keeps hyphens, apostrophes and accented or non-Latin letters', () => {
    expect(cleanHeroName('Jean-Luc')).toBe('Jean-Luc');
    expect(cleanHeroName('O’Neil')).toBe("O'Neil");
    expect(cleanHeroName('Zoë')).toBe('Zoë');
    expect(cleanHeroName('José')).toBe('José');
    expect(cleanHeroName('Дима')).toBe('Дима');
  });

  it('drops digits, symbols and emoji', () => {
    expect(cleanHeroName('Sam123!')).toBe('Sam');
    expect(cleanHeroName('Ben 😀')).toBe('Ben');
    expect(cleanHeroName('<b>Al</b>')).toBe('bAlb');
  });

  it(`cuts to ${HERO_NAME_MAX} characters`, () => {
    const n = cleanHeroName('Bartholomew Jones');
    expect(n).toBe('Bartholomew');
    expect(Array.from(cleanHeroName('ÉÉÉÉÉÉÉÉÉÉÉÉÉÉÉ')!).length).toBe(HERO_NAME_MAX);
  });

  it('returns null when no letter is left', () => {
    expect(cleanHeroName('')).toBeNull();
    expect(cleanHeroName('   ')).toBeNull();
    expect(cleanHeroName('1234')).toBeNull();
    expect(cleanHeroName("- '")).toBeNull();
  });
});

describe('keepNameChars', () => {
  it('drops digits and symbols as they are typed, keeping spaces', () => {
    expect(keepNameChars('Sam9')).toBe('Sam');
    expect(keepNameChars('Mary ')).toBe('Mary ');
    expect(keepNameChars('O’N')).toBe("O'N");
  });
});

describe('displayName and lines', () => {
  it('falls back when there is no name', () => {
    expect(displayName({ heroName: null })).toBe(FALLBACK_HERO_NAME);
    expect(displayName({ heroName: 'Sam' })).toBe('Sam');
  });

  it('fills every {name}', () => {
    expect(withName('{name} and {name}', 'Ana')).toBe('Ana and Ana');
  });

  it('every name line uses the name', () => {
    for (const line of Object.values(NAME_LINES)) expect(line).toContain('{name}');
    expect(nameLine('victory', { heroName: 'Sam' })).toBe('Well done, Sam!');
    expect(nameLine('defeat', { heroName: null })).toBe(`Keep going, ${FALLBACK_HERO_NAME}!`);
  });
});

describe('the saved name', () => {
  it('starts empty and loads as null from saves made before names', () => {
    expect(newSave().settings.heroName).toBeNull();
    const old = { ...newSave(), settings: { hero: 'girl' } };
    expect(loadSave(JSON.stringify(old)).settings.heroName).toBeNull();
  });

  it('is remembered and survives a progress reset', () => {
    const s = updateSettings(newSave(), { heroName: 'Sam' });
    const loaded = loadSave(JSON.stringify(s));
    expect(loaded.settings.heroName).toBe('Sam');
    expect(resetProgress(loaded).settings.heroName).toBe('Sam');
  });

  it('cleans a stored name on load, and drops one that is not a name', () => {
    const tidy = { ...newSave(), settings: { heroName: '  Sam99 ' } };
    expect(loadSave(JSON.stringify(tidy)).settings.heroName).toBe('Sam');
    const bad = { ...newSave(), settings: { heroName: 42 } };
    expect(loadSave(JSON.stringify(bad)).settings.heroName).toBeNull();
    const empty = { ...newSave(), settings: { heroName: '!!!' } };
    expect(loadSave(JSON.stringify(empty)).settings.heroName).toBeNull();
  });
});
