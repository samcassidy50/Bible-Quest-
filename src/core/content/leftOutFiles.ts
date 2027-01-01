import {
  findLineClip,
  spokenFeedback,
  spokenPrompt,
  type LineManifest,
} from '../audio/narrationClips';
import { WORLD_MAPS, trialNode, worldMap } from '../map/worldMap';
import type { LeftOutBooks } from './hiddenBooks';

/**
 * Which files a build leaves out with its hidden books (docs/specs/hidden-john.md). Assets are
 * gathered when the app is built, so hiding a book while the game runs would still ship its files:
 * vite.config.ts asks isLeftOut about every file and keeps the left-out ones from being gathered.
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
  /^content\/(?:source\/retelling|plans)\/(\w{3})\.\w+$/,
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
  // A cave belongs to the book of the map it stands on.
  const cave = trialNode(/^content\/trials\/(.+)\.json$/.exec(file)?.[1] ?? '');
  return cave && worldMap(cave.map).book;
}

/**
 * Whether a build without the `leftOut` books leaves out `file`, a path from the project's root
 * with forward slashes. A file that no book can be found for is kept.
 */
export function isLeftOut(file: string, leftOut: LeftOutBooks, clipBooks: ClipBooks): boolean {
  const clip = /^src\/assets\/narration\/lines\/(.+)$/.exec(file)?.[1];
  if (clip) {
    const books = [...(clipBooks.get(clip) ?? [])];
    return books.length > 0 && books.every((book) => leftOut.has(book));
  }
  return leftOut.has(bookOf(file) ?? '');
}
