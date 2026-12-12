/**
 * Recorded verse narration (docs/DESIGN.md §2.1). `scripts/audio/narrate.py` records one clip per
 * verse and writes a manifest of the exact text each clip reads. A clip is only used while that
 * text still matches the verse, so an edited verse falls back to the device voice until it is
 * recorded again.
 */

export interface ClipEntry {
  /** File name in src/assets/narration/, e.g. "GEN-1-1.mp3". */
  file: string;
  /** The verse text the clip reads. */
  text: string;
  /** Clip length at normal speed, in ms. */
  ms: number;
}

/** Verse key ("GEN 1:1") → clip. */
export type ClipManifest = Readonly<Record<string, ClipEntry>>;

/** The manifest key for a verse: book code plus "chapter:verse". */
export function clipKey(book: string, ref: string): string {
  return `${book} ${ref}`;
}

/** The clip for a verse, or undefined when there is none or it reads different text. */
export function findClip(
  manifest: ClipManifest,
  book: string,
  ref: string,
  text: string,
): ClipEntry | undefined {
  const entry = manifest[clipKey(book, ref)];
  return entry && entry.text === text ? entry : undefined;
}

/** A recorded question line (prompt or answer choice). */
export interface LineEntry {
  /** File name in src/assets/narration/lines/. */
  file: string;
  /** Clip length at normal speed, in ms. */
  ms: number;
}

/** Spoken text → clip, for what the read-aloud mode says about questions. */
export type LineManifest = Readonly<Record<string, LineEntry>>;

/** What the voice reads for a question: true/false statements get a lead-in. */
export function spokenPrompt(q: { type: string; prompt: string }): string {
  return q.type === 'true_false' ? `True or false? ${q.prompt}` : q.prompt;
}

/** The clip for a question line, or undefined when it was never recorded. */
export function findLineClip(manifest: LineManifest, text: string): LineEntry | undefined {
  return Object.hasOwn(manifest, text) ? manifest[text] : undefined;
}

/** What the voice reads after a wrong answer or when time runs out: the right answer and why. */
export function spokenFeedback(q: {
  choices: readonly string[];
  answerIndex: number;
  highlight: string;
}): string {
  return `The answer is ${q.choices[q.answerIndex]}. The verse says: ${q.highlight}.`;
}

/** Manifest keys of the guardian angel's intro lines start with this ('INTRO 0', 'INTRO 1', …). */
export const INTRO_CLIP_PREFIX = 'INTRO ';

/** The clip for one of the angel's intro lines, matched by its exact text. */
export function findIntroClip(manifest: ClipManifest, text: string): ClipEntry | undefined {
  for (const [key, entry] of Object.entries(manifest))
    if (key.startsWith(INTRO_CLIP_PREFIX) && entry.text === text) return entry;
  return undefined;
}

/** Manifest keys of the angel's armor-presenting lines start with this ('ANGEL sword', …). */
export const ANGEL_CLIP_PREFIX = 'ANGEL ';

/** The clip for one of the angel's armor lines, matched by its exact text. */
export function findAngelClip(manifest: ClipManifest, text: string): ClipEntry | undefined {
  for (const [key, entry] of Object.entries(manifest))
    if (key.startsWith(ANGEL_CLIP_PREFIX) && entry.text === text) return entry;
  return undefined;
}
