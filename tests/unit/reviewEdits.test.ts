import { describe, expect, it } from 'vitest';
import {
  applyReviewEdits,
  parseEditKey,
  replaceVerse,
  type ContentStore,
  type EditTarget,
  type ReviewEditsFile,
} from '../../src/core/content/reviewEdits';

const keyOf = (t: EditTarget) =>
  t.kind === 'verse'
    ? `verse ${t.book} ${t.ref}`
    : t.kind === 'choice'
      ? `${t.questionId} choice ${t.index}`
      : `${t.questionId} ${t.kind}`;

/** An in-memory store keyed like edits.json. */
function store(content: Record<string, string>): ContentStore & { content: typeof content } {
  return {
    content,
    get: (t) => content[keyOf(t)],
    set: (t, text) => {
      content[keyOf(t)] = text;
    },
  };
}

const file = (edits: ReviewEditsFile['edits']): ReviewEditsFile => ({
  version: 1,
  reviewed: { 'gen-001': true },
  edits,
});

describe('parseEditKey', () => {
  it('reads every key the review page writes', () => {
    expect(parseEditKey('verse GEN 1:1')).toEqual({ kind: 'verse', book: 'GEN', ref: '1:1' });
    expect(parseEditKey('verse 1SA 3:10')).toEqual({ kind: 'verse', book: '1SA', ref: '3:10' });
    expect(parseEditKey('gen-002-q1 prompt')).toEqual({ kind: 'prompt', questionId: 'gen-002-q1' });
    expect(parseEditKey('gen-002-q1 highlight')).toEqual({
      kind: 'highlight',
      questionId: 'gen-002-q1',
    });
    expect(parseEditKey('gen-002-q1 choice 3')).toEqual({
      kind: 'choice',
      questionId: 'gen-002-q1',
      index: 3,
    });
    expect(parseEditKey('verse Genesis 1:1')).toBeNull();
    expect(parseEditKey('gen-002-q1 answer')).toBeNull();
  });
});

describe('applyReviewEdits', () => {
  it('applies an edit made against the current text and drops it from the file', () => {
    const s = store({ 'verse GEN 1:1': 'Old words.' });
    const r = applyReviewEdits(
      file({ 'verse GEN 1:1': { original: 'Old words.', revised: ' New words. ' } }),
      s,
    );
    expect(s.content['verse GEN 1:1']).toBe('New words.');
    expect(r.applied).toEqual(['verse GEN 1:1']);
    expect(r.file.edits).toEqual({});
    expect(r.file.reviewed).toEqual({ 'gen-001': true });
  });

  it('leaves an edit alone when the text changed since it was made', () => {
    const s = store({ 'gen-002-q1 prompt': 'Changed since.' });
    const edit = { original: 'What then?', revised: 'What next?' };
    const r = applyReviewEdits(file({ 'gen-002-q1 prompt': edit }), s);
    expect(s.content['gen-002-q1 prompt']).toBe('Changed since.');
    expect(r.stale).toEqual([
      { key: 'gen-002-q1 prompt', original: 'What then?', current: 'Changed since.' },
    ]);
    expect(r.file.edits['gen-002-q1 prompt']).toEqual(edit);
  });

  it('counts an edit someone already made by hand as done', () => {
    const s = store({ 'gen-002-q1 choice 0': 'Sky' });
    const r = applyReviewEdits(
      file({ 'gen-002-q1 choice 0': { original: 'Heaven', revised: 'Sky' } }),
      s,
    );
    expect(r.applied).toEqual([]);
    expect(r.stale).toEqual([]);
    expect(r.file.edits).toEqual({});
  });

  it('keeps notes, now against the new text, until someone acts on them', () => {
    const s = store({ 'verse GEN 1:2': 'Before.', 'gen-002-q1 highlight': 'the sky' });
    const r = applyReviewEdits(
      file({
        'verse GEN 1:2': { original: 'Before.', revised: 'After.', note: 'Also check 1:3' },
        'gen-002-q1 highlight': { original: 'the sky', note: 'too short' },
        // An unchanged revision or an empty note is no edit at all.
        'gen-002-q1 prompt': { original: 'Same', revised: 'Same', note: '  ' },
      }),
      { ...s, get: (t) => s.get(t) ?? (t.kind === 'prompt' ? 'Same' : undefined) },
    );
    expect(r.notes).toEqual([
      { key: 'verse GEN 1:2', note: 'Also check 1:3', text: 'After.' },
      { key: 'gen-002-q1 highlight', note: 'too short', text: 'the sky' },
    ]);
    expect(r.file.edits).toEqual({
      'verse GEN 1:2': { original: 'After.', note: 'Also check 1:3' },
      'gen-002-q1 highlight': { original: 'the sky', note: 'too short' },
    });
  });

  it('reports keys that point at nothing and keeps them', () => {
    const r = applyReviewEdits(
      file({
        'verse GEN 9:99': { original: 'x', revised: 'y' },
        'something else': { original: 'x', revised: 'y' },
      }),
      store({}),
    );
    expect(r.missing).toEqual(['verse GEN 9:99', 'something else']);
    expect(Object.keys(r.file.edits)).toHaveLength(2);
  });
});

describe('replaceVerse', () => {
  const vpl = 'GEN 1:1 One.\nGEN 1:10 Ten.\nEXO 1:1 Other book.\n';

  it('replaces exactly the named verse', () => {
    expect(replaceVerse(vpl, 'GEN', '1:1', 'Uno.')).toBe(
      'GEN 1:1 Uno.\nGEN 1:10 Ten.\nEXO 1:1 Other book.\n',
    );
    expect(replaceVerse(vpl, 'EXO', '1:1', 'Changed.')).toContain('EXO 1:1 Changed.');
  });

  it('returns null for a verse that is not there', () => {
    expect(replaceVerse(vpl, 'GEN', '2:1', 'x')).toBeNull();
  });
});
