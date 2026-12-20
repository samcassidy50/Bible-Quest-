import type { Verse } from './types';

/**
 * Passage text (docs/DESIGN.md §6). Verse text only ever comes from the kid-friendly retelling in
 * content/source/retelling/ — encounter files store a passage reference, never text.
 */

/**
 * The 66 books in canonical order, keyed by the 3-letter code the retelling, the WEB source
 * (content/source/web/) and passage references use. Encounters are sorted in this order. A
 * reference names one verse range, so Psalms reads "Psalm 23:1".
 */
export const BOOK_NAMES: Record<string, string> = {
  GEN: 'Genesis',
  EXO: 'Exodus',
  LEV: 'Leviticus',
  NUM: 'Numbers',
  DEU: 'Deuteronomy',
  JOS: 'Joshua',
  JDG: 'Judges',
  RUT: 'Ruth',
  '1SA': '1 Samuel',
  '2SA': '2 Samuel',
  '1KI': '1 Kings',
  '2KI': '2 Kings',
  '1CH': '1 Chronicles',
  '2CH': '2 Chronicles',
  EZR: 'Ezra',
  NEH: 'Nehemiah',
  EST: 'Esther',
  JOB: 'Job',
  PSA: 'Psalm',
  PRO: 'Proverbs',
  ECC: 'Ecclesiastes',
  SNG: 'Song of Songs',
  ISA: 'Isaiah',
  JER: 'Jeremiah',
  LAM: 'Lamentations',
  EZK: 'Ezekiel',
  DAN: 'Daniel',
  HOS: 'Hosea',
  JOL: 'Joel',
  AMO: 'Amos',
  OBA: 'Obadiah',
  JON: 'Jonah',
  MIC: 'Micah',
  NAM: 'Nahum',
  HAB: 'Habakkuk',
  ZEP: 'Zephaniah',
  HAG: 'Haggai',
  ZEC: 'Zechariah',
  MAL: 'Malachi',
  MAT: 'Matthew',
  MRK: 'Mark',
  LUK: 'Luke',
  JHN: 'John',
  ACT: 'Acts',
  ROM: 'Romans',
  '1CO': '1 Corinthians',
  '2CO': '2 Corinthians',
  GAL: 'Galatians',
  EPH: 'Ephesians',
  PHP: 'Philippians',
  COL: 'Colossians',
  '1TH': '1 Thessalonians',
  '2TH': '2 Thessalonians',
  '1TI': '1 Timothy',
  '2TI': '2 Timothy',
  TIT: 'Titus',
  PHM: 'Philemon',
  HEB: 'Hebrews',
  JAS: 'James',
  '1PE': '1 Peter',
  '2PE': '2 Peter',
  '1JN': '1 John',
  '2JN': '2 John',
  '3JN': '3 John',
  JUD: 'Jude',
  REV: 'Revelation',
};

/** Book codes in canonical order. */
export const BOOK_ORDER: readonly string[] = Object.keys(BOOK_NAMES);

/** book code → "chapter:verse" → text */
export type Bible = Map<string, Map<string, string>>;

/** Parses verse-per-line text: `GEN 1:1 In the beginning, …` (blank lines ignored). */
export function parseVpl(text: string, into: Bible = new Map()): Bible {
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line) continue;
    const m = /^([A-Z0-9]{3}) (\d+):(\d+) (.+)$/.exec(line);
    if (!m) throw new Error(`Malformed source line: "${line.slice(0, 40)}"`);
    const [, book, ch, v, verse] = m as unknown as [string, string, string, string, string];
    let chapters = into.get(book);
    if (!chapters) into.set(book, (chapters = new Map()));
    chapters.set(`${Number(ch)}:${Number(v)}`, verse);
  }
  return into;
}

export interface PassageRef {
  book: string;
  chapter: number;
  /** First verse read. */
  from: number;
  /** Last verse read. */
  to: number;
  /**
   * The verse ranges read, in order, as `[first, last]` pairs. One pair for an unbroken passage;
   * more when verses are left out (a family list, say): `GEN 11:10-11,26` → `[[10, 11], [26, 26]]`.
   */
  ranges: [number, number][];
}

/** A verse list like `3-5` or `10-11,26` (ranges ascending, with a real gap between them). */
export const VERSE_LIST = /^\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*$/;

/** Parses a verse list (`10-11,26`) into ordered ranges; throws if they overlap or touch. */
export function parseVerseList(list: string, ref = list): [number, number][] {
  if (!VERSE_LIST.test(list))
    throw new Error(`Invalid passage "${ref}" (expected e.g. "GEN 1:1-2")`);
  const ranges = list.split(',').map((part) => {
    const [a, b = a] = part.split('-').map(Number) as [number, number?];
    return [a, b] as [number, number];
  });
  let prev = 0;
  for (const [a, b] of ranges) {
    if (a < 1 || b < a) throw new Error(`Invalid verse range in "${ref}"`);
    // Touching ranges ("1-2,3") must be written as one ("1-3"), so a comma always means a gap.
    if (a <= prev + 1 && prev > 0)
      throw new Error(`Verse ranges in "${ref}" must go up, with verses left out between them`);
    prev = b;
  }
  return ranges;
}

/** Parses `GEN 1:1-2`, `GEN 1:3` or, leaving verses out, `GEN 11:10-11,26` (one chapter only). */
export function parsePassage(ref: string): PassageRef {
  const m = /^([A-Z0-9]{3}) (\d+):(\S+)$/.exec(ref.trim());
  if (!m) throw new Error(`Invalid passage "${ref}" (expected e.g. "GEN 1:1-2")`);
  const [, book, ch, list] = m as unknown as [string, string, string, string];
  const ranges = parseVerseList(list, ref);
  return {
    book,
    chapter: Number(ch),
    from: ranges[0]![0],
    to: ranges[ranges.length - 1]![1],
    ranges,
  };
}

/** Every verse number a passage (or verse list) reads, in order. */
export function verseNumbers(ranges: readonly (readonly [number, number])[]): number[] {
  const out: number[] = [];
  for (const [a, b] of ranges) for (let v = a; v <= b; v++) out.push(v);
  return out;
}

/**
 * Human reference with en dashes: `Genesis 1:1–2`. Left-out verses show in the reference, so a
 * parent checking the text sees the gap: `Genesis 11:10–11, 26`.
 */
export function formatReference(p: PassageRef): string {
  const name = BOOK_NAMES[p.book] ?? p.book;
  const list = p.ranges.map(([a, b]) => (b > a ? `${a}–${b}` : `${a}`)).join(', ');
  return `${name} ${p.chapter}:${list}`;
}

/** Looks up every verse of a passage; throws if any is missing from the source. */
export function resolvePassage(bible: Bible, ref: string): Verse[] {
  const p = parsePassage(ref);
  const chapters = bible.get(p.book);
  if (!chapters) throw new Error(`No source text for book ${p.book}`);
  const verses: Verse[] = [];
  for (const v of verseNumbers(p.ranges)) {
    const key = `${p.chapter}:${v}`;
    const text = chapters.get(key);
    if (text === undefined) throw new Error(`Verse ${p.book} ${key} not found in source`);
    verses.push({ ref: key, text });
  }
  return verses;
}
