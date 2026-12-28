import { SPECIAL_IDS, type SpecialId } from './battle/types';
import { MAP_IDS, type MapId } from './map/worldMap';
import { cleanHeroName } from './progress/heroName';

/**
 * Debug/test URL parameters (see docs/DESIGN.md §8.2).
 * Parsing is pure so it can be unit-tested; main.ts decides whether to honour them.
 */
export const SCENE_KEYS = [
  'boot',
  'title',
  'map',
  'scripture',
  'battle',
  'runes',
  'forge',
  'cards',
  'settings',
  'rig',
  'sounds',
  'backdrops',
  'foes',
  'heroSelect',
  'heroName',
  'character',
  'intro',
  'caverun',
  'revive',
] as const;
export type SceneKey = (typeof SCENE_KEYS)[number];

export interface DebugParams {
  scene?: SceneKey;
  /** A passage id, or with `?scene=caverun` a trial id (`cave-creation`). */
  encounter?: string;
  seed?: number;
  autoAnswer?: 'correct' | 'wrong';
  /** Specials unlocked without collecting orbs, e.g. `?specials=sword,shield`. */
  specials?: SpecialId[];
  /** Starting Faith meter, e.g. `?faith=5` to test the ultimate. */
  faith?: number;
  /** Starting energy for specials, e.g. `?energy=10` (otherwise what the reading collected). */
  energy?: number;
  /** Health the hero starts a fight with, e.g. `?hp=10` to test a defeat. */
  hp?: number;
  /** `?narration=off`: silent reading that waits the estimated time (tests). */
  narrationOff: boolean;
  /** `?clip=slash` with `?scene=rig`: contact sheet of one hero animation. */
  clip?: string;
  /** `?env=garden` with `?scene=backdrops`: which environment to show first. */
  env?: string;
  /** `?unlockAll=1`: every passage open on the passage screen. */
  unlockAll: boolean;
  /** `?autoCollect=1`: orbs collect themselves (accessibility setting, until Phase 5 settings). */
  autoCollect: boolean;
  /** `?oneShot=1`: every damaging hit defeats the foe, to get through fights quickly. */
  oneShot: boolean;
  /** `?map=egypt` with `?scene=map`: which map to show. */
  map?: MapId;
  /** `?hero=girl`: draw this hero whatever the save says. */
  hero?: 'boy' | 'girl';
  /**
   * `?heroArt=pixel` (dev server only): draw the heroes from the old pixel-art sheets
   * (src/assets/hero/hero.png, hero-girl.png) instead of the smooth ones, to compare.
   */
  heroArt?: 'pixel';
  /** `?name=Sam`: show this hero name whatever the save says (and fill the name screen). */
  name?: string;
  /** `?habits=off`: every foe just hits (no charges, burns or habit cards). */
  habitsOff: boolean;
  fast: boolean;
  freeze: boolean;
  /** `?scene=foes&bakeoff=1`: show each rig foe once per finisher, side by side. */
  bakeoff: boolean;
  fps: boolean;
}

const ENCOUNTER_ID = /^[a-z0-9-]{1,40}$/;

export function parseDebugParams(search: string): DebugParams {
  const p = new URLSearchParams(search);
  const flag = (name: string) => p.get(name) === '1' || p.get(name) === 'true';

  const result: DebugParams = {
    fast: flag('fast'),
    freeze: flag('freeze'),
    bakeoff: flag('bakeoff'),
    fps: flag('fps'),
    narrationOff: p.get('narration') === 'off',
    autoCollect: flag('autoCollect'),
    unlockAll: flag('unlockAll'),
    oneShot: flag('oneShot'),
    habitsOff: p.get('habits') === 'off',
  };

  const scene = p.get('scene');
  if (scene && (SCENE_KEYS as readonly string[]).includes(scene)) result.scene = scene as SceneKey;

  const encounter = p.get('encounter');
  if (encounter && ENCOUNTER_ID.test(encounter)) result.encounter = encounter;

  const seed = p.get('seed');
  if (seed !== null && /^\d{1,10}$/.test(seed)) result.seed = Number(seed) >>> 0;

  const hero = p.get('hero');
  if (hero === 'boy' || hero === 'girl') result.hero = hero;
  if (p.get('heroArt') === 'pixel') result.heroArt = 'pixel';

  const name = p.get('name');
  if (name !== null) {
    const clean = cleanHeroName(name);
    if (clean) result.name = clean;
  }

  const map = p.get('map');
  if (map && (MAP_IDS as readonly string[]).includes(map)) result.map = map as MapId;

  const auto = p.get('autoAnswer');
  if (auto === 'correct' || auto === 'wrong') result.autoAnswer = auto;

  const specials = p.get('specials');
  if (specials !== null) {
    const ids = specials
      .split(',')
      .filter((s): s is SpecialId => (SPECIAL_IDS as readonly string[]).includes(s));
    result.specials = [...new Set(ids)];
  }

  const clip = p.get('clip');
  if (clip && /^[a-zA-Z]{1,20}$/.test(clip)) result.clip = clip;

  const env = p.get('env');
  if (env && /^[a-z-]{1,20}$/.test(env)) result.env = env;

  const energy = p.get('energy');
  if (energy !== null && /^\d{1,2}$/.test(energy)) result.energy = Number(energy);

  const hp = p.get('hp');
  if (hp !== null && /^[1-9]\d{0,2}$/.test(hp)) result.hp = Number(hp);

  const faith = p.get('faith');
  if (faith !== null && /^\d{1,2}$/.test(faith)) result.faith = Number(faith);

  return result;
}
