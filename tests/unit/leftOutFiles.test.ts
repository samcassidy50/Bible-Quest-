import { readdirSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ENCOUNTERS, TRIALS } from '../../src/content';
import lines from '../../src/assets/narration/lines.json';
import {
  findLineClip,
  spokenFeedback,
  spokenPrompt,
  type LineManifest,
} from '../../src/core/audio/narrationClips';
import { planRun } from '../../src/core/caveRun/caveRun';
import { NO_BOOKS, leftOutBooks } from '../../src/core/content/hiddenBooks';
import { isLeftOut, lineClipBooks } from '../../src/core/content/leftOutFiles';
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
const leftOut = FILES.filter((f) => isLeftOut(f, ORDINARY, CLIP_BOOKS));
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
    expect(isLeftOut('src/assets/narration/lines/000000000000.mp3', ORDINARY, CLIP_BOOKS)).toBe(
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
      expect(isLeftOut(file, ORDINARY, CLIP_BOOKS), file).toBe(true);
      expect(isLeftOut(file.replace('jhn', 'gen'), ORDINARY, CLIP_BOOKS), file).toBe(false);
    }
  });

  it('keeps everything else: all monster art and all Genesis and shared files', () => {
    expect(matching(/^src\/assets\/(foes|sfx\/foes)\//).length).toBeGreaterThan(0);
    const own =
      /^content\/(encounters\/john\/|plans\/JHN|source\/retelling\/JHN)|^src\/assets\/(narration\/(JHN-|lines\/)|map\/john-)/;
    expect(leftOut.filter((f) => !own.test(f))).toEqual([]);
  });

  it('leaves nothing out of a build that includes John', () => {
    expect(FILES.filter((f) => isLeftOut(f, NO_BOOKS, CLIP_BOOKS))).toEqual([]);
  });
});
