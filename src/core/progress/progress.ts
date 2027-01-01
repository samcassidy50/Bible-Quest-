import { z } from 'zod';
import { SPECIAL_IDS, type SpecialId } from '../battle/types';
import { ITEM_IDS, RUNE_SLOTS, type ItemId } from '../battle/runes';
import { RECIPE_IDS } from '../battle/recipes';
import { cleanHeroName } from './heroName';

/**
 * Player progression (docs/DESIGN.md §2.5): stars per passage, unlocks in reading order,
 * blessings set in the hero's items (core/progress/runes.ts), and settings. Pure functions over a versioned, validated save.
 */

// ── Stars ──────────────────────────────────────────────────────────────────

export type Stars = 1 | 2 | 3;

/** 1 star for a win, 2 for ≥ 60% correct, 3 for ≥ 90% correct (no questions asked = 3). */
export function starsFor(correct: number, asked: number): Stars {
  const accuracy = asked === 0 ? 1 : correct / asked;
  if (accuracy >= 0.9) return 3;
  if (accuracy >= 0.6) return 2;
  return 1;
}

// ── Settings ───────────────────────────────────────────────────────────────

export const READING_SPEEDS = { slow: 0.75, normal: 0.9, fast: 1.05 } as const;
export type ReadingSpeed = keyof typeof READING_SPEEDS;

/** Seconds per question when the optional timer is on. */
export const QUESTION_TIME_S = 20;

// ── Save data ──────────────────────────────────────────────────────────────

/**
 * Version 2 (2026-11-25): Genesis was re-split into longer passages with new ids, so progress
 * from version 1 no longer lines up. Loading a version 1 save keeps only its settings.
 */
export const SAVE_VERSION = 2;

/**
 * A record or list that keeps its good entries when some are damaged (or from a newer version of
 * the game), so one bad entry never costs the player all the others.
 */
const goodEntries = <T extends z.ZodTypeAny>(entry: T) =>
  z
    .record(z.unknown())
    .catch({})
    .transform((all) => {
      const good: Record<string, z.output<T>> = {};
      for (const [key, value] of Object.entries(all)) {
        const parsed = entry.safeParse(value);
        if (parsed.success) good[key] = parsed.data as z.output<T>;
      }
      return good;
    });
const goodItems = <T extends z.ZodTypeAny>(item: T) =>
  z
    .array(z.unknown())
    .catch([])
    .transform((all) =>
      all.flatMap((value) => {
        const parsed = item.safeParse(value);
        return parsed.success ? [parsed.data as z.output<T>] : [];
      }),
    );

/** A blessing slot holds the id of the passage that awarded the blessing, or null when empty. */
const slotsSchema = z
  .array(z.string().nullable().catch(null))
  .catch([])
  .transform((a) => Array.from({ length: RUNE_SLOTS }, (_, i) => a[i] ?? null));

export const emptyRuneSlots = (): Record<ItemId, (string | null)[]> =>
  Object.fromEntries(ITEM_IDS.map((id) => [id, Array<null>(RUNE_SLOTS).fill(null)])) as Record<
    ItemId,
    (string | null)[]
  >;

export const saveSchema = z.object({
  version: z.literal(SAVE_VERSION),
  completed: goodEntries(
    z.object({
      stars: z.union([z.literal(1), z.literal(2), z.literal(3)]),
      // Only the best score is lost when it is damaged, not the win.
      bestAccuracy: z.number().min(0).max(1).catch(0),
    }),
  ),
  heard: z.array(z.string()).catch([]),
  /** Question ids already asked, so the next battle asks new ones first (see recordAsked). */
  asked: z.array(z.string()).catch([]),
  /** Map locations whose reveal animation has played. */
  seenOnMap: z.array(z.string()).catch([]),
  /** The guardian angel's intro has played (docs/intro-script.md). */
  introSeen: z.boolean().catch(false),
  /** Foe habits whose card has been shown (core/battle/habits.ts). */
  habitsSeen: z.array(z.string()).catch([]),
  /** The player has blocked by tapping, so foes stop waiting longer, with the "Tap to block!" hint. */
  blockLearned: z.boolean().catch(false),
  /**
   * Blessings set in each item's slots. Saves from before blessings had `upgrades` instead; that field
   * is dropped on load (zod strips unknown keys) and the stars stay as the passage scores.
   */
  runes: z
    .object({
      sword: slotsSchema,
      shield: slotsSchema,
      breastplate: slotsSchema,
      sandals: slotsSchema,
    })
    .catch(emptyRuneSlots),
  /**
   * Blessings forged at the Forge, in order (core/progress/runes.ts): each new blessing's id
   * (`forge-<n>`), the recipe, and the two blessings it used up. Replayed against the rules on
   * load, so a save can't forge what they don't allow.
   */
  forged: goodItems(
    z.object({
      id: z.string(),
      recipe: z.enum(RECIPE_IDS),
      from: z.tuple([z.string(), z.string()]),
    }),
  ),
  /** Recipes the player has seen at the Forge (newer ones make the Equipment and Forge buttons glow). */
  recipesSeen: z.array(z.string()).catch([]),
  /** Story cards whose window the player has seen light up (core/progress/storyCards.ts). */
  cardsSeen: z.array(z.string()).catch([]),
  /** Cave Run trials won (core/caveRun): wins per trial id. The first win gives its stones. */
  trials: goodEntries(z.object({ wins: z.number().int().min(0) })),
  settings: z
    .object({
      sound: z.boolean().catch(true),
      /** Background music (separate from the sound effects). */
      music: z.boolean().catch(true),
      narration: z.boolean().catch(true),
      readingSpeed: z.enum(['slow', 'normal', 'fast']).catch('normal'),
      autoCollect: z.boolean().catch(false),
      timer: z.boolean().catch(false),
      /** Cave Run: obstacles stop and wait while a question is up (no time limit). */
      caveSlow: z.boolean().catch(false),
      /** Any tap while the block ring is up softens the blow (core/battle/block.ts). */
      easyBlock: z.boolean().catch(false),
      /**
       * Questions are read aloud, and so is each answer the player taps; a separate Confirm button
       * locks the answer in (for players still learning to read).
       */
      readQuestions: z.boolean().catch(true),
      /** Dev builds only: foes fall in one hit and every reading can be skipped. */
      quickTest: z.boolean().catch(false),
      /** Dev and test builds only: every passage on the map is open. */
      unlockAll: z.boolean().catch(false),
      /** The hero the player chose; null until they pick one (then the choose screen shows). */
      hero: z.enum(['boy', 'girl']).nullable().catch(null),
      /**
       * The name the player gave their hero (core/progress/heroName.ts); null until they name it
       * or if they skipped (then "Pilgrim" is shown). Kept on the device only.
       */
      heroName: z
        .string()
        .nullable()
        .catch(null)
        .transform((n) => (n === null ? null : cleanHeroName(n))),
    })
    .catch({
      sound: true,
      music: true,
      narration: true,
      readingSpeed: 'normal',
      autoCollect: false,
      timer: false,
      caveSlow: false,
      easyBlock: false,
      readQuestions: true,
      quickTest: false,
      unlockAll: false,
      hero: null,
      heroName: null,
    }),
});

export type SaveData = z.infer<typeof saveSchema>;
export type Settings = SaveData['settings'];
export type HeroKind = 'boy' | 'girl';

export function newSave(): SaveData {
  return saveSchema.parse({
    version: SAVE_VERSION,
    completed: {},
    heard: [],
    asked: [],
    seenOnMap: [],
    runes: {},
    forged: [],
    recipesSeen: [],
    cardsSeen: [],
    trials: {},
    settings: {},
  });
}

/**
 * Reads stored JSON. Unknown or corrupt data never crashes the game: bad fields fall back to
 * defaults, a version 1 save keeps its settings only, and anything unreadable (or from another
 * version) starts a fresh save.
 */
export function loadSave(raw: string | null | undefined): SaveData {
  if (!raw) return newSave();
  try {
    const json: unknown = JSON.parse(raw);
    const parsed = saveSchema.safeParse(json);
    if (parsed.success) return parsed.data;
    const old = json as { version?: unknown; settings?: unknown } | null;
    if (old?.version === 1) {
      return { ...newSave(), settings: saveSchema.shape.settings.parse(old.settings ?? {}) };
    }
    return newSave();
  } catch {
    return newSave();
  }
}

// ── Queries and updates (all return new objects) ──────────────────────────

/**
 * The wins on the passages of this build. The save may hold others, of a hidden book this build
 * leaves out (core/content/hiddenBooks.ts): they stay there but count for nothing meanwhile.
 */
export function wonPassages(
  save: SaveData,
  passages: readonly { id: string }[],
): SaveData['completed'][string][] {
  return passages.flatMap((p) => save.completed[p.id] ?? []);
}

export function totalStars(save: SaveData, passages: readonly { id: string }[]): number {
  return wonPassages(save, passages).reduce((sum, c) => sum + c.stars, 0);
}

/** Records a win; keeps the best stars and accuracy. Returns whether it was a new best. */
export function recordVictory(
  save: SaveData,
  encounterId: string,
  correct: number,
  asked: number,
): { save: SaveData; stars: Stars; newBest: boolean } {
  const stars = starsFor(correct, asked);
  const accuracy = asked === 0 ? 1 : correct / asked;
  const prev = save.completed[encounterId];
  const newBest = !prev || stars > prev.stars;
  const entry = {
    stars: (prev ? Math.max(prev.stars, stars) : stars) as Stars,
    bestAccuracy: Math.max(prev?.bestAccuracy ?? 0, accuracy),
  };
  return {
    save: { ...save, completed: { ...save.completed, [encounterId]: entry } },
    stars,
    newBest,
  };
}

export function markHeard(save: SaveData, encounterId: string): SaveData {
  return save.heard.includes(encounterId) ? save : { ...save, heard: [...save.heard, encounterId] };
}

/**
 * Records that a question was asked. Once every question of its passage has been asked, that
 * passage's list starts over (keeping only this one, so it isn't the first asked next time).
 */
export function recordAsked(
  save: SaveData,
  questionId: string,
  passageQuestionIds: readonly string[],
): SaveData {
  const asked = save.asked.includes(questionId) ? save.asked : [...save.asked, questionId];
  const allAsked = passageQuestionIds.every((id) => asked.includes(id));
  if (!allAsked) return asked === save.asked ? save : { ...save, asked };
  return {
    ...save,
    asked: [...asked.filter((id) => !passageQuestionIds.includes(id)), questionId],
  };
}

/** The first passage is always open; each later one opens when the one before it is won. */
export function isUnlocked(save: SaveData, orderedIds: readonly string[], id: string): boolean {
  const i = orderedIds.indexOf(id);
  if (i <= 0) return i === 0;
  return orderedIds[i - 1]! in save.completed;
}

export function updateSettings(save: SaveData, patch: Partial<Settings>): SaveData {
  return { ...save, settings: { ...save.settings, ...patch } };
}

export function resetProgress(save: SaveData): SaveData {
  return { ...newSave(), settings: save.settings };
}

/** Records that these map locations have been shown (so their reveal plays only once). */
export function markSeenOnMap(save: SaveData, ids: readonly string[]): SaveData {
  const add = ids.filter((id) => !save.seenOnMap.includes(id));
  return add.length === 0 ? save : { ...save, seenOnMap: [...save.seenOnMap, ...add] };
}

export function markBlockLearned(save: SaveData): SaveData {
  return save.blockLearned ? save : { ...save, blockLearned: true };
}

export function markIntroSeen(save: SaveData): SaveData {
  return save.introSeen ? save : { ...save, introSeen: true };
}

/** Records that these foe habits have been explained, so each card shows only once. */
export function markHabitsSeen(save: SaveData, habits: readonly string[]): SaveData {
  const add = habits.filter((h) => !save.habitsSeen.includes(h));
  return add.length === 0 ? save : { ...save, habitsSeen: [...save.habitsSeen, ...add] };
}

/**
 * Armor earned along the map: each passage can award a special (or the ultimate) the first time
 * it is won. The hero starts with only the basic attack.
 */
export function ownedArmor(
  save: SaveData,
  encounters: readonly { id: string; unlocks?: SpecialId | 'ultimate' }[],
): { specials: SpecialId[]; ultimate: boolean } {
  const earned = new Set(
    encounters.filter((e) => e.unlocks && e.id in save.completed).map((e) => e.unlocks),
  );
  return { specials: SPECIAL_IDS.filter((id) => earned.has(id)), ultimate: earned.has('ultimate') };
}

// ── Cave Run trials ────────────────────────────────────────────────────────

/** Records a Cave Run win. `firstWin` is true the first time, when its treasure and blessings are found. */
export function recordTrialWin(
  save: SaveData,
  trialId: string,
): { save: SaveData; firstWin: boolean } {
  const wins = save.trials[trialId]?.wins ?? 0;
  return {
    save: { ...save, trials: { ...save.trials, [trialId]: { wins: wins + 1 } } },
    firstWin: wins === 0,
  };
}

/** The rewards the player has found: each won trial's reward, in trial order. */
export function ownedTrialRewards<R>(
  save: SaveData,
  trials: readonly { id: string; reward: R }[],
): R[] {
  return trials.filter((t) => (save.trials[t.id]?.wins ?? 0) > 0).map((t) => t.reward);
}
