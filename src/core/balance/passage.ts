import { BattleEngine } from '../battle/BattleEngine';
import type { RuneLoadout } from '../battle/runes';
import type { ActionId, BattleConfig, FoeSpec, SpecialId } from '../battle/types';
import { createRng, type Rng } from '../rng';
import { healOrbCount, healOrbFraction, orbEnergy, type ReadingGear } from '../scripture/reading';

/**
 * Plays one whole passage as the game does (docs/DESIGN.md §8.4): each reading's orbs give energy
 * (and a heal orb with the Breastplate), then its foe is fought. Used by the balance bot only;
 * the game never loads this folder.
 */

/** Everything a passage's fights depend on, apart from who is playing. */
export interface PassageSetup {
  waves: readonly FoeSpec[];
  /** Energy orbs in each section's reading. */
  orbs: readonly number[];
  loadout: RuneLoadout;
  specials: readonly SpecialId[];
  ultimate: boolean;
}

/** How good the player is, apart from what they choose. */
export interface Skill {
  /** Chance of a right answer. */
  accuracy: number;
  /** Chance of tapping each orb. */
  orbRate: number;
}

/** The gains from each reading, decided before the passage starts (the player sees the orbs go by). */
export type Readings = readonly { energy: number; heal: number }[];

export type Picker = (game: Game, setup: PassageSetup, skill: Skill) => ActionId;

/** A fight in progress: the engine, and what the readings still to come will give. */
export interface Game {
  engine: BattleEngine;
  readings: Readings;
  /** For whatever the player needs to imagine; never touches the fight's own rolls. */
  thoughts: Rng;
}

export interface PassageResult {
  victory: boolean;
  /** Hero actions taken. */
  turns: number;
  /** Health left, 0–1. */
  hpLeft: number;
  /** How often each action was chosen, and how often it could have been. */
  used: Record<ActionId, number>;
  offered: Record<ActionId, number>;
  /** Energy never spent. */
  energyLeft: number;
  /** Per wave: damage the hero took (after blocks) as a share of full health, and hero turns. */
  waves: { damage: number; turns: number }[];
}

export const ACTIONS: readonly ActionId[] = ['attack', 'sword', 'shield', 'sling', 'ultimate'];
const zeros = (): Record<ActionId, number> => ({
  attack: 0,
  sword: 0,
  shield: 0,
  sling: 0,
  ultimate: 0,
});

/** No passage takes anywhere near this many hero turns; it only stops a stuck fight. */
const TURN_LIMIT = 200;

function gearOf(setup: PassageSetup): ReadingGear {
  return {
    sandals: setup.specials.includes('sandals'),
    breastplate: setup.specials.includes('breastplate'),
    firstOrbEnergy: setup.loadout.firstOrbEnergy,
    healPower: setup.loadout.healPower,
  };
}

function rollReadings(setup: PassageSetup, skill: Skill, rng: Rng): Readings {
  const gear = gearOf(setup);
  return setup.waves.map((_, i) => {
    let taps = 0;
    for (let o = 0; o < (setup.orbs[i] ?? 0); o++) if (rng.next() < skill.orbRate) taps++;
    const heal = healOrbCount(gear, i > 0) > 0 && rng.next() < skill.orbRate;
    return { energy: orbEnergy(taps, gear), heal: heal ? healOrbFraction(gear) : 0 };
  });
}

/** One hero action with its answer, the reading if a wave fell, and the foe's turn. */
export function step(game: Game, action: ActionId, correct: boolean): void {
  const { engine, readings } = game;
  const result = engine.choose(action) ?? engine.answer(correct);
  if (result.nextWave !== null) {
    const gained = readings[result.nextWave];
    if (gained) {
      engine.addEnergy(gained.energy);
      if (gained.heal > 0) engine.heal(gained.heal);
    }
  }
  if (engine.phase === 'ENEMY_TURN') engine.enemyTurn();
}

export function playPassage(
  setup: PassageSetup,
  skill: Skill,
  pick: Picker,
  seed: number,
): PassageResult {
  // Separate streams, so a change to one number does not reshuffle everything else.
  const readings = rollReadings(setup, skill, createRng(seed ^ 0x51ed270b));
  const answers = createRng(seed ^ 0x9e3779b9);
  const config: BattleConfig = {
    ...setup.loadout,
    waves: setup.waves,
    unlockedSpecials: setup.specials,
    ultimateUnlocked: setup.ultimate,
    startingEnergy: readings[0]?.energy ?? 0,
  };
  const engine = new BattleEngine(config, createRng(seed));
  const game: Game = { engine, readings, thoughts: createRng(seed ^ 0x2545f491) };
  const used = zeros();
  const offered = zeros();
  const waves = setup.waves.map(() => ({ damage: 0, turns: 0 }));

  engine.start();
  while (!engine.isOver && engine.turn < TURN_LIMIT) {
    for (const a of engine.availableActions()) offered[a]++;
    const action = pick(game, setup, skill);
    used[action]++;
    const wave = waves[engine.waveIndex]!;
    const before = engine.heroHp;
    const index = engine.waveIndex;
    step(game, action, answers.next() < skill.accuracy);
    wave.turns++;
    // Healing in the same step hides a little damage; it is the same for every foe compared.
    if (engine.waveIndex === index)
      wave.damage += Math.max(0, before - engine.heroHp) / engine.heroMaxHp;
  }
  return {
    victory: engine.phase === 'VICTORY',
    turns: engine.turn,
    hpLeft: engine.heroHp / engine.heroMaxHp,
    used,
    offered,
    energyLeft: engine.energy,
    waves,
  };
}

/**
 * How well a passage went, as one number: winning is what counts, then winning in good health,
 * then not dragging on. A loss is 0, a win 0.9–1.5.
 */
export function scoreOf(r: { victory: boolean; hpLeft: number; turns: number }): number {
  return r.victory ? 1 + 0.5 * r.hpLeft - 0.01 * Math.min(r.turns, 10) : 0;
}
