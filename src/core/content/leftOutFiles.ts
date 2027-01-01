import {
  findLineClip,
  spokenFeedback,
  spokenPrompt,
  type LineManifest,
} from '../audio/narrationClips';
import { WORLD_MAPS, bookOfPlace } from '../map/worldMap';
import type { LeftOutBooks } from './hiddenBooks';

/**
 * Which files a build leaves out with its hidden books (docs/specs/hidden-john.md). Assets are
 * gathered when the app is built, so hiding a book while the game runs would still ship its files:
 * vite.config.ts asks isFileLeftOut about every file and keeps the left-out ones from being gathered.
 */

/** Codes of the books whose questions read each clip of src/assets/narration/lines/ aloud. */
export type ClipBooks = ReadonlyMap<string, ReadonlySet<string>>;

/** What is read aloud of a question, and of the short form the Cave Run asks instead. */
interface SpokenQuestion {
  type: string;
  prompt: string;
  choices: readonly string[];
  answerIndex: number;
  highlight: string;
  short?: Pick<SpokenQuestion, 'prompt' | 'choices' | 'answerIndex'>;
}

/**
 * Finds the books that use each question and answer clip. The clips are named by a code made from
 * their words, so one clip may serve several books; a clip that no question reads is not listed.
 */
export function lineClipBooks(
  lines: LineManifest,
  passages: readonly { book: string; questions: readonly SpokenQuestion[] }[],
): ClipBooks {
  const books = new Map<string, Set<string>>();
  for (const { book, questions } of passages)
    for (const q of questions.flatMap((q) => (q.short ? [q, { ...q, ...q.short }] : [q])))
      for (const text of [spokenPrompt(q), ...q.choices, spokenFeedback(q)]) {
        const file = findLineClip(lines, text)?.file;
        if (file) books.set(file, (books.get(file) ?? new Set()).add(book));
      }
  return books;
}

/** Files named after a book's code (`JHN.txt`, `JHN-1-1.mp3`) or a passage's id (`jhn-001-sky`). */
const NAMED_BY_BOOK = [
  /^content\/(?:source\/(?:retelling|web)|plans)\/(\w{3})\.\w+$/,
  /^content\/encounters\/[^/]+\/(\w{3})-\d+\.json$/,
  /^src\/assets\/narration\/(\w{3})-\d+-\d+\.mp3$/,
  /^src\/assets\/(?:scenes|cards|cards\/moving)\/(\w{3})-\d+[-.]/,
];

/** The book a file belongs to by its name; undefined for shared files, such as all monster art. */
function bookOf(file: string): string | undefined {
  for (const pattern of NAMED_BY_BOOK) {
    const code = pattern.exec(file)?.[1];
    if (code) return code.toUpperCase();
  }
  const map = /^src\/assets\/map\/(.+)-\d+\.webp$/.exec(file)?.[1];
  if (map) return WORLD_MAPS.find((m) => m.id === map)?.book;
  return bookOfPlace(/^content\/trials\/(.+)\.json$/.exec(file)?.[1] ?? '');
}

/**
 * Whether a build without the `leftOut` books leaves out `file`, a path from the project's root
 * with forward slashes. A file that no book can be found for is kept.
 */
export function isFileLeftOut(file: string, leftOut: LeftOutBooks, clipBooks: ClipBooks): boolean {
  const clip = /^src\/assets\/narration\/lines\/(.+)$/.exec(file)?.[1];
  if (clip) {
    const books = [...(clipBooks.get(clip) ?? [])];
    return books.length > 0 && books.every((book) => leftOut.has(book));
  }
  return leftOut.has(bookOf(file) ?? '');
}

/**
 * Files that look like a left-out book's by their name (its code, which also starts its passages'
 * ids, or the id of one of its maps) but that isFileLeftOut keeps, because no rule above covers
 * that kind of file yet. There should be none: the build stops if there are.
 */
export function strayFiles(
  files: readonly string[],
  leftOut: LeftOutBooks,
  clipBooks: ClipBooks,
): string[] {
  const names = [...leftOut, ...WORLD_MAPS.filter((m) => leftOut.has(m.book)).map((m) => m.id)];
  if (names.length === 0) return [];
  const named = new RegExp(`(?<![a-z0-9])(?:${names.join('|')})(?![a-z])`, 'i');
  return files.filter((file) => named.test(file) && !isFileLeftOut(file, leftOut, clipBooks));
}

/** The folder of the clips that each recording index lists. They hold the text each clip reads. */
export const CLIP_INDEXES: Readonly<Record<string, string>> = {
  'src/assets/narration/manifest.json': 'src/assets/narration/',
  'src/assets/narration/lines.json': 'src/assets/narration/lines/',
};

/**
 * The entries of a recording index that a build without the `leftOut` books keeps: those whose clip
 * it keeps. The others would still show a hidden book's text in the game's code.
 */
export function keptClips<T extends { file: string }>(
  index: keyof typeof CLIP_INDEXES,
  entries: Readonly<Record<string, T>>,
  leftOut: LeftOutBooks,
  clipBooks: ClipBooks,
): Record<string, T> {
  return Object.fromEntries(
    Object.entries(entries).filter(
      ([, { file }]) => !isFileLeftOut(`${CLIP_INDEXES[index]}${file}`, leftOut, clipBooks),
    ),
  );
}
