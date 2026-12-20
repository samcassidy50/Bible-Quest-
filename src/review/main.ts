/**
 * Content review page (dev only: `npm run dev`, then open /review.html).
 *
 * Lists every passage, verse, question and answer with play buttons for the recorded narration,
 * and lets a reviewer type new wording or notes next to each line. Edits are saved to
 * content/review/edits.json through the dev server (vite.config.ts), with a copy in this
 * browser's storage. Nothing here changes the game's content:
 * scripts/content/apply_review_edits.ts applies the edits (the /retell skill runs it).
 */
import { BIBLE, ENCOUNTERS } from '../content';
import {
  clipKey,
  findLineClip,
  spokenFeedback,
  spokenPrompt,
  type ClipManifest,
  type LineManifest,
} from '../core/audio/narrationClips';
import type { Encounter, Question } from '../core/content/types';
import clipManifestJson from '../assets/narration/manifest.json';
import lineManifestJson from '../assets/narration/lines.json';

const clipManifest = clipManifestJson as ClipManifest;
const lineManifest = lineManifestJson as LineManifest;

const VERSE_URLS = import.meta.glob('../assets/narration/*.mp3', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;
const LINE_URLS = import.meta.glob('../assets/narration/lines/*.mp3', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;

// ---------------------------------------------------------------------------------------------
// Edits file

/** One proposed change. `original` is the text when the edit was made, to spot later drift. */
interface EditEntry {
  original: string;
  revised?: string;
  note?: string;
}

/**
 * content/review/edits.json. Keys of `edits`:
 *   "verse GEN 1:1"            a verse of the retelling
 *   "gen-002-q1 prompt"        a question's prompt
 *   "gen-002-q1 choice 0"      an answer choice (0-based, file order)
 *   "gen-002-q1 highlight"     the verse phrase shown after a wrong answer
 * `reviewed` maps an encounter id to true once its passage has been read through.
 */
interface EditsFile {
  version: 1;
  updatedAt?: string;
  reviewed: Record<string, boolean>;
  edits: Record<string, EditEntry>;
}

const STORAGE_KEY = 'bible-quest-review-edits';
let state: EditsFile = { version: 1, reviewed: {}, edits: {} };

function isEditsFile(v: unknown): v is EditsFile {
  return typeof v === 'object' && v !== null && 'edits' in v && 'reviewed' in v;
}

async function loadEdits(): Promise<void> {
  try {
    const res = await fetch('/__review/edits');
    const parsed: unknown = res.ok ? await res.json() : null;
    if (isEditsFile(parsed)) {
      state = parsed;
      return;
    }
  } catch {
    // Dev server endpoint unavailable: fall back to this browser's copy.
  }
  try {
    const parsed: unknown = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? 'null');
    if (isEditsFile(parsed)) state = parsed;
  } catch {
    // Nothing stored.
  }
}

const saveStatus = document.getElementById('save-status') as HTMLElement;
let saveTimer: number | undefined;

function scheduleSave(): void {
  saveStatus.textContent = 'Saving…';
  window.clearTimeout(saveTimer);
  saveTimer = window.setTimeout(() => {
    saveTimer = undefined;
    void save();
  }, 500);
}

// Closing or reloading the tab during the half-second wait must not lose the last keystrokes:
// save at once, with a request that outlives the page.
window.addEventListener('pagehide', () => {
  if (saveTimer === undefined) return;
  window.clearTimeout(saveTimer);
  saveTimer = undefined;
  void save(true);
});

async function save(leaving = false): Promise<void> {
  state.updatedAt = new Date().toISOString();
  const body = JSON.stringify(state, null, 2);
  localStorage.setItem(STORAGE_KEY, body);
  try {
    // Browsers refuse a keepalive request over 64 KB; a bigger file goes as a plain one.
    const keepalive = leaving && new Blob([body]).size < 60_000;
    const res = await fetch('/__review/edits', { method: 'PUT', body, keepalive });
    if (!res.ok) throw new Error(String(res.status));
    saveStatus.textContent = `Saved ${new Date().toLocaleTimeString()} to content/review/edits.json`;
  } catch {
    saveStatus.textContent = 'Kept in this browser only (dev server not reachable) — use Download';
  }
}

function setEdit(key: string, original: string, patch: Partial<EditEntry>): void {
  const entry: EditEntry = { ...(state.edits[key] ?? { original }), ...patch, original };
  if (entry.revised === undefined || entry.revised === original) delete entry.revised;
  if (!entry.note?.trim()) delete entry.note;
  if (entry.revised === undefined && entry.note === undefined) delete state.edits[key];
  else state.edits[key] = entry;
  scheduleSave();
  refresh();
}

// ---------------------------------------------------------------------------------------------
// Audio

let playing: { audio: HTMLAudioElement; button: HTMLButtonElement } | null = null;

function stopAudio(): void {
  if (!playing) return;
  playing.audio.pause();
  playing.audio.onended = null;
  playing.button.classList.remove('playing');
  playing.button.textContent = '▶';
  playing = null;
}

/** Plays the clips in order; pressing the same button again stops it. */
function playQueue(urls: readonly string[], button: HTMLButtonElement): void {
  const wasThis = playing?.button === button;
  stopAudio();
  if (wasThis || urls.length === 0) return;
  let i = 0;
  const next = (): void => {
    const url = urls[i++];
    if (url === undefined) {
      stopAudio();
      return;
    }
    const audio = new Audio(url);
    playing = { audio, button };
    audio.onended = next;
    // A clip that fails after another button took over must not stop that one.
    void audio.play().catch(() => playing?.audio === audio && stopAudio());
  };
  button.classList.add('playing');
  button.textContent = '■';
  next();
}

function playButton(urls: readonly string[], title: string): HTMLButtonElement {
  const b = el('button', 'play', '▶');
  b.type = 'button';
  b.title = urls.length ? `Play: ${title}` : `No recording: ${title}`;
  b.disabled = urls.length === 0;
  b.addEventListener('click', (e) => {
    e.preventDefault(); // inside a <summary>, don't open/close it
    e.stopPropagation();
    playQueue(urls, b);
  });
  return b;
}

function verseClip(book: string, ref: string, text: string): { url?: string; stale: boolean } {
  const entry = clipManifest[clipKey(book, ref)];
  if (!entry) return { stale: false };
  return { url: VERSE_URLS[`../assets/narration/${entry.file}`], stale: entry.text !== text };
}

function lineUrl(text: string): string | undefined {
  const entry = findLineClip(lineManifest, text);
  return entry && LINE_URLS[`../assets/narration/lines/${entry.file}`];
}

// ---------------------------------------------------------------------------------------------
// DOM helpers

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className = '',
  text = '',
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function autosize(t: HTMLTextAreaElement): void {
  if (!t.offsetParent) return; // hidden: sized when its passage opens
  t.style.height = 'auto';
  t.style.height = `${t.scrollHeight + 2}px`;
}

/**
 * One editable line: play button, label, the text (type to change it), and an optional note.
 * Shows the original underneath once changed, with a link to revert.
 */
function editableLine(
  key: string,
  original: string,
  opts: { label: string; urls?: readonly string[]; warn?: string; className?: string },
): HTMLElement {
  const item = el('div', `item ${opts.className ?? ''}`);
  item.dataset.key = key;
  item.dataset.search = original.toLowerCase();
  const entry = state.edits[key];

  item.append(
    opts.urls ? playButton(opts.urls, original) : el('span'),
    el('span', 'ref', opts.label),
  );

  const text = el('textarea', 'text');
  text.rows = 1;
  text.spellcheck = true;
  text.value = entry?.revised ?? original;
  text.addEventListener('input', () => {
    autosize(text);
    setEdit(key, original, { revised: text.value });
  });
  item.append(text);

  const was = el('div', 'original');
  item.append(was);

  const tools = el('div', 'tools');
  const noteLink = el('button', 'link', '+ note');
  const revert = el('button', 'link', 'revert');
  noteLink.type = revert.type = 'button';
  tools.append(noteLink, revert);
  if (opts.warn) tools.append(el('span', 'warn', opts.warn));
  if (entry && entry.original !== original) {
    tools.append(el('span', 'warn', 'The game text changed after this edit was made'));
  }
  item.append(tools);

  const note = el('textarea', 'note');
  note.rows = 1;
  note.placeholder = 'Note for this line (why it should change, questions…)';
  note.value = entry?.note ?? '';
  note.addEventListener('input', () => {
    autosize(note);
    setEdit(key, original, { note: note.value });
  });
  item.append(note);

  const sync = (): void => {
    const e = state.edits[key];
    const changed = e?.revised !== undefined;
    const hasNote = Boolean(e?.note);
    item.classList.toggle('edited', changed || hasNote);
    revert.classList.toggle('hidden', !changed);
    was.classList.toggle('hidden', !changed);
    was.replaceChildren(el('span', '', 'was: '), el('s', '', original));
    note.classList.toggle('hidden', !hasNote && document.activeElement !== note);
    noteLink.classList.toggle('hidden', !note.classList.contains('hidden'));
  };
  noteLink.addEventListener('click', () => {
    note.classList.remove('hidden');
    noteLink.classList.add('hidden');
    note.focus();
    autosize(note);
  });
  note.addEventListener('blur', sync);
  revert.addEventListener('click', () => {
    text.value = original;
    autosize(text);
    setEdit(key, original, { revised: original });
  });
  syncers.push(sync);
  sync();
  return item;
}

/** Re-run after any edit: line highlights, badges and counts. */
const syncers: (() => void)[] = [];

// ---------------------------------------------------------------------------------------------
// Page

function questionView(e: Encounter, q: Question): HTMLElement {
  const box = el('details', 'q');
  box.dataset.id = q.id;
  const summary = el('summary');
  const promptText = el('span', 'q-prompt', q.prompt);
  const promptUrl = lineUrl(spokenPrompt(q));
  summary.append(
    playButton(promptUrl ? [promptUrl] : [], spokenPrompt(q)),
    promptText,
    el('span', 'chip', q.type === 'true_false' ? 'true / false' : 'multiple choice'),
  );
  if (q.difficulty) summary.append(el('span', 'chip', q.difficulty));
  summary.append(el('span', 'enc-id', q.id));
  box.append(summary);

  const body = el('div', 'q-body');
  const promptLine = editableLine(`${q.id} prompt`, q.prompt, {
    label: 'Q',
    urls: promptUrl ? [promptUrl] : [],
    warn: promptUrl ? undefined : 'no recording',
  });
  promptLine.querySelector('textarea.text')?.addEventListener('input', (ev) => {
    promptText.textContent = (ev.target as HTMLTextAreaElement).value;
  });
  body.append(el('h4', '', 'Question'), promptLine, el('h4', '', 'Answers'));

  q.choices.forEach((choice, i) => {
    const url = lineUrl(choice);
    const correct = i === q.answerIndex;
    body.append(
      editableLine(`${q.id} choice ${i}`, choice, {
        label: correct ? `✓ ${'ABCD'[i]}` : `${'ABCD'[i]}`,
        urls: url ? [url] : [],
        warn: url ? undefined : 'no recording',
        className: `choice${correct ? ' correct' : ''}`,
      }),
    );
  });

  body.append(
    el('h4', '', 'Verse phrase shown after a wrong answer'),
    editableLine(`${q.id} highlight`, q.highlight, { label: '“…”' }),
  );

  const feedback = spokenFeedback(q);
  const feedbackUrl = lineUrl(feedback);
  const fb = el('div', 'feedback item');
  fb.append(
    playButton(feedbackUrl ? [feedbackUrl] : [], feedback),
    el('span', 'ref', 'said'),
    el('div', 'static-line muted', `After a wrong answer the voice says: “${feedback}”`),
  );
  body.append(fb);
  box.append(body);
  box.addEventListener('toggle', () => box.querySelectorAll('textarea').forEach(autosize));
  box.dataset.section = String(q.section);
  box.dataset.encounter = e.id;
  return box;
}

function encounterView(e: Encounter): HTMLElement {
  const box = el('details', 'enc');
  box.dataset.id = e.id;
  const summary = el('summary');
  const editedBadge = el('span', 'badge hidden');
  const reviewedBadge = el('span', 'badge done hidden', '✓ reviewed');
  summary.append(
    el('span', 'enc-id', e.id),
    el('span', 'enc-title', e.title),
    el('span', 'muted', e.reference),
    el('span', 'spacer'),
    editedBadge,
    reviewedBadge,
    el('span', 'muted', `${e.verses.length} verses · ${e.questions.length} questions`),
  );
  box.append(summary);

  const body = el('div', 'enc-body');
  const reviewed = el('label', 'reviewed');
  const check = el('input');
  check.type = 'checkbox';
  check.checked = Boolean(state.reviewed[e.id]);
  check.addEventListener('change', () => {
    if (check.checked) state.reviewed[e.id] = true;
    else delete state.reviewed[e.id];
    scheduleSave();
    refresh();
  });
  reviewed.append(check, document.createTextNode(' I have reviewed this passage'));
  body.append(reviewed);

  e.sections.forEach((s, i) => {
    const n = i + 1;
    const section = el('div', 'section');
    const head = el('div', 'section-head');
    const clips = s.verses
      .map((v) => verseClip(e.book, v.ref, v.text).url)
      .filter((u) => u !== undefined);
    head.append(
      playButton(clips, `section ${n}`),
      el('h3', '', `Section ${n} · ${s.reference}`),
      el('span', 'muted', `then fight: ${s.foe.name}`),
    );
    section.append(head, el('h4', '', 'Verses'));
    for (const v of s.verses) {
      const clip = verseClip(e.book, v.ref, v.text);
      section.append(
        editableLine(`verse ${e.book} ${v.ref}`, v.text, {
          label: v.ref,
          urls: clip.url ? [clip.url] : [],
          warn: !clip.url ? 'no recording' : clip.stale ? 'recording is out of date' : undefined,
          className: 'verse',
        }),
      );
    }
    const qs = e.questions.filter((q) => q.section === n);
    section.append(el('h4', '', `Questions (${qs.length})`));
    for (const q of qs) section.append(questionView(e, q));
    body.append(section);
  });

  box.append(body);
  box.addEventListener('toggle', () => box.querySelectorAll('textarea').forEach(autosize));
  syncers.push(() => {
    const n = box.querySelectorAll('.item.edited').length;
    editedBadge.textContent = `${n} edited`;
    editedBadge.classList.toggle('hidden', n === 0);
    reviewedBadge.classList.toggle('hidden', !state.reviewed[e.id]);
    box.querySelectorAll<HTMLElement>('details.q').forEach((q) => {
      q.classList.toggle('edited', q.querySelector('.item.edited') !== null);
    });
  });
  return box;
}

/** Verses of the retelling that no passage reads yet (still worth reviewing). */
function unusedVersesView(): HTMLElement | null {
  const used = new Set(ENCOUNTERS.flatMap((e) => e.verses.map((v) => `${e.book} ${v.ref}`)));
  const rest = [...BIBLE].flatMap(([book, verses]) =>
    [...verses]
      .filter(([ref]) => !used.has(`${book} ${ref}`))
      .map(([ref, text]) => [book, ref, text] as const),
  );
  if (rest.length === 0) return null;
  const box = el('details', 'enc');
  const summary = el('summary');
  summary.append(
    el('span', 'enc-title', 'Verses not in any passage yet'),
    el('span', 'spacer'),
    el('span', 'muted', `${rest.length} verses`),
  );
  const body = el('div', 'enc-body section');
  for (const [book, ref, text] of rest) {
    const clip = verseClip(book, ref, text);
    body.append(
      editableLine(`verse ${book} ${ref}`, text, {
        label: `${book} ${ref}`,
        urls: clip.url ? [clip.url] : [],
        warn: !clip.url ? 'no recording' : clip.stale ? 'recording is out of date' : undefined,
        className: 'verse',
      }),
    );
  }
  box.append(summary, body);
  box.addEventListener('toggle', () => box.querySelectorAll('textarea').forEach(autosize));
  return box;
}

const counts = document.getElementById('counts') as HTMLElement;
const search = document.getElementById('search') as HTMLInputElement;
const onlyEdited = document.getElementById('only-edited') as HTMLInputElement;
const app = document.getElementById('app') as HTMLElement;

function refresh(): void {
  for (const s of syncers) s();
  const changed = Object.values(state.edits).filter((x) => x.revised !== undefined).length;
  const notes = Object.values(state.edits).filter((x) => x.note).length;
  const reviewed = ENCOUNTERS.filter((e) => state.reviewed[e.id]).length;
  counts.textContent = `${changed} changed · ${notes} notes · ${reviewed}/${ENCOUNTERS.length} passages reviewed`;
}

/** Search and "edited only": hide lines and questions that don't match, open what does. */
function applyFilter(): void {
  const query = search.value.trim().toLowerCase();
  const edited = onlyEdited.checked;
  const active = query !== '' || edited;
  const itemMatches = (item: HTMLElement): boolean => {
    const value = item.querySelector<HTMLTextAreaElement>('textarea.text')?.value ?? '';
    const textHit = !query || `${item.dataset.search} ${value.toLowerCase()}`.includes(query);
    return textHit && (!edited || item.classList.contains('edited'));
  };
  app.querySelectorAll<HTMLDetailsElement>('details.enc').forEach((enc) => {
    let any = false;
    enc.querySelectorAll<HTMLElement>('.section').forEach((section) => {
      let sectionAny = false;
      section.querySelectorAll<HTMLElement>(':scope > .item').forEach((item) => {
        const hit = !active || itemMatches(item);
        item.classList.toggle('hidden', !hit);
        sectionAny ||= hit;
      });
      section.querySelectorAll<HTMLDetailsElement>('details.q').forEach((q) => {
        const items = [...q.querySelectorAll<HTMLElement>('.item[data-key]')];
        const hit = !active || items.some(itemMatches);
        q.classList.toggle('hidden', !hit);
        if (active && hit) q.open = true;
        sectionAny ||= hit;
      });
      section.classList.toggle('hidden', !sectionAny);
      any ||= sectionAny;
    });
    enc.classList.toggle('hidden', !any);
    if (active && any) enc.open = true;
  });
  app.querySelectorAll('textarea').forEach(autosize);
}

function download(): void {
  const blob = new Blob([JSON.stringify(state, null, 2) + '\n'], { type: 'application/json' });
  const a = el('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'bible-quest-review-edits.json';
  a.click();
  URL.revokeObjectURL(a.href);
}

async function start(): Promise<void> {
  await loadEdits();
  for (const e of ENCOUNTERS) app.append(encounterView(e));
  const unused = unusedVersesView();
  if (unused) app.append(unused);
  refresh();
  saveStatus.textContent = 'Edits save to content/review/edits.json';

  let filterTimer: number | undefined;
  search.addEventListener('input', () => {
    window.clearTimeout(filterTimer);
    filterTimer = window.setTimeout(applyFilter, 200);
  });
  onlyEdited.addEventListener('change', applyFilter);
  document.getElementById('expand-all')?.addEventListener('click', () => {
    app.querySelectorAll<HTMLDetailsElement>('details').forEach((d) => (d.open = true));
    app.querySelectorAll('textarea').forEach(autosize);
  });
  document.getElementById('collapse-all')?.addEventListener('click', () => {
    app.querySelectorAll<HTMLDetailsElement>('details').forEach((d) => (d.open = false));
  });
  document.getElementById('download')?.addEventListener('click', download);
}

void start();
