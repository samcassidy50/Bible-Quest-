import { createRng } from '../rng';
import { BattleEngine } from './BattleEngine';
import type { BlockGrade } from './block';
import type { ActionId, BattleConfig } from './types';

/**
 * Plays a battle automatically for the balance simulation (docs/DESIGN.md §8.4) and the
 * `?autoAnswer=` soak test. The policy is a reasonable player, not an optimal one.
 */
export function pickAction(engine: BattleEngine): ActionId {
  const actions = engine.availableActions();
  const has = (a: ActionId) => actions.includes(a);
  if (has('ultimate')) return 'ultimate';
  if (has('sling') && engine.nextMove === 'strike' && engine.blocks === 0) return 'sling';
  if (has('shield') && engine.blocks === 0) return 'shield';
  // Thorns hurt whoever uses the Sword, unless a block is up to take it.
  if (has('sword') && (!engine.thorny || engine.blocks > 0)) return 'sword';
  return 'attack';
}

export interface SimResult {
  victory: boolean;
  turns: number;
  heroHpLeft: number;
}

/** `pick` is how the player chooses; tests pass their own to try a lopsided way of playing.
 * `guard` is how well every blow is blocked by tapping. */
export function simulateBattle(
  config: BattleConfig,
  accuracy: number,
  seed: number,
  pick: (engine: BattleEngine) => ActionId = pickAction,
  guard: BlockGrade = 'none',
): SimResult {
  const engine = new BattleEngine(config, createRng(seed));
  const answers = createRng(seed ^ 0x9e3779b9); // separate stream so answers don't shift damage rolls
  engine.start();
  for (let step = 0; step < 500 && !engine.isOver; step++) {
    if (engine.phase === 'HERO_CHOOSE') {
      if (engine.choose(pick(engine)) === null) engine.answer(answers.next() < accuracy);
    } else {
      engine.enemyTurn(guard);
    }
  }
  return { victory: engine.phase === 'VICTORY', turns: engine.turn, heroHpLeft: engine.heroHp };
}

export function winRate(
  config: BattleConfig,
  accuracy: number,
  runs: number,
  guard: BlockGrade = 'none',
): number {
  let wins = 0;
  for (let i = 0; i < runs; i++)
    if (simulateBattle(config, accuracy, i + 1, pickAction, guard).victory) wins++;
  return wins / runs;
}
