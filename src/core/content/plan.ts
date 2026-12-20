import { z } from 'zod';
import { BOOK_NAMES, BOOK_ORDER, formatReference, parsePassage, verseNumbers } from './bible';

/**
 * A book's encounter plan (content/plans/<BOOK>.json): how its chapters split into passages, in
 * order, and which verses are left out and why. Written by the /retell skill once the user has
 * approved each cut; /retell retells the planned passages and the new-passage flow builds their
 * encounters. Genesis predates plans (docs/genesis-encounters.md) and has none.
 *
 * Verses in the retelling must be read by a built encounter or a planned passage, so retold text
 * can land before its encounter does.
 */

/** Why a passage is flagged (docs/genesis-encounters.md): 📜, ⚠️ and ⚠️⚠️. */
export const PLAN_FLAGS = ['list', 'grown-up', 'hard'] as const;

const flagsSchema = z.array(z.enum(PLAN_FLAGS)).optional();

export const planSchema = z
  .object({
    book: z.string(),
    passages: z.array(
      z
        .object({
          /** `exo-001`: the book code and the passage's number in this plan. */
          id: z.string().regex(/^[a-z0-9]{3}-\d{3}$/, 'an id like "exo-001"'),
          title: z.string().min(1),
          /** A passage reference; verses left out show as gaps: `EXO 6:1-13,26-30`. */
          passage: z.string(),
          /** One or two kid-friendly sentences on what happens, to judge the split. */
          summary: z.string().min(1),
          flags: flagsSchema,
          /** Why the verses in its gaps are left out. Required when the passage has gaps. */
          cut: z.string().min(1).optional(),
        })
        .strict(),
    ),
    /** Whole stretches left off the map (a long family list, say), with the reason. */
    skipped: z
      .array(
        z.object({ passage: z.string(), reason: z.string().min(1), flags: flagsSchema }).strict(),
      )
      .default([]),
  })
  .strict();

export type Plan = z.infer<typeof planSchema>;
export type PlannedPassage = Plan['passages'][number];

/** Parses and checks a plan file; throws with every problem listed. */
export function buildPlan(raw: unknown, source = 'plan'): Plan {
  const parsed = planSchema.safeParse(raw);
  if (!parsed.success) {
    const issues = parsed.error.issues.map(
      (i) => `  - ${i.path.join('.') || '(root)'}: ${i.message}`,
    );
    throw new Error(`${source}: invalid file\n${issues.join('\n')}`);
  }
  const errors = planErrors(parsed.data);
  if (errors.length > 0) throw new Error(`${source}:\n${errors.map((e) => `  - ${e}`).join('\n')}`);
  return parsed.data;
}

/** Every rule a plan must keep: known book, ids in order, passages in order, no verse twice. */
export function planErrors(plan: Plan): string[] {
  const errors: string[] = [];
  if (!(plan.book in BOOK_NAMES)) errors.push(`unknown book "${plan.book}"`);
  const prefix = `${plan.book.toLowerCase()}-`;
  const seen = new Map<string, string>(); // "chapter:verse" → what reads it
  let last: [number, number] = [0, 0];
  let lastNumber = 0;

  const claim = (ref: string, what: string): ReturnType<typeof parsePassage> | null => {
    let p;
    try {
      p = parsePassage(ref);
    } catch (err) {
      errors.push(`${what}: ${(err as Error).message}`);
      return null;
    }
    if (p.book !== plan.book) errors.push(`${what}: passage "${ref}" is not in ${plan.book}`);
    for (const v of verseNumbers(p.ranges)) {
      const key = `${p.chapter}:${v}`;
      const other = seen.get(key);
      if (other) errors.push(`${what}: verse ${plan.book} ${key} is already in ${other}`);
      else seen.set(key, what);
    }
    return p;
  };

  for (const entry of plan.passages) {
    const what = entry.id;
    if (!entry.id.startsWith(prefix)) errors.push(`${what}: id should start with "${prefix}"`);
    const n = Number(entry.id.slice(-3));
    if (n <= lastNumber) errors.push(`${what}: ids must count up through the plan`);
    lastNumber = n;
    const p = claim(entry.passage, what);
    if (!p) continue;
    if (p.chapter < last[0] || (p.chapter === last[0] && p.from <= last[1]))
      errors.push(`${what}: ${entry.passage} comes before the passage listed above it`);
    last = [p.chapter, p.to];
    if (p.ranges.length > 1 && !entry.cut)
      errors.push(`${what}: ${formatReference(p)} leaves verses out; say why in "cut"`);
    if (p.ranges.length === 1 && entry.cut)
      errors.push(`${what}: has a "cut" reason but leaves no verses out`);
  }
  for (const s of plan.skipped) claim(s.passage, `skipped ${s.passage}`);
  return errors;
}

/** Every verse a plan's passages read, as `EXO 1:1` keys. */
export function plannedVerses(plan: Plan): string[] {
  return plan.passages.flatMap((entry) => {
    const p = parsePassage(entry.passage);
    return verseNumbers(p.ranges).map((v) => `${p.book} ${p.chapter}:${v}`);
  });
}

/** Plans sorted by book order, refusing two plans for one book. */
export function orderPlans(plans: readonly Plan[]): Plan[] {
  const books = plans.map((p) => p.book);
  const twice = books.find((b, i) => books.indexOf(b) !== i);
  if (twice) throw new Error(`Two plans for ${twice}`);
  return [...plans].sort((a, b) => BOOK_ORDER.indexOf(a.book) - BOOK_ORDER.indexOf(b.book));
}
