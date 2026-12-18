import { readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  clipKey,
  findClip,
  findIntroClip,
  findLineClip,
  spokenFeedback,
  spokenPrompt,
  type ClipManifest,
  type LineManifest,
  findAngelClip,
} from '../../src/core/audio/narrationClips';
import manifest from '../../src/assets/narration/manifest.json';
import lines from '../../src/assets/narration/lines.json';
import { ENCOUNTERS } from '../../src/content';
import { ANGEL_LINES } from '../../src/core/angel/angelLines';
import { REVIVE_PRAYER } from '../../src/core/content/prayer';
import { introSpokenLines } from '../../src/core/intro/introScript';

const NARRATION = resolve(__dirname, '../../src/assets/narration');
/** Every recorded file, listed once: thousands of existsSync calls made the line test time out. */
const verseFiles = new Set(readdirSync(NARRATION));
const lineFiles = new Set(readdirSync(resolve(NARRATION, 'lines')));

describe('narration clips', () => {
  const m: ClipManifest = {
    'GEN 1:1': { file: 'GEN-1-1.mp3', text: 'In the beginning.', ms: 2000 },
  };

  it('finds the clip for a verse whose text matches', () => {
    expect(clipKey('GEN', '1:1')).toBe('GEN 1:1');
    expect(findClip(m, 'GEN', '1:1', 'In the beginning.')?.file).toBe('GEN-1-1.mp3');
  });

  it('ignores a clip recorded for different text, and missing verses', () => {
    expect(findClip(m, 'GEN', '1:1', 'In the beginning, God.')).toBeUndefined();
    expect(findClip(m, 'GEN', '1:2', 'Anything')).toBeUndefined();
  });

  it('has an up-to-date recording of every verse the game reads (re-run scripts/audio/narrate.py)', () => {
    const recorded = manifest as ClipManifest;
    for (const e of ENCOUNTERS)
      for (const v of e.verses) {
        const clip = findClip(recorded, e.book, v.ref, v.text);
        expect(clip, `${e.id} ${v.ref}`).toBeDefined();
        expect(verseFiles.has(clip!.file), clip!.file).toBe(true);
        expect(clip!.ms).toBeGreaterThan(1000);
      }
  });

  it('finds question lines by their exact text only', () => {
    const l: LineManifest = { 'The garden': { file: 'a.mp3', ms: 900 } };
    expect(findLineClip(l, 'The garden')?.file).toBe('a.mp3');
    expect(findLineClip(l, 'the garden')).toBeUndefined();
    expect(findLineClip(l, 'toString')).toBeUndefined();
  });

  it('has an up-to-date recording of every question and answer read aloud (re-run narrate.py)', () => {
    const recorded = lines as LineManifest;
    for (const e of ENCOUNTERS)
      for (const q of e.questions) {
        for (const text of [spokenPrompt(q), ...q.choices, spokenFeedback(q)]) {
          const clip = findLineClip(recorded, text);
          expect(clip, `${q.id}: ${text}`).toBeDefined();
          expect(lineFiles.has(clip!.file), clip!.file).toBe(true);
        }
      }
  });
});

describe('intro narration clips', () => {
  it('has an up-to-date recording of every line the angel says (re-run scripts/audio/narrate.py)', () => {
    const recorded = manifest as ClipManifest;
    for (const line of introSpokenLines()) {
      const clip = findIntroClip(recorded, line);
      expect(clip, line).toBeDefined();
      expect(verseFiles.has(clip!.file), clip!.file).toBe(true);
    }
  });
});

describe('finding a recorded line', () => {
  it('finds nothing for a line with no recording, or one recorded as something else', () => {
    const recorded = manifest as ClipManifest;
    const verse = recorded['GEN 1:1']!.text;
    for (const find of [findIntroClip, findAngelClip]) {
      expect(find(recorded, 'A line nobody recorded.')).toBeUndefined();
      expect(find(recorded, verse)).toBeUndefined();
    }
  });
});

describe('angel armor narration clips', () => {
  it('has an up-to-date recording of every armor line (re-run scripts/audio/narrate.py)', () => {
    const recorded = manifest as ClipManifest;
    for (const line of [...Object.values(ANGEL_LINES), ...REVIVE_PRAYER.phrases]) {
      const clip = findAngelClip(recorded, line);
      expect(clip, line).toBeDefined();
      expect(verseFiles.has(clip!.file), clip!.file).toBe(true);
    }
  });
});
