import { spokenPrompt } from '../audio/narrationClips';
import { TUNING } from '../battle/tuning';
import type { Question } from '../content/types';
import { createRng, type Rng } from '../rng';
import { caveText, questionsNeeded } from './trial';

/**
 * The Cave Run (docs/DESIGN.md §2.7): the hero runs on their own toward each obstacle. When it
 * is close, the run pauses and its question shows, with a time limit (none in slow mode). A right
 * answer clears the obstacle and the run goes on; a wrong answer, or running out of time, ends
 * the run (the scene shows the right answer). Enough right answers reach the treasure.
 *
 *   running ─▶ question ─(right)─▶ clearing ─▶ running … ─▶ won
 *                       └(wrong | time)─▶ missed ─▶ lost
 *
 * Pure and time-driven: the scene calls tick(ms) every frame and answer(i) on a tap, and draws
 * what it reads back.
 */

/** Obstacles and the move that clears each: jump a pit or a row of spikes, slash a rock. */
export const OBSTACLES = ['pit', 'rock', 'spikes'] as const;
export type ObstacleKind = (typeof OBSTACLES)[number];
export const CLEAR_MOVE: Record<ObstacleKind, 'jump' | 'slash'> = {
  pit: 'jump',
  rock: 'slash',
  spikes: 'jump',
};

export type RunPhase = 'running' | 'question' | 'clearing' | 'missed' | 'won' | 'lost';

export interface CaveTuning {
  correctToWin: number;
  questionMs: number;
  approachMs: number;
  clearMs: number;
  missMs: number;
}

/** A question as the cave asks it: one line, 2–3 answers in shown order, and its obstacle. */
export interface CaveQuestion {
  id: string;
  prompt: string;
  /** What the voice reads: a true/false statement gets its lead-in, as in battle. */
  spoken: string;
  choices: readonly string[];
  answerIndex: number;
  /** The phrase of the verse it is about (shown with the right answer after a miss). */
  highlight: string;
  obstacle: ObstacleKind;
}

/** What changed during a tick or an answer, for the scene to play. */
export type RunEvent =
  | { type: 'approach'; question: CaveQuestion }
  | { type: 'question'; question: CaveQuestion }
  | { type: 'correct'; question: CaveQuestion }
  | { type: 'wrong'; question: CaveQuestion; chosen: number }
  | { type: 'timeout'; question: CaveQuestion }
  | { type: 'won' }
  | { type: 'lost' };

export interface CaveRunOptions {
  /** The trial's question pool (each drawn at most once per run). */
  questions: readonly Question[];
  seed: number;
  /** Slow mode: no time limit on questions. */
  slowMode?: boolean;
  tuning?: CaveTuning;
}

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
    const shown = caveChoices(q, rng);
    const spoken = spokenPrompt({ type: q.type, prompt: shown.prompt });
    return { id: q.id, highlight: q.highlight, obstacle, spoken, ...shown };
  });
}

export class CaveRun {
  readonly tuning: CaveTuning;
  readonly slowMode: boolean;
  phase: RunPhase = 'running';
  correct = 0;
  /**
   * The obstacle's question: the one coming (while running), showing, or just answered while its
   * outcome plays. Null once the run is over.
   */
  current: CaveQuestion | null;
  /** Ids asked so far, in order. */
  readonly asked: string[] = [];
  /** After a miss: the question, and the answer picked (null when time ran out). */
  missed: { question: CaveQuestion; chosen: number | null } | null = null;
  /** Time spent in the current phase (ms). */
  private elapsed = 0;
  private readonly queue: CaveQuestion[];

  constructor(opts: CaveRunOptions) {
    this.tuning = opts.tuning ?? TUNING.caveRun;
    this.slowMode = opts.slowMode ?? false;
    const need = questionsNeeded(this.tuning);
    if (opts.questions.length < need)
      throw new Error(
        `A cave run can ask ${need} questions; the pool has ${opts.questions.length}`,
      );
    this.queue = planRun(opts.questions, createRng(opts.seed));
    this.current = this.queue[0]!;
  }

  get done(): boolean {
    return this.phase === 'won' || this.phase === 'lost';
  }

  /**
   * How far the coming obstacle has got, 0 (just appeared) to 1 (stopped in front of the hero).
   * It stays at 1 while its question is up and its outcome plays.
   */
  get obstacleProgress(): number {
    if (this.done) return 0;
    if (this.phase === 'running') return this.elapsed / this.tuning.approachMs;
    return 1;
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
      // Slow mode: the question waits for as long as the player needs.
      if (this.phase === 'question' && this.slowMode) break;
      const limit = this.phaseLength();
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
      this.enter('clearing');
      return [{ type: 'correct', question: q }];
    }
    this.miss(index);
    return [{ type: 'wrong', question: q, chosen: index }];
  }

  /** How long the current phase lasts (ms). */
  private phaseLength(): number {
    const t = this.tuning;
    switch (this.phase) {
      case 'running':
        return t.approachMs;
      case 'question':
        return t.questionMs;
      case 'clearing':
        return t.clearMs;
      default:
        return t.missMs;
    }
  }

  /** The current phase has run its full length: move on. */
  private advance(): RunEvent[] {
    switch (this.phase) {
      case 'running': {
        const q = this.current!;
        this.asked.push(q.id);
        this.enter('question');
        return [{ type: 'question', question: q }];
      }
      case 'question': {
        const q = this.current!;
        this.miss(null);
        return [{ type: 'timeout', question: q }];
      }
      case 'clearing': {
        if (this.correct >= this.tuning.correctToWin) return this.finish('won');
        const next = this.queue[this.asked.length]!;
        this.current = next;
        this.enter('running');
        return [{ type: 'approach', question: next }];
      }
      default:
        return this.finish('lost');
    }
  }

  private miss(chosen: number | null): void {
    this.missed = { question: this.current!, chosen };
    this.enter('missed');
  }

  private finish(phase: 'won' | 'lost'): RunEvent[] {
    this.enter(phase);
    this.current = null;
    return [{ type: phase }];
  }

  private enter(phase: RunPhase): void {
    this.phase = phase;
    this.elapsed = 0;
  }
}
