/**
 * Builds the online review page: a private Claude page where two people read, hear and note every
 * verse, question and answer (docs/big-projects-plan.md, "Online review page").
 *
 *   npx vite-node scripts/content/build_online_review.ts jhn
 *
 * Writes dist-review/: index.html (from online-review/index.html), passages.json, and for each
 * passage <id>.json with its lines and <id>.mp3 with all its clips one after another. The page
 * cuts a clip out by the bytes in the JSON, so the whole of John is about 200 files, not 3,500.
 */
import { copyFileSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { ENCOUNTERS } from '../../src/content';
import {
  clipKey,
  findLineClip,
  spokenPrompt,
  type ClipManifest,
  type LineManifest,
} from '../../src/core/audio/narrationClips';

const ROOT = resolve(__dirname, '../..');
const OUT = join(ROOT, 'dist-review');
const AUDIO = join(ROOT, 'src/assets/narration');
const readJson = (file: string): unknown => JSON.parse(readFileSync(join(AUDIO, file), 'utf8'));
const verseClips = readJson('manifest.json') as ClipManifest;
const lineClips = readJson('lines.json') as LineManifest;

// A passage id, or the start of one for a whole book: jhn.
const ids = process.argv.slice(2).filter((a) => /^[a-z0-9]{3}(-\d{3})?$/.test(a));
const wanted = (e: { id: string }, a: string): boolean => e.id === a || e.id.startsWith(`${a}-`);
const chosen = ENCOUNTERS.filter((e) => ids.some((a) => wanted(e, a)));
const unknown = ids.filter((a) => !chosen.some((e) => wanted(e, a)));
if (ids.length === 0 || unknown.length > 0) {
  console.error(unknown.length ? `No such passage: ${unknown.join(', ')}` : 'Name the passages.');
  process.exit(1);
}

rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT);
let silent = 0;
for (const e of chosen) {
  const parts: Buffer[] = [];
  const at = new Map<string, [number, number]>();
  let size = 0;
  /** [first byte, length] of a clip in the passage's mp3, or null when nothing is recorded. */
  const clip = (file: string | undefined): [number, number] | null => {
    if (!file) {
      silent++;
      return null;
    }
    const known = at.get(file);
    if (known) return known;
    const bytes = readFileSync(join(AUDIO, file));
    const place: [number, number] = [size, bytes.length];
    parts.push(bytes);
    size += bytes.length;
    at.set(file, place);
    return place;
  };
  const line = (text: string) => {
    const found = findLineClip(lineClips, text);
    return clip(found && `lines/${found.file}`);
  };
  const sections = e.sections.map((s, i) => ({
    reference: s.reference,
    foe: s.foe.name,
    verses: s.verses.map((v) => {
      const found = verseClips[clipKey(e.book, v.ref)];
      const key = `verse ${e.book} ${v.ref}`;
      return {
        key,
        ref: v.ref,
        text: v.text,
        clip: clip(found?.text === v.text ? found.file : undefined),
      };
    }),
    questions: e.questions
      .filter((q) => q.section === i + 1)
      .map((q) => ({
        key: `${q.id} prompt`,
        text: q.prompt,
        clip: line(spokenPrompt(q)),
        choices: q.choices.map((text, n) => ({
          key: `${q.id} choice ${n}`,
          text,
          right: n === q.answerIndex,
          clip: line(text),
        })),
      })),
  }));
  writeFileSync(join(OUT, `${e.id}.json`), JSON.stringify({ sections }, null, 1));
  writeFileSync(join(OUT, `${e.id}.mp3`), Buffer.concat(parts));
  console.log(`${e.id}  ${at.size} clips, ${(size / 1e6).toFixed(2)} MB`);
}
const list = chosen.map((e) => ({ id: e.id, title: e.title, reference: e.reference }));
writeFileSync(join(OUT, 'passages.json'), JSON.stringify(list, null, 1));
copyFileSync(join(__dirname, 'online-review/index.html'), join(OUT, 'index.html'));
console.log(`${chosen.length} passages in dist-review/, ${silent} lines without a recording`);
