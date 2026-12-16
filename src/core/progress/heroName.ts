/**
 * The name the player gives their hero (docs/hero-name-plan.md). Pure rules: what a name may
 * contain, the fallback when there is none, and the on-screen lines that use it.
 *
 * The angel's spoken lines are recorded clips, so the name is only ever shown, never read aloud.
 * Every line here is an AI DRAFT until a human reviews it.
 */

/** Longest name, in characters (fits the map tag and the result panel line). */
export const HERO_NAME_MAX = 12;

/** Shown when the player skipped naming, or for saves made before names existed. */
export const FALLBACK_HERO_NAME = 'Pilgrim';

/**
 * Drops what a name may not contain (digits, symbols, emoji) as the player types, leaving
 * letters, spaces, hyphens and apostrophes (curly ones become straight).
 */
export function keepNameChars(raw: string): string {
  return raw
    .normalize('NFC')
    .replace(/[’‘`]/g, "'")
    .replace(/[^\p{L}\p{M} '-]/gu, '');
}

/**
 * Tidies what the player typed: keeps letters (any language, with their accents), spaces,
 * hyphens and apostrophes; collapses runs of spaces; trims; cuts to HERO_NAME_MAX characters.
 * Returns null when nothing usable is left.
 */
export function cleanHeroName(raw: string): string | null {
  const kept = keepNameChars(raw).replace(/\s+/g, ' ').trim();
  const cut = Array.from(kept).slice(0, HERO_NAME_MAX).join('').trim();
  // A name needs at least one letter ("--" or "'" alone is not a name).
  return /\p{L}/u.test(cut) ? cut : null;
}

/** The name to show: the player's, or the fallback. */
export function displayName(settings: { heroName: string | null }): string {
  return settings.heroName ?? FALLBACK_HERO_NAME;
}

/** Fills `{name}` in a line. */
export function withName(text: string, name: string): string {
  return text.replaceAll('{name}', name);
}

/** On-screen lines that use the name (never narrated). */
export const NAME_LINES = {
  /** The card before the guardian angel's first line. */
  introWelcome: 'Welcome, {name}!',
  /** Above the armor piece the angel presents. */
  armorFor: 'For {name}',
  /** Under "Victory!" (battle and Cave Run). */
  victory: 'Well done, {name}!',
  /** Under "Try again!". */
  defeat: 'Keep going, {name}!',
  /** The title screen's start button once the hero is named. */
  continue: 'Continue, {name}',
  /** Settings button. */
  settings: 'Name: {name} ›',
} as const;

export type NameLine = keyof typeof NAME_LINES;

/** A line with the player's name filled in. */
export function nameLine(line: NameLine, settings: { heroName: string | null }): string {
  return withName(NAME_LINES[line], displayName(settings));
}
