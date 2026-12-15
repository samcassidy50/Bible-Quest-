import { TUNING } from '../battle/tuning';
import type { Question } from '../content/types';
import { createRng, type Rng } from '../rng';
import { caveText, questionsNeeded } from './trial';

/**
 * The Cave Run (docs/DESIGN.md §2.7): the hero runs on their own; each obstacle brings a question,
 * and its approach is the time to answer. A right answer clears it, a wrong answer (or running out
 * of time) costs a heart. Enough right answers reach the treasure; no hearts left ends the run.
 *
 *   running ─(gap)─▶ question ─(right)─▶ clearing ─▶ running … ─▶ won
 *                             └(wrong | time)─▶ hit ─▶ running … ─▶ lost
 *
 * Pure and time-driven: the scene calls tick(ms) every frame and answer(i) on a tap, and draws
 * what it reads back.
 */

/** Obstacles and the move that clears each: jump a pit, slash a rock, roll under a beam. */
export const OBSTACLES = ['pit', 'rock', 'beam'] as const;
export type ObstacleKind = (typeof OBSTACLES)[number];
export const CLEAR_MOVE: Record<ObstacleKind, 'jump' | 'slash' | 'roll'> = {
  pit: 'jump',
  rock: 'slash',
  beam: 'roll',
};

export type RunPhase = 'running' | 'question' | 'clearing' | 'hit' | 'won' | 'lost';

export interface CaveTuning {
  hearts: number;
  correctToWin: number;
  questionMs: number;
  gapMs: number;
  clearMs: number;
  hitMs: number;
}

/** A question as the cave asks it: one line, 2–3 answers in shown order, and its obstacle. */
export interface CaveQuestion {
  id: string;
  prompt: string;
  choices: readonly string[];
  answerIndex: number;
  /** The phrase of the verse it is about (shown with the right answer after a miss). */
  highlight: string;
  obstacle: ObstacleKind;
}

/** What changed during a tick or an answer, for the scene to play. */
export type RunEvent =
  | { type: 'question'; question: CaveQuestion }
  | { type: 'correct'; question: CaveQuestion }
  | { type: 'wrong'; question: CaveQuestion; chosen: number }
  | { type: 'timeout'; question: CaveQuestion }
  | { type: 'running' }
  | { type: 'won' }
  | { type: 'lost' };

export interface CaveRunOptions {
  /** The trial's question pool (each drawn at most once per run). */
  questions: readonly Question[];
  seed: number;
  /** Slow mode: the obstacle stops short of the hero and waits for the answer (no time limit). */
  slowMode?: boolean;
  tuning?: CaveTuning;
}

/** In slow mode the obstacle comes this far (of its approach) and then waits. */
export const SLOW_HOLD = 0.6;

const TRUE_FALSE = ['True', 'False'];

/**
 * The answers shown for a question: a short form's own choices, true/false as is, and for four
 * choices the right answer plus two others (fewer, bigger buttons), in a seeded order.
 */
export function caveChoices(
  q: Question,
  rng: Rng,
): { prompt: string; choices: string[]; answerIndex: number } {
  const t = caveText(q);
  const right = t.choices[t.answerIndex]!;
  const keepOrder = t.choices.length === 2 && t.choices.every((c, i) => c === TRUE_FALSE[i]);
  if (keepOrder) return { prompt: t.prompt, choices: [...t.choices], answerIndex: t.answerIndex };
  const others = rng.shuffle(t.choices.filter((_, i) => i !== t.answerIndex)).slice(0, 2);
  const choices = rng.shuffle([right, ...others]);
  return { prompt: t.prompt, choices, answerIndex: choices.indexOf(right) };
}

/** Draws the run's questions in a seeded order, each with an obstacle (never twice in a row). */
export function planRun(questions: readonly Question[], rng: Rng): CaveQuestion[] {
  let prev: ObstacleKind | undefined;
  return rng.shuffle(questions).map((q) => {
    const kinds = OBSTACLES.filter((k) => k !== prev);
    const obstacle = kinds[rng.int(0, kinds.length - 1)]!;
    prev = obstacle;
    return { id: q.id, highlight: q.highlight, obstacle, ...caveChoices(q, rng) };
  });
}

export class CaveRun {
  readonly tuning: CaveTuning;
  readonly slowMode: boolean;
  phase: RunPhase = 'running';
  hearts: number;
  correct = 0;
  wrong = 0;
  /** Right answers in a row, and the best run of them. */
  streak = 0;
  bestStreak = 0;
  /** The question showing, or the one just answered while its outcome plays (null between). */
  current: CaveQuestion | null = null;
  /** Ids asked so far, in order. */
  readonly asked: string[] = [];
  /** Time spent in the current phase (ms); in slow mode a question's stops at the hold point. */
  private elapsed = 0;
  private readonly queue: CaveQuestion[];

  constructor(opts: CaveRunOptions) {
    this.tuning = opts.tuning ?? TUNING.caveRun;
    this.slowMode = opts.slowMode ?? false;
    this.hearts = this.tuning.hearts;
    const need = questionsNeeded(this.tuning);
    if (opts.questions.length < need)
      throw new Error(
        `A cave run can ask ${need} questions; the pool has ${opts.questions.length}`,
      );
    this.queue = planRun(opts.questions, createRng(opts.seed));
  }

  get done(): boolean {
    return this.phase === 'won' || this.phase === 'lost';
  }

  /**
   * How far the current obstacle has come, 0 (just appeared) to 1 (at the hero). It reaches 1 as
   * time runs out; in slow mode it stops at SLOW_HOLD.
   */
  get obstacleProgress(): number {
    if (this.phase === 'question') return this.elapsed / this.tuning.questionMs;
    if (this.phase === 'clearing' || this.phase === 'hit') return 1;
    return 0;
  }

  /** Time left to answer (ms), or null with no question showing or in slow mode. */
  get timeLeftMs(): number | null {
    if (this.phase !== 'question' || this.slowMode) return null;
    return Math.max(0, this.tuning.questionMs - this.elapsed);
  }

  /** Advances the run by `ms` of play and reports what happened. */
  tick(ms: number): RunEvent[] {
    const events: RunEvent[] = [];
    let left = Math.max(0, ms);
    // Loop so a long frame (or a fast-forwarded test) can cross more than one phase.
    while (left > 0 && !this.done) {
      const limit = this.phaseLength();
      if (this.phase === 'question' && this.slowMode) {
        // Slow mode: the obstacle comes to its hold point and waits there for the answer.
        this.elapsed = Math.min(limit, this.elapsed + left);
        break;
      }
      const step = Math.min(left, limit - this.elapsed);
      this.elapsed += step;
      left -= step;
      if (this.elapsed < limit) break;
      events.push(...this.advance());
    }
    return events;
  }

  /** The player picks an answer (index into current.choices). Ignored unless a question is up. */
  answer(index: number): RunEvent[] {
    if (this.phase !== 'question' || !this.current) return [];
    const q = this.current;
    if (index === q.answerIndex) {
      this.correct++;
      this.streak++;
      this.bestStreak = Math.max(this.bestStreak, this.streak);
      this.enter('clearing');
      return [{ type: 'correct', question: q }];
    }
    this.loseHeart();
    return [{ type: 'wrong', question: q, chosen: index }];
  }

  /** How long the current phase lasts (ms); a slow-mode question waits at its hold point. */
  private phaseLength(): number {
    const t = this.tuning;
    switch (this.phase) {
      case 'running':
        return t.gapMs;
      case 'question':
        return this.slowMode ? t.questionMs * SLOW_HOLD : t.questionMs;
      case 'clearing':
        return t.clearMs;
      default:
        return t.hitMs;
    }
  }

  /** The current phase has run its full length: move on. */
  private advance(): RunEvent[] {
    switch (this.phase) {
      case 'running': {
        const q = this.queue[this.asked.length]!;
        this.asked.push(q.id);
        this.current = q;
        this.enter('question');
        return [{ type: 'question', question: q }];
      }
      case 'question': {
        const q = this.current!;
        this.loseHeart();
        return [{ type: 'timeout', question: q }];
      }
      case 'clearing':
        if (this.correct >= this.tuning.correctToWin) return this.finish('won');
        this.enter('running');
        return [{ type: 'running' }];
      default:
        if (this.hearts <= 0) return this.finish('lost');
        this.enter('running');
        return [{ type: 'running' }];
    }
  }

  private loseHeart(): void {
    this.hearts = Math.max(0, this.hearts - 1);
    this.wrong++;
    this.streak = 0;
    this.enter('hit');
  }

  private finish(phase: 'won' | 'lost'): RunEvent[] {
    this.enter(phase);
    this.current = null;
    return [{ type: phase }];
  }

  private enter(phase: RunPhase): void {
    this.phase = phase;
    this.elapsed = 0;
    if (phase === 'running') this.current = null;
  }
}
