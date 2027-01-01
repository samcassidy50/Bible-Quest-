import { TEST_HOOKS_ENABLED } from '../config';
import type { SaveData } from '../core/progress/progress';

/** Read-only game state for Playwright/Maestro assertions (docs/DESIGN.md §8.2). */
export interface BattleTestState {
  encounter: string;
  phase: string;
  wave: number;
  waveCount: number;
  heroHp: number;
  heroMaxHp: number;
  foeId: string;
  /** Sprite art the current foe uses (null = placeholder shape). */
  foeSprite: string | null;
  /** Sprite-foe states played by the current foe, oldest first. */
  foeAnims: string[];
  /** How far from the hero the last foe attack was made (null before the first). */
  foeStrikeGap: number | null;
  foeHp: number;
  /** HP the foe's bar is showing (lags `foeHp` until the hit lands). */
  foeBarHp: number;
  /** The second foe of a pair while it stands (null for a single foe), and its HP. */
  backFoeId: string | null;
  backFoeHp: number;
  /** What each standing foe will do on its next turn (core/battle/habits.ts). */
  nextMove: string;
  backNextMove: string | null;
  /** Armor left on each foe (0 = none), and whether the Sword button warns of thorns. */
  foeArmor: number;
  backFoeArmor: number;
  thornWarning: boolean;
  /** Next-move badges showing right now. */
  moveBadges: number;
  /** What the Sling has done to each foe: none, stunned, weakened or guarded. */
  stun: string;
  backStun: string;
  /** Turns the hero will still burn for. */
  burnTicks: number;
  /** Title of the open habit card, or null. */
  habitCard: string | null;
  /** Which foe of a pair single-target hits land on. */
  target: 'front' | 'back';
  faith: number;
  blocks: number;
  /** The tap-to-block ring is up and waiting for its one tap (target `block`). */
  blockRing: boolean;
  /** How each foe attack was met by tapping this fight, oldest first (not those the Shield took). */
  guards: string[];
  available: string[];
  /** Owned specials the hero can afford right now. */
  unlocked: string[];
  energy: number;
  ultimateUnlocked: boolean;
  /** Armor the angel is presenting right now. */
  gift: string | null;
  /** Blessing (rune id) on the new-blessing card, opened by tapping the stone. */
  blessing: string | null;
  /**
   * The blessing stone the last foe left on a first win, while it waits for a tap (target
   * `blessing-stone`); `hint` once the arrow bounces over it. Null otherwise.
   */
  stone: { rune: string; hint: boolean } | null;
  /** The win screen is done (after any blessing card): wait for this before tapping its buttons. */
  winSettled: boolean;
  /** `selected`: read-aloud mode's answer tapped but not yet confirmed. */
  question: { id: string; answerIndex: number; choices: number; selected: number | null } | null;
  feedback: 'correct' | 'wrong' | null;
  result: 'VICTORY' | 'DEFEAT' | null;
  asked: number;
  correct: number;
  /** Hero animation clips started this fight, oldest first. */
  heroAnims: string[];
  /** POWER UP bursts shown after right answers this fight. */
  powerUps: number;
  /** Text the question voice read this fight (questions and tapped answers), oldest first. */
  spoken: string[];
}

/** One phrase of the revive prayer read aloud: its index and the recorded clip's URL, if played. */
export interface RevivePhraseRead {
  line: number;
  clip: string | null;
}

export interface ScriptureTestState {
  encounter: string;
  /** Which reading section this is (0-based), and how many the passage has. */
  section: number;
  sectionCount: number;
  /** Energy carried in from the fights before this reading (shown with the new orbs' energy). */
  carriedEnergy: number;
  durationMs: number;
  elapsedMs: number;
  narrationDone: boolean;
  /** Every verse reference in the passage, in order. */
  verseRefs: string[];
  /** Verses the voice has finished reading in the current reading, in order. */
  spokenRefs: string[];
  /** Verses read from a recorded clip (the rest use the device voice, or silence when off). */
  recordedRefs: string[];
  /** Left edge of the scrolling verse text and its width (game px); the spoken word sits mid-screen. */
  tickerX: number;
  tickerWidth: number;
  orbs: { id: string; status: string; atMs: number }[];
  /** Energy gained from the orbs collected in this reading (Sandals make each worth more). */
  energy: number;
  /** Fraction of max HP the Breastplate's heal orb restores when the fight resumes (0 if not collected). */
  healed: number;
  collected: string[];
  canSkip: boolean;
  fullTextOpen: boolean;
  /** The Full text panel's verses are taller than the panel and scroll. */
  fullTextScrollable: boolean;
  /** How far (px) the Full text panel's verses have been scrolled down. */
  fullTextScrolled: number;
  finishing: boolean;
  readings: number;
}

/** The Cave Run (scenes/caveRun): the run as core/caveRun sees it. */
export interface CaveRunTestState {
  trial: string;
  /** running (toward an obstacle), question (paused), clearing, missed, won or lost. */
  phase: string;
  correctCount: number;
  toWin: number;
  /** Question ids asked this run, in order. */
  asked: string[];
  /** The question showing (null while running and after it is answered). */
  question: { id: string; prompt: string; answerIndex: number; choices: number } | null;
  /** The obstacle coming or in front of the hero (pit, rock or spikes), or null. */
  obstacle: string | null;
  /** After a miss: the question, the answer picked (null = time ran out) and the right answer. */
  missed: { id: string; chosen: number | null; answer: string } | null;
  /** 0 = just appeared, 1 = stopped in front of the hero. */
  obstacleProgress: number;
  /** The time bar: 1 (full) to 0 while a question is up; null otherwise and in slow mode. */
  timeLeft: number | null;
  slowMode: boolean;
  /** The cave's painted layers in use (sky, far, mid, ground, ceiling). */
  painted: string[];
  /** After a win: the trial's treasure id (first win only), and whether it was the first. */
  reward: string | null;
  firstWin: boolean | null;
  /**
   * Stones on the treasure chamber floor still waiting for a tap (key: blessing kind or treasure
   * id; hint: its arrow is bouncing), the keys tapped so far, and the one whose card is open.
   */
  stones: { key: string; hint: boolean }[];
  collected: string[];
  card: string | null;
  /** The end screen (treasure, or the wrong-answer screen) is showing. */
  ended: boolean;
}

export interface TestState {
  ready: boolean;
  scene: string | null;
  platform: string;
  seed: number;
  paused: boolean;
  /** True while an animation is playing and taps are ignored. */
  busy: boolean;
  gameWidth: number;
  gameHeight: number;
  /** Centres of tappable things, in game coordinates (convert with the canvas box). */
  targets: Record<string, { x: number; y: number }>;
  battle: BattleTestState | null;
  scripture: ScriptureTestState | null;
  caveRun: CaveRunTestState | null;
  /** Map: each side cave (Cave Run trial) and its state (hidden, open or done). */
  mapTrials: { id: string; state: string }[] | null;
  /** Sound effect cues played, newest last. */
  sounds: string[];
  /** The background music track playing (or waiting for the first tap), null if none. */
  music: string | null;
  /** The music is paused because the app is in the background. */
  musicSuspended: boolean;
  /** The player's save as currently held in memory. */
  save: SaveData | null;
  /** Passage select: each passage, whether it is open, and its best stars. */
  map: { id: string; open: boolean; state: string; stars: number }[] | null;
  /** Map: which map is shown (`genesis`, `egypt`, `john-1`…). */
  mapId: string | null;
  /** Map: a reveal animation is playing. */
  mapRevealing: boolean;
  /** Map: the location whose card is open. */
  mapCard: string | null;
  /** Map: the text lines on that card (title, reference, stars…), empty when none is open. */
  mapCardText: string[];
  /** True while the map shows the "Choose your path" sign at a fork. */
  mapChoosing: boolean;
  /** Map: the Equipment button glows for a new Forge recipe. */
  mapEquipmentGlow: boolean;
  /** Map: the Story Cards button glows for a window not yet seen lit. */
  mapCardsGlow: boolean;
  /** Backdrop viewer: the passage on screen. */
  backdrop: string | null;
  /** The passage whose smooth picture the last backdrop made shows, or null if it is not loaded. */
  backdropPicture: string | null;
  /** Backdrop viewer: tweens running in the scene (a new layout must replace the effects' loops). */
  backdropTweens: number;
  /** Story Cards: the card opened large, or null on the wall of windows. */
  cardOpen: string | null;
  /** Story Cards: the page of the wall on screen (0-based), its windows, and how many are lit in all. */
  cards: {
    page: number;
    pages: number;
    earned: number;
    total: number;
    shown: { id: string; lit: boolean; gold: boolean; painted: boolean }[];
    /** Windows lighting up for the first time on this page. */
    fresh: string[];
  } | null;
  /** Story Cards: the open passage is taller than its page and scrolls. */
  cardScrollable: boolean;
  /** Story Cards: how far (px) the open passage has been scrolled down. */
  cardScrolled: number;
  /** Story Cards: windows on the wall playing their second of movement now. */
  cardsMoving: string[];
  /** Story Cards: passages whose movement is in memory (only this page of the wall's). */
  cardMovesLoaded: string[];
  /** Foe gallery: the passage on screen and the sprite each of its foes uses (null = placeholder). */
  foeGallery: {
    encounter: string;
    foes: (string | null)[];
    /** Foes on screen whose art is still an AI draft (tagged DRAFT). */
    drafts: string[];
    /** Which button is picked: the whole loop, or one animation on repeat. */
    mode: 'loop' | 'idle' | 'move' | 'attack' | 'heavy' | 'hurt' | 'death' | 'guard' | 'trick';
    /** What each foe on screen is playing now (null until it starts). */
    playing: (string | null)[];
    /** The mode buttons' centres, as fractions of the screen's width and height. */
    buttons: { mode: string; x: number; y: number }[];
  } | null;
  /** Character sheet: the hero shown, each stat's value, and the armor shown. */
  character: { hero: string; stats: { id: string; value: string }[]; armor: string[] } | null;
  /**
   * Equipment screen as last drawn: the item opened (null on the item buttons), the blessing picked and
   * the blessings waiting in the bag (only that item's when one is open).
   */
  runes: {
    item: string | null;
    selected: string | null;
    bag: string[];
    /** The Forge button is shown (a recipe has been found), and glowing (a new one). */
    forge: { shown: boolean; glowing: boolean };
  } | null;
  /**
   * The Forge screen: the recipes found, those the hero has the ingredients for, the one chosen,
   * and the id of the blessing just forged (null until one is).
   */
  forge: {
    known: string[];
    ready: string[];
    selected: string | null;
    made: string | null;
    /** The fire's loop is playing (false: the still painting shows). */
    burning: boolean;
  } | null;
  /** Which hero sheet the last hero sprite drew ('boy' or 'girl'). */
  heroSkin: string | null;
  /** The hero's sword is glowing (lit by a right answer, out after the strike lands). */
  heroBladeGlow: boolean;
  /** Sparks the glowing sword has thrown off so far. */
  heroBladeSparks: number;
  /** Golden afterimages the hero has left while charging in after a right answer. */
  heroAfterimages: number;
  /** Explosions shown where powered blows have landed so far. */
  hitExplosions: number;
  /**
   * After a defeat: phrases of the prayer prayed so far, whether a tap prays the next one, and
   * whether the hero has risen at full life, and whether "Full of life again!" was shown (the
   * intro leaves it out).
   */
  revive: {
    prayed: number;
    phrases: number;
    ready: boolean;
    revived: boolean;
    cheered: boolean;
    /**
     * Each phrase read aloud, oldest first (a tap on a prayed phrase reads it again): the URL of
     * the recorded clip played, or null when narration is off or the phrase has no clip.
     */
    read: RevivePhraseRead[];
    /** The angel's left edge and the beam's right edge (null: she is not in this prayer). */
    angel: { left: number; beamRight: number } | null;
  } | null;
  /**
   * The guardian angel's intro: the step playing (index into INTRO_STEPS), what it waits for
   * (a tap on the angel's words, orbs, an answer, the prayer), the line shown, energy gathered,
   * foes on screen, and whether it has finished (or was skipped).
   */
  /** Name your hero screen: what the field holds (cleaned) and whether Start is enabled. */
  heroName: { value: string; valid: boolean } | null;
  /** Text drawn with the hero's name, by place (`title`, `map`, `result`, `armor`…). */
  nameShown: Record<string, string>;
  intro: {
    step: number;
    steps: number;
    kind: string;
    waiting: 'tap' | 'orbs' | 'question' | 'prayer' | null;
    line: string | null;
    energy: number;
    foes: number;
    done: boolean;
  } | null;
}

declare global {
  interface Window {
    __TEST__?: Readonly<TestState>;
  }
}

let state: TestState = {
  ready: false,
  scene: null,
  platform: 'web',
  seed: 0,
  paused: false,
  busy: false,
  gameWidth: 0,
  gameHeight: 0,
  targets: {},
  battle: null,
  scripture: null,
  caveRun: null,
  mapTrials: null,
  sounds: [],
  music: null,
  musicSuspended: false,
  save: null,
  map: null,
  mapId: null,
  mapRevealing: false,
  mapCard: null,
  mapCardText: [],
  mapChoosing: false,
  mapEquipmentGlow: false,
  mapCardsGlow: false,
  backdrop: null,
  backdropPicture: null,
  backdropTweens: 0,
  cardOpen: null,
  cards: null,
  cardScrollable: false,
  cardScrolled: 0,
  cardsMoving: [],
  cardMovesLoaded: [],
  foeGallery: null,
  heroSkin: null,
  heroBladeGlow: false,
  heroBladeSparks: 0,
  heroAfterimages: 0,
  hitExplosions: 0,
  character: null,
  runes: null,
  revive: null,
  forge: null,
  heroName: null,
  nameShown: {},
  intro: null,
};

export function updateTestState(patch: Partial<TestState>): void {
  if (!TEST_HOOKS_ENABLED) return;
  state = { ...state, ...patch };
  window.__TEST__ = Object.freeze({ ...state });
}

/** Records a piece of text drawn with the hero's name (tests check the name reaches each place). */
export function recordNameShown(place: string, text: string): void {
  updateTestState({ nameShown: { ...state.nameShown, [place]: text } });
}
