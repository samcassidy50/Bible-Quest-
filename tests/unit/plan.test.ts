import { describe, expect, it } from 'vitest';
import {
  buildPlan,
  orderPlans,
  planErrors,
  plannedVerses,
  type Plan,
} from '../../src/core/content/plan';

const passage = (id: string, ref: string, extra: Record<string, unknown> = {}) => ({
  id,
  title: 'A title',
  passage: ref,
  summary: 'What happens.',
  ...extra,
});

const plan = (passages: unknown[], extra: Record<string, unknown> = {}) => ({
  book: 'EXO',
  passages,
  ...extra,
});

describe('buildPlan', () => {
  it('accepts a plan with gaps, flags and skipped stretches', () => {
    const p = buildPlan(
      plan(
        [
          passage('exo-001', 'EXO 1:1-7', { flags: ['list'] }),
          passage('exo-002', 'EXO 6:1-13,26-30', { cut: 'Family list of Levi', flags: ['list'] }),
        ],
        { skipped: [{ passage: 'EXO 6:14-25', reason: 'Family list', flags: ['list'] }] },
      ),
    );
    expect(p.passages).toHaveLength(2);
    expect(plannedVerses(p)).toEqual([
      ...[1, 2, 3, 4, 5, 6, 7].map((v) => `EXO 1:${v}`),
      ...[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 26, 27, 28, 29, 30].map((v) => `EXO 6:${v}`),
    ]);
  });

  it('lists schema problems by path', () => {
    expect(() => buildPlan(plan([passage('Exodus-1', 'EXO 1:1')]), 'EXO.json')).toThrow(
      /EXO\.json: invalid file[\s\S]*passages\.0\.id/,
    );
    expect(() => buildPlan(plan([{ ...passage('exo-001', 'EXO 1:1'), verses: [] }]))).toThrow(
      /Unrecognized key/,
    );
  });

  it('throws with every rule a plan breaks', () => {
    expect(() => buildPlan(plan([passage('gen-001', 'EXO 1:1')]), 'x.json')).toThrow(
      /x\.json:[\s\S]*should start with "exo-"/,
    );
  });
});

describe('planErrors', () => {
  const errors = (passages: unknown[], extra: Record<string, unknown> = {}) =>
    planErrors(plan(passages, { skipped: [], ...extra }) as Plan);

  it('checks the book, the ids and the passage references', () => {
    expect(planErrors({ book: 'XYZ', passages: [], skipped: [] })).toEqual(['unknown book "XYZ"']);
    expect(errors([passage('exo-001', 'GEN 1:1')])).toEqual([
      'exo-001: passage "GEN 1:1" is not in EXO',
    ]);
    expect(errors([passage('exo-001', 'EXO 1')])[0]).toMatch(/Invalid passage/);
    expect(errors([passage('exo-002', 'EXO 1:1'), passage('exo-002', 'EXO 1:2')])).toEqual([
      'exo-002: ids must count up through the plan',
    ]);
  });

  it('keeps passages in order and reads each verse once', () => {
    expect(errors([passage('exo-001', 'EXO 2:1'), passage('exo-002', 'EXO 1:1')])).toEqual([
      'exo-002: EXO 1:1 comes before the passage listed above it',
    ]);
    expect(errors([passage('exo-001', 'EXO 1:1-5'), passage('exo-002', 'EXO 1:5-9')])).toContain(
      'exo-002: verse EXO 1:5 is already in exo-001',
    );
    expect(
      errors([passage('exo-001', 'EXO 1:1-5')], {
        skipped: [{ passage: 'EXO 1:4-8', reason: 'list' }],
      }),
    ).toEqual([
      'skipped EXO 1:4-8: verse EXO 1:4 is already in exo-001',
      'skipped EXO 1:4-8: verse EXO 1:5 is already in exo-001',
    ]);
  });

  it('asks for a reason exactly when verses are left out', () => {
    expect(errors([passage('exo-001', 'EXO 6:1-13,26')])).toEqual([
      'exo-001: Exodus 6:1–13, 26 leaves verses out; say why in "cut"',
    ]);
    expect(errors([passage('exo-001', 'EXO 6:1-13', { cut: 'list' })])).toEqual([
      'exo-001: has a "cut" reason but leaves no verses out',
    ]);
  });
});

describe('orderPlans', () => {
  const p = (book: string) => ({ book, passages: [], skipped: [] }) as Plan;

  it('sorts plans by book order and refuses two for one book', () => {
    expect(orderPlans([p('LEV'), p('EXO')]).map((x) => x.book)).toEqual(['EXO', 'LEV']);
    expect(() => orderPlans([p('EXO'), p('EXO')])).toThrow(/Two plans for EXO/);
  });
});
