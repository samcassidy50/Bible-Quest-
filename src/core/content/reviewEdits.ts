/**
 * Applies the edits saved by the content review page (review.html → content/review/edits.json)
 * to the content itself. Pure: the files are reached through a {@link ContentStore}, so the
 * script (scripts/content/apply_review_edits.ts) can use the disk and tests an in-memory copy.
 *
 * An edit is applied only while the text still reads as it did when the reviewer made it
 * (`original`); otherwise it is reported as stale and left for a person to look at. Applied
 * edits leave edits.json, except that an edit's note stays (now against the new text) until
 * whoever acts on it removes it.
 */

/** One proposed change. `original` is the text when the edit was made. */
export interface ReviewEdit {
  original: string;
  revised?: string;
  note?: string;
}

/** content/review/edits.json (written by src/review/main.ts). */
export interface ReviewEditsFile {
  version: 1;
  updatedAt?: string;
  reviewed: Record<string, boolean>;
  edits: Record<string, ReviewEdit>;
  /** Online notes already brought in (note id → when it was written), so none comes back. */
  imported?: Record<string, string>;
}

/** What an edits.json key points at. */
export type EditTarget =
  | { kind: 'verse'; book: string; ref: string }
  | { kind: 'prompt' | 'highlight'; questionId: string }
  | { kind: 'choice'; questionId: string; index: number };

/**
 * `verse GEN 1:1`, `gen-002-q1 prompt`, `gen-002-q1 choice 0`, `gen-002-q1 highlight`; null for
 * anything else.
 */
export function parseEditKey(key: string): EditTarget | null {
  const verse = /^verse ([A-Z0-9]{3}) (\d+:\d+)$/.exec(key);
  if (verse) return { kind: 'verse', book: verse[1]!, ref: verse[2]! };
  const choice = /^(\S+) choice (\d+)$/.exec(key);
  if (choice) return { kind: 'choice', questionId: choice[1]!, index: Number(choice[2]) };
  const field = /^(\S+) (prompt|highlight)$/.exec(key);
  if (field) return { kind: field[2] as 'prompt' | 'highlight', questionId: field[1]! };
  return null;
}

/** Where the text an edit changes lives. `get` returns undefined when the target is gone. */
export interface ContentStore {
  get(target: EditTarget): string | undefined;
  set(target: EditTarget, text: string): void;
}

export interface ApplyReport {
  /** Keys whose revised text is now in the content. */
  applied: string[];
  /** Revised text that was not applied: the content changed since the edit was made. */
  stale: { key: string; original: string; current: string }[];
  /** Keys that point at nothing (unknown shape, or a verse or question that no longer exists). */
  missing: string[];
  /** Notes still waiting for someone to act on them, with the text they are about now. */
  notes: { key: string; note: string; text: string }[];
  /** edits.json as it should be saved afterwards. */
  file: ReviewEditsFile;
}

const clean = (s: string | undefined) => (s ?? '').trim();

export function applyReviewEdits(file: ReviewEditsFile, store: ContentStore): ApplyReport {
  const report: ApplyReport = {
    applied: [],
    stale: [],
    missing: [],
    notes: [],
    file: { ...file, reviewed: { ...file.reviewed }, edits: {} },
  };
  for (const [key, edit] of Object.entries(file.edits)) {
    const target = parseEditKey(key);
    const current = target ? store.get(target) : undefined;
    const revised = clean(edit.revised);
    const note = clean(edit.note);
    if (target === null || current === undefined) {
      report.missing.push(key);
      report.file.edits[key] = edit;
      continue;
    }
    let text = current;
    let keep: ReviewEdit | null = null;
    if (revised && revised !== edit.original) {
      if (current === revised) {
        // Already made by hand: nothing to write.
      } else if (current === edit.original) {
        store.set(target, revised);
        report.applied.push(key);
        text = revised;
      } else {
        report.stale.push({ key, original: edit.original, current });
        keep = edit;
      }
    }
    if (note) {
      report.notes.push({ key, note, text });
      keep ??= { original: text, note };
    }
    if (keep) report.file.edits[key] = keep;
  }
  return report;
}

/** Replaces one verse's text in verse-per-line source; null when the verse isn't there. */
export function replaceVerse(vpl: string, book: string, ref: string, text: string): string | null {
  const [ch, v] = ref.split(':').map(Number) as [number, number];
  let found = false;
  const out = vpl.split('\n').map((line) => {
    const m = /^([A-Z0-9]{3}) (\d+):(\d+) /.exec(line);
    if (!m || m[1] !== book || Number(m[2]) !== ch || Number(m[3]) !== v) return line;
    found = true;
    return `${m[0]}${text}`;
  });
  return found ? out.join('\n') : null;
}

/** One note from the online review page's database (scripts/content/online-review/index.html). */
export interface OnlineNote {
  id: string;
  key: string;
  text: string;
  original: string;
  /** When it was last written (ISO). */
  at: string;
}

/**
 * Adds the online page's notes to edits.json. Each version of a note comes in once: after someone
 * has acted on it and removed it here, importing again does not bring it back. Two reviewers'
 * notes on one line are kept as separate lines of its note.
 */
export function mergeOnlineNotes(
  file: ReviewEditsFile,
  notes: readonly OnlineNote[],
): { file: ReviewEditsFile; added: string[]; unknown: string[] } {
  const out = { ...file, edits: { ...file.edits }, imported: { ...file.imported } };
  const added: string[] = [];
  const unknown: string[] = [];
  for (const n of notes) {
    const text = clean(n.text);
    if (!text || out.imported[n.id] === n.at) continue;
    if (parseEditKey(n.key) === null) {
      unknown.push(n.key);
      continue;
    }
    const entry = out.edits[n.key] ?? { original: n.original };
    const lines = clean(entry.note);
    if (!lines.split('\n').includes(text))
      out.edits[n.key] = { ...entry, note: lines ? `${lines}\n${text}` : text };
    out.imported[n.id] = n.at;
    added.push(n.key);
  }
  return { file: out, added, unknown };
}
