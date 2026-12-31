import type { BattleEngine } from '../battle/BattleEngine';
import { pickAction } from '../battle/simulate';
import type { ActionId } from '../battle/types';
import { createRng } from '../rng';
import { scoreOf, step, type Game, type PassageSetup, type Picker, type Skill } from './passage';

/** The players the balance bot can be: from a child tapping anything to one who thinks ahead. */

type Habit = (engine: BattleEngine) => ActionId;

const prefer =
  (...order: ActionId[]): Habit =>
  (engine) => {
    const can = engine.availableActions();
    return order.find((a) => can.includes(a)) ?? 'attack';
  };

/** Blocks only a hit that is really coming. */
const guardWell: Habit = (engine) => {
  const can = engine.availableActions();
  if (can.includes('ultimate')) return 'ultimate';
  if (can.includes('shield') && engine.blocks === 0 && engine.nextMove !== 'charge')
    return 'shield';
  return 'attack';
};

/** Saves the Sling for a hit that is really coming, and leaves a raised block to do its work. */
const slingWell: Habit = (engine) => {
  const can = engine.availableActions();
  if (can.includes('ultimate')) return 'ultimate';
  if (can.includes('sling') && engine.blocks === 0 && engine.nextMove !== 'charge') return 'sling';
  return 'attack';
};

/** Simple ways of playing on; the planner imagines finishing the passage with each of them. */
const HABITS: readonly Habit[] = [
  prefer('ultimate', 'attack'),
  prefer('ultimate', 'sword'),
  slingWell,
  guardWell,
];

/** Taps any button that is lit. */
export const tapper: Picker = ({ engine, thoughts }) => {
  const can = engine.availableActions();
  return can[thoughts.int(0, can.length - 1)]!;
};

/** Never opens the specials: Attack, and the ultimate when it glows. */
export const plain: Picker = ({ engine }) => prefer('ultimate', 'attack')(engine);

/** The reasonable player of core/battle/simulate.ts. */
export const sensible: Picker = ({ engine }) => pickAction(engine);

/** A copy of a fight that can be played on without touching the real one. */
export function forkGame(game: Game, seed: number): Game {
  const rng = createRng(seed);
  // Every field of the engine is a plain value or never changed in place, so a shallow copy is safe.
  const engine = Object.assign(Object.create(Object.getPrototypeOf(game.engine)), game.engine, {
    rng,
  }) as BattleEngine;
  return { engine, readings: game.readings, thoughts: rng };
}

/**
 * Thinks ahead: for each action it imagines finishing the passage a few times with each simple
 * habit, and takes the action whose best way on ends best. Every action is tried against the same
 * imagined luck. `without` lists actions this player never uses (to measure what one is worth).
 */
export function planner(tries = 12, without: readonly ActionId[] = []): Picker {
  return (game, _setup, skill) => {
    const can = game.engine.availableActions().filter((a) => !without.includes(a));
    if (can.length === 1) return can[0]!;
    const seed = game.thoughts.int(0, 0x7fffffff);
    let best: ActionId = 'attack';
    let bestScore = -1;
    for (const action of can) {
      for (const habit of HABITS) {
        let total = 0;
        for (let i = 0; i < tries; i++)
          total += imagine(game, action, habit, skill, seed + i * 7919, without);
        if (total > bestScore) {
          bestScore = total;
          best = action;
        }
      }
    }
    return best;
  };
}

function imagine(
  real: Game,
  first: ActionId,
  habit: Habit,
  skill: Skill,
  seed: number,
  without: readonly ActionId[],
): number {
  const game = forkGame(real, seed);
  const answers = createRng(seed ^ 0x9e3779b9);
  const { engine } = game;
  step(game, first, answers.next() < skill.accuracy);
  for (let n = 0; n < 60 && !engine.isOver; n++) {
    const next = habit(engine);
    step(game, without.includes(next) ? 'attack' : next, answers.next() < skill.accuracy);
  }
  return scoreOf({
    victory: engine.phase === 'VICTORY',
    hpLeft: engine.heroHp / engine.heroMaxHp,
    turns: engine.turn,
  });
}

export type { PassageSetup };
