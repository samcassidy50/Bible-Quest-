/**
 * Applies the content review page's saved edits (content/review/edits.json) to the retelling
 * (content/source/retelling/*.txt) and the encounter questions (content/encounters/*\/*.json).
 * Rules in src/core/content/reviewEdits.ts: an edit is applied only while the text still reads as
 * it did when it was made; notes stay in edits.json for whoever acts on them.
 *
 *     npx vite-node scripts/content/apply_review_edits.ts             # apply and save
 *     npx vite-node scripts/content/apply_review_edits.ts --dry-run   # only report
 *
 * Afterwards: re-record narration (scripts/audio/narrate.py) and run `npm run validate:content`
 * (a changed verse can break a question's highlight or an orb word).
 */
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import * as prettier from 'prettier';
import {
  applyReviewEdits,
  replaceVerse,
  type ContentStore,
  type EditTarget,
  type ReviewEditsFile,
} from '../../src/core/content/reviewEdits';

const ROOT = join(import.meta.dirname, '..', '..');
const EDITS = join(ROOT, 'content/review/edits.json');
const RETELLING = join(ROOT, 'content/source/retelling');
const ENCOUNTERS = join(ROOT, 'content/encounters');
const dryRun = process.argv.includes('--dry-run');

interface QuestionJson {
  id: string;
  prompt: string;
  choices: string[];
  highlight: string;
}
interface EncounterJson {
  questions: QuestionJson[];
}

if (!existsSync(EDITS)) {
  console.log('No content/review/edits.json yet: nothing to apply.');
  process.exit(0);
}
const edits = JSON.parse(readFileSync(EDITS, 'utf8')) as ReviewEditsFile;

// Retelling: one text per book, edited in place.
const books = new Map<string, string>();
for (const f of readdirSync(RETELLING).filter((n) => n.endsWith('.txt')))
  books.set(f.slice(0, -4), readFileSync(join(RETELLING, f), 'utf8'));
const bookPath = (book: string) => join(RETELLING, `${book}.txt`);

// Encounters: every question by id, with the file it lives in.
const encounters = new Map<string, EncounterJson>();
const questions = new Map<string, { file: string; q: QuestionJson }>();
for (const f of readdirSync(ENCOUNTERS, { recursive: true, encoding: 'utf8' })) {
  if (!f.endsWith('.json')) continue;
  const file = join(ENCOUNTERS, f);
  const json = JSON.parse(readFileSync(file, 'utf8')) as EncounterJson;
  encounters.set(file, json);
  for (const q of json.questions) questions.set(q.id, { file, q });
}

const changed = new Set<string>();
const verseText = (book: string, ref: string): string | undefined => {
  const [ch, v] = ref.split(':');
  const line = books
    .get(book)
    ?.split('\n')
    .find((l) => l.startsWith(`${book} ${ch}:${v} `));
  return line?.slice(`${book} ${ch}:${v} `.length);
};

const store: ContentStore = {
  get(t: EditTarget) {
    if (t.kind === 'verse') return verseText(t.book, t.ref);
    const q = questions.get(t.questionId)?.q;
    if (!q) return undefined;
    return t.kind === 'choice' ? q.choices[t.index] : q[t.kind];
  },
  set(t: EditTarget, text: string) {
    if (t.kind === 'verse') {
      books.set(t.book, replaceVerse(books.get(t.book)!, t.book, t.ref, text)!);
      changed.add(bookPath(t.book));
      return;
    }
    const { file, q } = questions.get(t.questionId)!;
    if (t.kind === 'choice') q.choices[t.index] = text;
    else q[t.kind] = text;
    changed.add(file);
  },
};

const report = applyReviewEdits(edits, store);
const rel = (p: string) => relative(ROOT, p).replaceAll('\\', '/');

if (!dryRun) {
  for (const file of changed) {
    if (file.endsWith('.txt')) {
      writeFileSync(file, books.get(file.slice(RETELLING.length + 1, -4))!);
    } else {
      const options = { ...(await prettier.resolveConfig(file)), parser: 'json' };
      writeFileSync(
        file,
        await prettier.format(JSON.stringify(encounters.get(file), null, 2), options),
      );
    }
  }
  const out = { ...report.file, updatedAt: new Date().toISOString() };
  writeFileSync(EDITS, `${JSON.stringify(out, null, 2)}\n`);
}

const list = (title: string, lines: string[]) => {
  if (lines.length === 0) return;
  console.log(`\n${title} (${lines.length}):`);
  for (const l of lines) console.log(`  ${l}`);
};
console.log(dryRun ? 'Dry run: nothing written.' : 'Review edits applied.');
list('Applied', report.applied);
list(
  'Stale: the text changed after the edit was made, left in edits.json',
  report.stale.map(
    (s) =>
      `${s.key}\n    edit was made against: ${s.original}\n    text now reads:        ${s.current}`,
  ),
);
list('Point at nothing (left in edits.json)', report.missing);
list(
  'Notes to act on (remove each from edits.json once done)',
  report.notes.map((n) => `${n.key}: ${n.note}\n    text: ${n.text}`),
);
list('Files changed', [...changed].map(rel));
if (report.applied.length > 0)
  console.log(
    '\nNext: re-record narration (scripts/audio/narrate.py) and run npm run validate:content.',
  );
