import { readdirSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ENCOUNTERS, TRIALS } from '../../src/content';
import lines from '../../src/assets/narration/lines.json';
import verses from '../../src/assets/narration/manifest.json';
import {
  findLineClip,
  spokenFeedback,
  spokenPrompt,
  type LineManifest,
} from '../../src/core/audio/narrationClips';
import { planRun } from '../../src/core/caveRun/caveRun';
import { NO_BOOKS, leftOutBooks } from '../../src/core/content/hiddenBooks';
import {
  isFileLeftOut,
  keptClips,
  lineClipBooks,
  strayFiles,
} from '../../src/core/content/leftOutFiles';
import { createRng } from '../../src/core/rng';

/** Every file of the project that a build could gather, as paths from its root. */
const FILES = ['content', 'src/assets'].flatMap((dir) =>
  (readdirSync(dir, { recursive: true }) as string[])
    .filter((name) => /\.\w+$/.test(name))
    .map((name) => `${dir}/${name}`.replaceAll('\\', '/')),
);
const CLIP_BOOKS = lineClipBooks(lines, ENCOUNTERS);

/** What an ordinary build leaves out. */
const ORDINARY = leftOutBooks(undefined);
const leftOut = FILES.filter((f) => isFileLeftOut(f, ORDINARY, CLIP_BOOKS));
const kept = new Set(FILES.filter((f) => !leftOut.includes(f)));

const matching = (pattern: RegExp) => FILES.filter((f) => pattern.test(f));
/** The recording of a line, as a path from the project's root. */
const lineFile = (text: string) => {
  const clip = findLineClip(lines as LineManifest, text);
  return clip && `src/assets/narration/lines/${clip.file}`;
};

describe('files an ordinary build leaves out', () => {
  it("leaves out John's passages, plan, verse text, verse recordings and maps", () => {
    for (const [what, count] of [
      [/^content\/encounters\/john\//, 102],
      [/^content\/plans\/JHN\.json$/, 1],
      [/^content\/source\/retelling\/JHN\.txt$/, 1],
      [/^src\/assets\/narration\/JHN-\d+-\d+\.mp3$/, 879],
    ] as const) {
      expect(matching(what), String(what)).toHaveLength(count);
      expect(
        matching(what).filter((f) => kept.has(f)),
        String(what),
      ).toEqual([]);
    }
    const maps = matching(/^src\/assets\/map\/john-/);
    expect(new Set(maps.map((f) => f.replace(/-\d+\.webp$/, '')))).toEqual(
      new Set(['1', '2', '3'].map((n) => `src/assets/map/john-${n}`)),
    );
    expect(maps.filter((f) => kept.has(f))).toEqual([]);
  });

  it('leaves out a question or answer recording only when John alone uses it', () => {
    const at = (text: string) => lineFile(text)!;
    expect(kept.has(at('Who was with God in the beginning?'))).toBe(false); // John only
    expect(kept.has(at('What did God make in the beginning?'))).toBe(true); // Genesis only
    expect(kept.has(at('True'))).toBe(true); // both books
    expect(isFileLeftOut('src/assets/narration/lines/000000000000.mp3', ORDINARY, CLIP_BOOKS)).toBe(
      false, // nobody knows whose it is
    );
  });

  it('keeps every recording that Genesis and its Cave Run read aloud', () => {
    const genesis = ENCOUNTERS.filter((e) => e.book === 'GEN');
    for (const e of genesis) {
      for (const v of e.verses)
        expect(
          kept.has(`src/assets/narration/GEN-${v.ref.replace(':', '-')}.mp3`),
          `${e.id} ${v.ref}`,
        ).toBe(true);
      for (const q of e.questions)
        for (const text of [spokenPrompt(q), ...q.choices, spokenFeedback(q)])
          expect(kept.has(lineFile(text)!), `${q.id}: ${text}`).toBe(true);
    }
    // The cave reads a question's short form, which may have no recording of its own.
    for (const t of TRIALS)
      for (const q of planRun(t.questions, createRng(1))) {
        const file = lineFile(q.spoken);
        if (file) expect(kept.has(file), `${q.id}: ${q.spoken}`).toBe(true);
      }
  });

  it("counts a question's short form as a use of the recording", () => {
    const question = { type: 'multiple_choice', prompt: 'A long one', choices: ['A', 'B'] };
    const rest = { answerIndex: 0, highlight: 'light' };
    const books = lineClipBooks({ 'Short?': { file: 'short.mp3', ms: 1 } }, [
      { book: 'JHN', questions: [{ ...question, ...rest, prompt: 'Short?' }] },
      {
        book: 'GEN',
        questions: [
          { ...question, ...rest, short: { prompt: 'Short?', choices: [], answerIndex: 0 } },
        ],
      },
    ]);
    expect(books.get('short.mp3')).toEqual(new Set(['GEN', 'JHN']));
  });

  it("would leave out John's backgrounds, story cards and moving cards", () => {
    for (const file of [
      'src/assets/scenes/jhn-001-sky.webp',
      'src/assets/cards/jhn-001.webp',
      'src/assets/cards/moving/jhn-102.webp',
    ]) {
      expect(isFileLeftOut(file, ORDINARY, CLIP_BOOKS), file).toBe(true);
      expect(isFileLeftOut(file.replace('jhn', 'gen'), ORDINARY, CLIP_BOOKS), file).toBe(false);
    }
  });

  it('keeps everything else: all monster art and all Genesis and shared files', () => {
    expect(matching(/^src\/assets\/(foes|sfx\/foes)\//).length).toBeGreaterThan(0);
    const own =
      /^content\/(encounters\/john\/|plans\/JHN|source\/(retelling|web)\/JHN)|^src\/assets\/(narration\/(JHN-|lines\/)|map\/john-)/;
    expect(leftOut.filter((f) => !own.test(f))).toEqual([]);
  });

  it('leaves nothing out of a build that includes John', () => {
    expect(FILES.filter((f) => isFileLeftOut(f, NO_BOOKS, CLIP_BOOKS))).toEqual([]);
  });
});

describe("files named like a hidden book's that no rule covers", () => {
  const strays = (files: readonly string[]) => strayFiles(files, ORDINARY, CLIP_BOOKS);

  it('there are none in the project', () => {
    expect(strays(FILES)).toEqual([]);
  });

  it("finds a new kind of file by the book's code, a passage's id or a map's id", () => {
    const fresh = [
      'content/notes/JHN.json',
      'src/assets/narration/slow/JHN-1-1.mp3',
      'src/assets/posters/jhn-001.webp',
      'src/assets/posters/big_jhn-001.webp',
      'src/assets/music/john-2.mp3',
      'src/assets/map/john-1-night.webp',
    ];
    expect(strays([...fresh, 'src/assets/cards/jhn-001.webp'])).toEqual(fresh);
    expect(strays(fresh.map((f) => f.replace(/jhn|john-\d/i, 'gen')))).toEqual([]);
    expect(strayFiles(fresh, NO_BOOKS, CLIP_BOOKS)).toEqual([]);
  });

  it('a Cave Run file is named by its id, which says whose it is', () => {
    expect(matching(/^content\/trials\//)).toEqual(
      TRIALS.map((t) => `content/trials/${t.id}.json`),
    );
  });
});

describe('the recording indexes of an ordinary build', () => {
  const VERSES = 'src/assets/narration/manifest.json';
  const LINES = 'src/assets/narration/lines.json';
  const keptVerses = keptClips(VERSES, verses, ORDINARY, CLIP_BOOKS);
  const keptLines = keptClips(LINES, lines, ORDINARY, CLIP_BOOKS);
  const spoken = (book: string) =>
    ENCOUNTERS.filter((e) => e.book === book).flatMap((e) =>
      e.questions.flatMap((q) => [spokenPrompt(q), ...q.choices, spokenFeedback(q)]),
    );

  it("have none of John's verses, and no line that John alone uses", () => {
    expect(Object.keys(verses).filter((k) => k.startsWith('JHN '))).toHaveLength(879);
    expect(Object.keys(keptVerses).filter((k) => k.startsWith('JHN '))).toEqual([]);
    const genesis = new Set(spoken('GEN'));
    const johnOnly = spoken('JHN').filter((text) => !genesis.has(text));
    expect(johnOnly.length).toBeGreaterThan(1000);
    expect(johnOnly.filter((text) => text in keptLines)).toEqual([]);
  });

  it('keep every other entry as it is: Genesis, the angel, shared and unknown ones', () => {
    const others = Object.entries(verses).filter(([k]) => !k.startsWith('JHN '));
    expect(Object.entries(keptVerses)).toEqual(others);
    expect(others.some(([k]) => k.startsWith('ANGEL '))).toBe(true);
    for (const text of spoken('GEN')) expect(text in keptLines, text).toBe(text in lines);
    const unknown = { 'Who knows?': { file: '000000000000.mp3', ms: 1 } };
    expect(keptClips(LINES, unknown, ORDINARY, CLIP_BOOKS)).toEqual(unknown);
  });

  it('are whole in a build that includes John', () => {
    expect(keptClips(VERSES, verses, NO_BOOKS, CLIP_BOOKS)).toEqual(verses);
    expect(keptClips(LINES, lines, NO_BOOKS, CLIP_BOOKS)).toEqual(lines);
  });
});
