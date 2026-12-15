import { describe, expect, it } from 'vitest';
import { ENCOUNTERS, TRIALS, getTrial } from '../../src/content';
import { TUNING } from '../../src/core/battle/tuning';
import {
  CaveRun,
  CLEAR_MOVE,
  OBSTACLES,
  SLOW_HOLD,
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
/** Three hearts, to test the rules for losing one and running on. */
const T3: CaveTuning = { ...T, hearts: 3 };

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

describe('cave run: answers', () => {
  it('starts running with full hearts, then the first obstacle brings a question', () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 1 });
    expect(run).toMatchObject({ phase: 'running', hearts: T3.hearts, correct: 0, current: null });
    expect(run.obstacleProgress).toBe(0);
    expect(run.timeLeftMs).toBeNull();
    expect(types(run.tick(T.gapMs - 1))).toEqual([]);
    const ev = run.tick(1);
    expect(types(ev)).toEqual(['question']);
    expect(run.phase).toBe('question');
    expect(run.timeLeftMs).toBe(T.questionMs);
    expect(run.asked).toEqual([run.current!.id]);
  });

  it('a right answer clears the obstacle and adds to the streak', () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 2 });
    const cq = nextQuestion(run);
    expect(types(run.answer(cq.answerIndex))).toEqual(['correct']);
    expect(run).toMatchObject({ phase: 'clearing', correct: 1, streak: 1, hearts: T3.hearts });
    expect(run.obstacleProgress).toBe(1);
    expect(types(run.tick(T.clearMs))).toEqual(['running']);
    expect(run.current).toBeNull();
  });

  it('a wrong answer costs a heart and ends the streak', () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 3 });
    const first = nextQuestion(run);
    run.answer(first.answerIndex);
    run.tick(T.clearMs);
    const cq = nextQuestion(run);
    const ev = run.answer((cq.answerIndex + 1) % cq.choices.length);
    expect(ev).toEqual([{ type: 'wrong', question: cq, chosen: (cq.answerIndex + 1) % 3 }]);
    expect(run).toMatchObject({ phase: 'hit', hearts: T3.hearts - 1, wrong: 1, streak: 0 });
    expect(run.bestStreak).toBe(1);
    expect(types(run.tick(T.hitMs))).toEqual(['running']);
  });

  it('ignores answers when no question is up, and after one is answered', () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 4 });
    expect(run.answer(0)).toEqual([]);
    const cq = nextQuestion(run);
    run.answer(cq.answerIndex);
    expect(run.answer(cq.answerIndex)).toEqual([]);
    expect(run.correct).toBe(1);
  });
});

describe('cave run: the timer', () => {
  it('the obstacle closes in as time runs out, and reaching the hero costs a heart', () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 5 });
    const cq = nextQuestion(run);
    run.tick(T.questionMs / 2);
    expect(run.obstacleProgress).toBeCloseTo(0.5);
    expect(run.timeLeftMs).toBe(T.questionMs / 2);
    const ev = run.tick(T.questionMs / 2);
    expect(ev).toEqual([{ type: 'timeout', question: cq }]);
    expect(run).toMatchObject({ phase: 'hit', hearts: T3.hearts - 1 });
  });

  it('is generous: 10–12 seconds per question', () => {
    expect(T.questionMs).toBeGreaterThanOrEqual(10_000);
    expect(T.questionMs).toBeLessThanOrEqual(12_000);
  });

  it('slow mode: the obstacle stops partway and waits for the answer', () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 6, slowMode: true });
    const cq = nextQuestion(run);
    expect(run.timeLeftMs).toBeNull();
    expect(run.tick(T.questionMs * 10)).toEqual([]);
    expect(run.phase).toBe('question');
    expect(run.obstacleProgress).toBeCloseTo(SLOW_HOLD);
    expect(run.hearts).toBe(T3.hearts);
    expect(types(run.answer(cq.answerIndex))).toEqual(['correct']);
  });

  it('one long tick can cross several phases', () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 7 });
    const ev = run.tick(T.gapMs + T.questionMs + T.hitMs + T.gapMs);
    expect(types(ev)).toEqual(['question', 'timeout', 'running', 'question']);
    expect(run.hearts).toBe(T3.hearts - 1);
    expect(run.tick(0)).toEqual([]);
    expect(run.tick(-5)).toEqual([]);
  });
});

describe('cave run: winning and losing', () => {
  it(`${T.correctToWin} right answers reach the treasure`, () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 8 });
    const events: string[] = [];
    while (!run.done) {
      const cq = nextQuestion(run);
      run.answer(cq.answerIndex);
      events.push(...types(run.tick(T.clearMs)));
    }
    expect(run.phase).toBe('won');
    expect(run.correct).toBe(T.correctToWin);
    expect(run.asked).toHaveLength(T.correctToWin);
    expect(events[events.length - 1]).toBe('won');
    expect(run.current).toBeNull();
    expect(run.tick(10_000)).toEqual([]);
  });

  it('losing every heart ends the run', () => {
    const run = new CaveRun({ questions: POOL, tuning: T3, seed: 9 });
    let last: RunEvent[] = [];
    for (let i = 0; i < T3.hearts; i++) {
      const cq = nextQuestion(run);
      run.answer((cq.answerIndex + 1) % cq.choices.length);
      last = run.tick(T.hitMs);
    }
    expect(types(last)).toEqual(['lost']);
    expect(run).toMatchObject({ phase: 'lost', hearts: 0, wrong: T3.hearts, done: true });
    expect(run.answer(0)).toEqual([]);
  });

  it('the longest run (every heart lost but the last) never repeats a question', () => {
    const run = new CaveRun({
      questions: POOL.slice(0, questionsNeeded(T3)),
      tuning: T3,
      seed: 10,
    });
    for (let i = 0; i < T3.hearts - 1; i++) {
      const cq = nextQuestion(run);
      run.answer((cq.answerIndex + 1) % cq.choices.length);
    }
    while (run.correct < T.correctToWin) {
      const cq = nextQuestion(run);
      run.answer(cq.answerIndex);
    }
    run.tick(T.clearMs);
    expect(run.phase).toBe('won');
    expect(new Set(run.asked).size).toBe(questionsNeeded(T3));
  });

  it('the game plays with one heart: one miss and the run is over', () => {
    expect(T.hearts).toBe(1);
    expect(questionsNeeded()).toBe(T.correctToWin);
    const run = new CaveRun({ questions: POOL, seed: 12 });
    const cq = nextQuestion(run);
    run.answer((cq.answerIndex + 1) % cq.choices.length);
    expect(run.hearts).toBe(0);
    expect(types(run.tick(T.hitMs))).toEqual(['lost']);
  });

  it('refuses a pool too small for the longest run', () => {
    expect(() => new CaveRun({ questions: POOL.slice(0, questionsNeeded() - 1), seed: 1 })).toThrow(
      /pool has/,
    );
  });

  it('takes its numbers from tuning', () => {
    const tuning: CaveTuning = { ...T, hearts: 1, correctToWin: 1 };
    const run = new CaveRun({ questions: POOL.slice(0, 1), seed: 1, tuning });
    const cq = nextQuestion(run);
    run.answer(cq.answerIndex);
    expect(types(run.tick(T.clearMs))).toEqual(['won']);
    expect(questionsNeeded(tuning)).toBe(1);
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
    expect(CLEAR_MOVE).toEqual({ pit: 'jump', rock: 'slash', beam: 'roll' });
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
      'reward "gem" is in more than one chest',
    ]);
  });

  it('names a group of passages by its first and last verse', () => {
    expect(groupReference(['GEN 1:1-5'])).toBe('Genesis 1:1–5');
    expect(groupReference(['GEN 1:1-5', 'GEN 1:6-13'])).toBe('Genesis 1:1–13');
    expect(groupReference(['GEN 1:1-5', 'GEN 2:18-25'])).toBe('Genesis 1:1–2:25');
  });
});
