import { describe, expect, it } from 'vitest';
import { ENCOUNTERS, TRIALS, getTrial } from '../../src/content';
import { TUNING } from '../../src/core/battle/tuning';
import {
  CaveRun,
  CLEAR_MOVE,
  OBSTACLES,
  caveChoices,
  planRun,
  type CaveTuning,
  type RunEvent,
} from '../../src/core/caveRun/caveRun';
import {
  CAVE_LIMITS,
  buildTrial,
  caveFitProblems,
  caveText,
  groupReference,
  questionsNeeded,
  validateTrial,
  validateTrials,
  type TrialFile,
} from '../../src/core/caveRun/trial';
import type { Question } from '../../src/core/content/types';
import { createRng } from '../../src/core/rng';

const T = TUNING.caveRun;

const q = (id: string, extra: Partial<Question> = {}): Question => ({
  id,
  type: 'multiple_choice',
  prompt: `Question ${id}?`,
  choices: ['Right', 'Wrong A', 'Wrong B', 'Wrong C'],
  answerIndex: 0,
  highlight: 'light',
  section: 1,
  ...extra,
});
const POOL = Array.from({ length: 8 }, (_, i) => q(`p-${i}`));

/** Ticks until a question is up and returns it. */
function nextQuestion(run: CaveRun) {
  for (let i = 0; i < 10_000 && run.phase !== 'question'; i++) run.tick(1);
  expect(run.phase).toBe('question');
  return run.current!;
}
const types = (events: RunEvent[]) => events.map((e) => e.type);
const wrongOf = (cq: { answerIndex: number; choices: readonly string[] }) =>
  (cq.answerIndex + 1) % cq.choices.length;

describe('cave run: what the voice reads', () => {
  it('gives true/false statements the lead-in the battle gives them', () => {
    const tf = q('tf', { type: 'true_false', prompt: 'It rained.', choices: ['True', 'False'] });
    const plan = planRun([tf, q('mc')], createRng(1));
    expect(plan.find((c) => c.id === 'tf')).toMatchObject({
      prompt: 'It rained.',
      spoken: 'True or false? It rained.',
    });
    expect(plan.find((c) => c.id === 'mc')!.spoken).toBe('Question mc?');
  });
});

describe('cave run: running up to an obstacle, then pausing for its question', () => {
  it('starts running toward the first obstacle, which is known from the start', () => {
    const run = new CaveRun({ questions: POOL, seed: 1 });
    expect(run).toMatchObject({ phase: 'running', correct: 0, missed: null });
    expect(run.current).not.toBeNull();
    expect(run.asked).toEqual([]);
    expect(run.obstacleProgress).toBe(0);
    expect(run.timeLeftMs).toBeNull();
    run.tick(T.approachMs / 2);
    expect(run.obstacleProgress).toBeCloseTo(0.5);
  });

  it('when the obstacle arrives the run pauses and its question shows, with the full time', () => {
    const run = new CaveRun({ questions: POOL, seed: 1 });
    const first = run.current!;
    expect(types(run.tick(T.approachMs - 1))).toEqual([]);
    expect(run.tick(1)).toEqual([{ type: 'question', question: first }]);
    expect(run.phase).toBe('question');
    expect(run.obstacleProgress).toBe(1);
    expect(run.timeLeftMs).toBe(T.questionMs);
    expect(run.asked).toEqual([first.id]);
  });

  it('a right answer clears the obstacle, then the hero runs toward the next', () => {
    const run = new CaveRun({ questions: POOL, seed: 2 });
    const cq = nextQuestion(run);
    expect(types(run.answer(cq.answerIndex))).toEqual(['correct']);
    expect(run).toMatchObject({ phase: 'clearing', correct: 1 });
    expect(run.obstacleProgress).toBe(1);
    const ev = run.tick(T.clearMs);
    expect(types(ev)).toEqual(['approach']);
    expect(run.phase).toBe('running');
    expect(run.current!.id).not.toBe(cq.id);
    expect(run.obstacleProgress).toBe(0);
  });

  it('a wrong answer ends the run, keeping what was missed', () => {
    const run = new CaveRun({ questions: POOL, seed: 3 });
    const cq = nextQuestion(run);
    expect(run.answer(wrongOf(cq))).toEqual([{ type: 'wrong', question: cq, chosen: wrongOf(cq) }]);
    expect(run.phase).toBe('missed');
    expect(run.missed).toEqual({ question: cq, chosen: wrongOf(cq) });
    expect(types(run.tick(T.missMs))).toEqual(['lost']);
    expect(run).toMatchObject({ phase: 'lost', done: true, current: null });
    expect(run.obstacleProgress).toBe(0);
    expect(run.answer(0)).toEqual([]);
    expect(run.tick(10_000)).toEqual([]);
  });

  it('ignores answers when no question is up, and after one is answered', () => {
    const run = new CaveRun({ questions: POOL, seed: 4 });
    expect(run.answer(0)).toEqual([]);
    const cq = nextQuestion(run);
    run.answer(cq.answerIndex);
    expect(run.answer(cq.answerIndex)).toEqual([]);
    expect(run.correct).toBe(1);
  });
});

describe('cave run: the timer', () => {
  it('counts down while the question is up; running out ends the run', () => {
    const run = new CaveRun({ questions: POOL, seed: 5 });
    const cq = nextQuestion(run);
    run.tick(T.questionMs / 2);
    expect(run.timeLeftMs).toBe(T.questionMs / 2);
    expect(run.tick(T.questionMs / 2)).toEqual([{ type: 'timeout', question: cq }]);
    expect(run.missed).toEqual({ question: cq, chosen: null });
    expect(types(run.tick(T.missMs))).toEqual(['lost']);
  });

  it('is generous: 10–12 seconds per question', () => {
    expect(T.questionMs).toBeGreaterThanOrEqual(10_000);
    expect(T.questionMs).toBeLessThanOrEqual(12_000);
  });

  it('slow mode: no time limit, the question waits', () => {
    const run = new CaveRun({ questions: POOL, seed: 6, slowMode: true });
    const cq = nextQuestion(run);
    expect(run.timeLeftMs).toBeNull();
    expect(run.tick(T.questionMs * 10)).toEqual([]);
    expect(run.phase).toBe('question');
    expect(types(run.answer(cq.answerIndex))).toEqual(['correct']);
    // The rest of the run still moves on in slow mode.
    expect(types(run.tick(T.clearMs + T.approachMs))).toEqual(['approach', 'question']);
  });

  it('one long tick can cross several phases', () => {
    const run = new CaveRun({ questions: POOL, seed: 7 });
    expect(types(run.tick(T.approachMs + T.questionMs + T.missMs))).toEqual([
      'question',
      'timeout',
      'lost',
    ]);
    expect(run.tick(0)).toEqual([]);
    expect(run.tick(-5)).toEqual([]);
  });
});

describe('cave run: winning', () => {
  it(`${T.correctToWin} right answers reach the treasure, with no question asked twice`, () => {
    const run = new CaveRun({ questions: POOL.slice(0, questionsNeeded()), seed: 8 });
    const events: string[] = [];
    while (!run.done) {
      const cq = nextQuestion(run);
      run.answer(cq.answerIndex);
      events.push(...types(run.tick(T.clearMs)));
    }
    expect(run.phase).toBe('won');
    expect(run.correct).toBe(T.correctToWin);
    expect(new Set(run.asked).size).toBe(T.correctToWin);
    expect(events[events.length - 1]).toBe('won');
    expect(run.current).toBeNull();
    expect(run.missed).toBeNull();
  });

  it('a miss ends the run, so a run asks at most the right answers needed', () => {
    expect(questionsNeeded()).toBe(T.correctToWin);
    expect(questionsNeeded({ correctToWin: 2 })).toBe(2);
  });

  it('refuses a pool too small for the longest run', () => {
    expect(() => new CaveRun({ questions: POOL.slice(0, questionsNeeded() - 1), seed: 1 })).toThrow(
      /pool has/,
    );
  });

  it('takes its numbers from tuning', () => {
    const tuning: CaveTuning = { ...T, correctToWin: 1 };
    const run = new CaveRun({ questions: POOL.slice(0, 1), seed: 1, tuning });
    const cq = nextQuestion(run);
    run.answer(cq.answerIndex);
    expect(types(run.tick(T.clearMs))).toEqual(['won']);
  });
});

describe('cave run: questions and obstacles', () => {
  it('the same seed plans the same run; another seed plans another', () => {
    const a = planRun(POOL, createRng(42));
    expect(planRun(POOL, createRng(42))).toEqual(a);
    expect(planRun(POOL, createRng(43))).not.toEqual(a);
    expect(new Set(a.map((x) => x.id)).size).toBe(POOL.length);
  });

  it('picks an obstacle per question, never the same twice in a row, and all kinds appear', () => {
    const plan = planRun(POOL, createRng(11));
    for (let i = 1; i < plan.length; i++) expect(plan[i]!.obstacle).not.toBe(plan[i - 1]!.obstacle);
    const seen = new Set<string>();
    for (let s = 0; s < 20; s++) for (const p of planRun(POOL, createRng(s))) seen.add(p.obstacle);
    expect([...seen].sort()).toEqual([...OBSTACLES].sort());
    expect(CLEAR_MOVE).toEqual({ pit: 'jump', rock: 'slash', spikes: 'jump' });
  });

  it('four choices become the answer and two others, shuffled', () => {
    const counts = [0, 0, 0];
    for (let s = 0; s < 60; s++) {
      const c = caveChoices(q('x'), createRng(s));
      expect(c.choices).toHaveLength(3);
      expect(c.choices[c.answerIndex]).toBe('Right');
      expect(new Set(c.choices).size).toBe(3);
      counts[c.answerIndex]!++;
    }
    expect(counts.every((n) => n > 0)).toBe(true);
  });

  it('true/false keeps its order; a short form is used in place of the question', () => {
    const tf = q('tf', { type: 'true_false', choices: ['True', 'False'], answerIndex: 1 });
    expect(caveChoices(tf, createRng(1))).toEqual({
      prompt: tf.prompt,
      choices: ['True', 'False'],
      answerIndex: 1,
    });
    const short = { prompt: 'Short?', choices: ['B', 'A'], answerIndex: 1, draft: true };
    const withShort = q('s', { prompt: 'x'.repeat(90), short });
    expect(caveText(withShort)).toBe(short);
    const c = caveChoices(withShort, createRng(1));
    expect(c.prompt).toBe('Short?');
    expect(c.choices[c.answerIndex]).toBe('A');
  });
});

// ── Trials (content/trials/) ────────────────────────────────────────────────

const FILE: TrialFile = {
  id: 'cave-creation',
  title: 'Test Cave',
  passages: [
    'gen-001',
    'gen-002',
    'gen-003',
    'gen-004',
    'gen-005',
    'gen-006',
    'gen-007',
    'gen-008',
  ],
  questions: [
    'gen-001-q1',
    'gen-002-q1',
    'gen-003-q3',
    'gen-004-q2',
    'gen-005-q1',
    'gen-006-q1',
    'gen-007-q1',
    'gen-008-q1',
  ],
  reward: { kind: 'treasure', id: 'gem', name: 'Gem', icon: '💎' },
  blessings: ['zeal', 'guard'],
};

describe('trials', () => {
  it('the Creation cave draws from every Creation passage and fits the cave', () => {
    const t = getTrial('cave-creation');
    expect(TRIALS.map((x) => x.id)).toContain('cave-creation');
    expect(t.passages).toEqual(FILE.passages);
    expect(t.reference).toBe('Genesis 1:1–2:25');
    expect(t.questions.length).toBeGreaterThanOrEqual(questionsNeeded());
    for (const p of t.passages)
      expect(
        t.questions.some((x) => x.id.startsWith(`${p}-`)),
        p,
      ).toBe(true);
    for (const x of t.questions) {
      expect(caveFitProblems(x), x.id).toEqual([]);
      expect(caveText(x).prompt.length).toBeLessThanOrEqual(CAVE_LIMITS.promptChars);
    }
    expect(new Set(t.questions.map((x) => x.id)).size).toBe(t.questions.length);
    expect(getTrial('nope')).toBe(TRIALS[0]);
  });

  it('every short form is marked as a draft until reviewed, and keeps the right answer', () => {
    for (const e of ENCOUNTERS)
      for (const x of e.questions)
        if (x.short) {
          expect(x.short.draft, x.id).toBe(true);
          expect(x.short.choices[x.short.answerIndex]).toBe(x.choices[x.answerIndex]);
        }
  });

  it('builds a valid file', () => {
    const t = buildTrial(FILE, ENCOUNTERS);
    expect(t.questions.map((x) => x.id)).toEqual(FILE.questions);
    expect(t.reward).toEqual(FILE.reward);
    expect(t.blessings).toEqual(['zeal', 'guard']);
  });

  it('the treasure chamber holds the treasure, its blessings and any recipe: TUNING.caveRun.stones stones', () => {
    for (const t of TRIALS)
      expect(t.blessings.length + (t.recipe ? 1 : 0) + 1).toBe(TUNING.caveRun.stones);
    expect(getTrial('cave-creation').blessings).toEqual(['zeal']);
    expect(getTrial('cave-creation').recipe).toBe('valor');
    expect(buildTrial({ ...FILE, blessings: ['zeal'], recipe: 'valor' }, ENCOUNTERS).recipe).toBe(
      'valor',
    );
    const bad =
      (blessings: unknown, more = {}) =>
      () =>
        buildTrial({ ...FILE, blessings, ...more }, ENCOUNTERS);
    expect(bad(['zeal'])).toThrow(/list 2 blessings and recipes/);
    expect(bad(['zeal', 'guard', 'life'])).toThrow(/list 2 blessings and recipes/);
    expect(bad(['zeal', 'guard'], { recipe: 'valor' })).toThrow(/list 2 blessings and recipes/);
    expect(bad(['zeal'], { recipe: 'nope' })).toThrow(/invalid/i);
    expect(bad(['zeal', 'zeal'])).toThrow(/listed twice/);
    expect(bad(['zeal', 'luck'])).toThrow(/invalid/);
    const noBlessings: Partial<TrialFile> = { ...FILE };
    delete noBlessings.blessings;
    expect(() => buildTrial(noBlessings, ENCOUNTERS)).toThrow(/blessings/);
  });

  it('rejects a bad shape', () => {
    expect(() => buildTrial({ ...FILE, verses: [] }, ENCOUNTERS, 'x.json')).toThrow(
      /x.json: invalid/,
    );
    expect(() => buildTrial({ ...FILE, reward: { kind: 'gold', id: 'g' } }, ENCOUNTERS)).toThrow(
      /invalid/,
    );
  });

  it('reports every content mistake', () => {
    const bad: TrialFile = {
      ...FILE,
      passages: [...FILE.passages, 'gen-999'],
      questions: ['gen-001-q1', 'gen-001-q1', 'gen-999-q1', 'gen-009-q1', 'gen-007-q7'],
    };
    const errors = validateTrial(bad, ENCOUNTERS);
    expect(errors).toEqual(
      expect.arrayContaining([
        'passage "gen-999" does not exist',
        'question "gen-001-q1" is listed twice',
        'question "gen-999-q1" does not exist',
        expect.stringMatching(/gen-009-q1" is from gen-009, which is not in/),
        expect.stringMatching(/^gen-007-q7: prompt is \d+ characters/),
        'no questions from passage "gen-002"',
        expect.stringMatching(/forks off gen-008, but the trial's last passage is gen-999/),
      ]),
    );
    expect(() => buildTrial(bad, ENCOUNTERS, 'bad.json')).toThrow(/bad.json \(cave-creation\)/);
  });

  it('needs enough questions for the longest run', () => {
    const few = { ...FILE, questions: FILE.questions.slice(0, questionsNeeded() - 1) };
    expect(validateTrial(few, ENCOUNTERS)).toEqual(
      expect.arrayContaining([
        expect.stringMatching(/a run can ask 5, so list at least that many/),
      ]),
    );
  });

  it('needs a cave on the map, and flags long answers', () => {
    expect(validateTrial({ ...FILE, id: 'cave-nowhere' }, ENCOUNTERS)).toContain(
      'no cave on the map for "cave-nowhere" (TRIAL_NODES in core/map/worldMap.ts)',
    );
    const long = q('l', { choices: ['x'.repeat(30), 'b', 'c', 'd'] });
    expect(caveFitProblems(long)[0]).toMatch(/choice "x+" is 30 characters/);
  });

  it('cross-trial checks: unique ids and rewards', () => {
    const t = buildTrial(FILE, ENCOUNTERS);
    expect(validateTrials([t])).toEqual([]);
    expect(validateTrials([t, t])).toEqual([
      'duplicate trial id "cave-creation"',
      'reward "gem" is in more than one trial',
    ]);
  });

  it('names a group of passages by its first and last verse', () => {
    expect(groupReference(['GEN 1:1-5'])).toBe('Genesis 1:1–5');
    expect(groupReference(['GEN 1:1-5', 'GEN 1:6-13'])).toBe('Genesis 1:1–13');
    expect(groupReference(['GEN 1:1-5', 'GEN 2:18-25'])).toBe('Genesis 1:1–2:25');
  });
});
