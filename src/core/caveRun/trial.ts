import { z } from 'zod';
import { RUNE_IDS, type RuneId } from '../battle/runes';
import { RECIPE_IDS, type RecipeId } from '../battle/recipes';
import { TUNING } from '../battle/tuning';
import { formatReference, parsePassage } from '../content/bible';
import type { Encounter, Question } from '../content/types';
import { TRIAL_NODES } from '../map/worldMap';

/**
 * Cave Run trials: an optional side cave after a group of passages (docs/DESIGN.md §2.7). A trial
 * file (content/trials/<id>.json) names the group's passages, the questions it draws from (by
 * id: their text stays in the encounter files) and what the treasure chamber holds: its treasure
 * and blessings, lying on the floor as stones for the player to tap on the first win.
 */

const id = z.string().regex(/^[a-z0-9-]{1,40}$/, 'lowercase letters, digits and dashes');

/** The trial's treasure, one of the stones on the first win. Kinds are a union so others can be added later. */
const treasureReward = z
  .object({
    /** A keepsake shown on the map and in the treasure chamber: no effect on battles. */
    kind: z.literal('treasure'),
    id,
    name: z.string().min(1),
    /** Emoji glyph drawn for it until it has art. */
    icon: z.string().min(1).max(8),
  })
  .strict();

export const trialRewardSchema = z.discriminatedUnion('kind', [treasureReward]);
export type TrialReward = z.infer<typeof trialRewardSchema>;

export const trialFileSchema = z
  .object({
    id,
    title: z.string().min(1),
    /** The group's passages, in reading order; the cave forks off the last one. */
    passages: z.array(id).min(1),
    /** Question ids from those passages (no copied text). */
    questions: z.array(z.string()).min(1),
    reward: trialRewardSchema,
    /**
     * The blessings lying beside the treasure (one stone each), real blessings set into items
     * like a passage's. With the treasure and any recipe they make TUNING.caveRun.stones stones.
     */
    blessings: z
      .array(z.enum(RUNE_IDS))
      .refine((b) => new Set(b).size === b.length, 'a blessing kind is listed twice'),
    /** A Forge recipe lying beside them as a scroll stone (core/battle/recipes.ts). */
    recipe: z.enum(RECIPE_IDS).optional(),
  })
  .strict()
  .refine(
    (f) => f.blessings.length + (f.recipe ? 1 : 0) === TUNING.caveRun.stones - 1,
    `list ${TUNING.caveRun.stones - 1} blessings and recipes beside the treasure`,
  );

export type TrialFile = z.infer<typeof trialFileSchema>;

export interface Trial {
  id: string;
  title: string;
  passages: readonly string[];
  /** Display reference for the group, e.g. "Genesis 1:1–2:25". */
  reference: string;
  questions: readonly Question[];
  reward: TrialReward;
  /** Blessing kinds found beside the treasure on the first win. */
  blessings: readonly RuneId[];
  /** The Forge recipe found beside them, if any. */
  recipe?: RecipeId;
}

/** How long a question may be and still fit one line with 2–3 big buttons. */
export const CAVE_LIMITS = { promptChars: 52, choiceChars: 26, choices: 3 } as const;

/** The most questions one run can ask: a miss ends the run, so only the right answers. */
export function questionsNeeded(t: { correctToWin: number } = TUNING.caveRun) {
  return t.correctToWin;
}

/** The text a question shows in the cave: its short form if it has one, else the question. */
export function caveText(q: Question): {
  prompt: string;
  choices: readonly string[];
  answerIndex: number;
} {
  return q.short ?? q;
}

/** Why a question is too long for the cave (empty if it fits). */
export function caveFitProblems(q: Question): string[] {
  const t = caveText(q);
  const out: string[] = [];
  if (t.prompt.length > CAVE_LIMITS.promptChars)
    out.push(
      `prompt is ${t.prompt.length} characters (cave limit ${CAVE_LIMITS.promptChars}); add a "short" form`,
    );
  // Every choice may be shown, since four-choice questions show the answer and two others.
  for (const c of t.choices)
    if (c.length > CAVE_LIMITS.choiceChars)
      out.push(
        `choice "${c}" is ${c.length} characters (cave limit ${CAVE_LIMITS.choiceChars}); add a "short" form`,
      );
  return out;
}

/**
 * Checks a trial against the content: every passage and question exists, every question belongs
 * to the group and fits the cave, every passage gives at least one question, the pool is big
 * enough for the longest run, and the map has the cave fork after the group's last passage.
 */
export function validateTrial(f: TrialFile, encounters: readonly Encounter[]): string[] {
  const errors: string[] = [];
  const byId = new Map(encounters.map((e) => [e.id, e]));
  for (const p of f.passages) if (!byId.has(p)) errors.push(`passage "${p}" does not exist`);
  const ownerOf = new Map<string, Encounter>();
  for (const e of encounters) for (const q of e.questions) ownerOf.set(q.id, e);

  const seen = new Set<string>();
  const used = new Set<string>();
  for (const qid of f.questions) {
    if (seen.has(qid)) errors.push(`question "${qid}" is listed twice`);
    seen.add(qid);
    const owner = ownerOf.get(qid);
    if (!owner) {
      errors.push(`question "${qid}" does not exist`);
      continue;
    }
    if (!f.passages.includes(owner.id)) {
      errors.push(`question "${qid}" is from ${owner.id}, which is not in this trial's passages`);
      continue;
    }
    used.add(owner.id);
    const q = owner.questions.find((x) => x.id === qid)!;
    for (const p of caveFitProblems(q)) errors.push(`${qid}: ${p}`);
  }
  for (const p of f.passages)
    if (byId.has(p) && !used.has(p)) errors.push(`no questions from passage "${p}"`);
  const need = questionsNeeded();
  if (f.questions.length < need)
    errors.push(
      `${f.questions.length} questions; a run can ask ${need}, so list at least that many`,
    );

  const node = TRIAL_NODES.find((n) => n.id === f.id);
  const last = f.passages[f.passages.length - 1];
  if (!node) errors.push(`no cave on the map for "${f.id}" (TRIAL_NODES in core/map/worldMap.ts)`);
  else if (node.after !== last)
    errors.push(`the cave forks off ${node.after}, but the trial's last passage is ${last}`);
  return errors;
}

/** Validates a raw trial file and resolves its questions. Throws with every problem listed. */
export function buildTrial(
  raw: unknown,
  encounters: readonly Encounter[],
  source = 'trial',
): Trial {
  const parsed = trialFileSchema.safeParse(raw);
  if (!parsed.success) {
    const issues = parsed.error.issues.map(
      (i) => `  - ${i.path.join('.') || '(root)'}: ${i.message}`,
    );
    throw new Error(`${source}: invalid file\n${issues.join('\n')}`);
  }
  const f = parsed.data;
  const errors = validateTrial(f, encounters);
  if (errors.length > 0)
    throw new Error(`${source} (${f.id}):\n${errors.map((e) => `  - ${e}`).join('\n')}`);
  const all = new Map(encounters.flatMap((e) => e.questions.map((q) => [q.id, q] as const)));
  const group = f.passages.map((p) => encounters.find((e) => e.id === p)!);
  return {
    id: f.id,
    title: f.title,
    passages: f.passages,
    reference: groupReference(group.map((e) => e.passage)),
    questions: f.questions.map((q) => all.get(q)!),
    reward: f.reward,
    blessings: f.blessings,
    ...(f.recipe ? { recipe: f.recipe } : {}),
  };
}

/** "GEN 1:1-5" … "GEN 2:18-25" → "Genesis 1:1–2:25" (one passage reads as it is). */
export function groupReference(passages: readonly string[]): string {
  const a = parsePassage(passages[0]!);
  const b = parsePassage(passages[passages.length - 1]!);
  if (passages.length === 1) return formatReference(a);
  const name = formatReference(a).split(' ').slice(0, -1).join(' ');
  const end = a.chapter === b.chapter ? `${b.to}` : `${b.chapter}:${b.to}`;
  return `${name} ${a.chapter}:${a.from}–${end}`;
}

/** Cross-trial checks: unique trial ids and unique rewards. */
export function validateTrials(trials: readonly Trial[]): string[] {
  const errors: string[] = [];
  const ids = new Set<string>();
  const rewards = new Set<string>();
  for (const t of trials) {
    if (ids.has(t.id)) errors.push(`duplicate trial id "${t.id}"`);
    ids.add(t.id);
    if (rewards.has(t.reward.id)) errors.push(`reward "${t.reward.id}" is in more than one trial`);
    rewards.add(t.reward.id);
  }
  return errors;
}
