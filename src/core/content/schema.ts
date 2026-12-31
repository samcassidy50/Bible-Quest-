import { z } from 'zod';
import { RUNE_IDS } from '../battle/runes';
import { GUARD_IDS, HABIT_IDS } from '../battle/habits';
import { RECIPE_IDS } from '../battle/recipes';
import { SPECIAL_IDS } from '../battle/types';
import { RIG_FOE_IDS } from './rigFoes.generated';
import { VERSE_LIST } from './bible';

/** Shape of an encounter file in content/encounters/ (docs/DESIGN.md §3.2). */

const id = z.string().regex(/^[a-z0-9-]{1,40}$/, 'lowercase letters, digits and dashes');
const hexColor = z.string().regex(/^#[0-9a-fA-F]{6}$/, 'a colour like "#4b3b78"');

const choiceQuestion = z.object({
  id,
  difficulty: z.enum(['easy', 'medium', 'hard']).optional(),
  /** A whole question: no fill-in-the-blank gaps, since prompts are read aloud. */
  prompt: z
    .string()
    .min(5)
    .refine((p) => !/_{2,}/.test(p), 'a whole question, not a fill-in-the-blank (no "___")'),
  choices: z.array(z.string().min(1)),
  answerIndex: z.number().int().min(0),
  highlight: z.string().min(2),
  /** Reading section (1-based) the question belongs to; see Question.section. */
  section: z.number().int().min(1),
  /**
   * A shorter form for the Cave Run (one line, 2–3 answers), used only where the question itself
   * is too long for it. `draft: true` until a human has reviewed it.
   */
  short: z
    .object({
      prompt: z.string().min(5),
      choices: z.array(z.string().min(1)).min(2).max(3),
      answerIndex: z.number().int().min(0),
      draft: z.boolean(),
    })
    .strict()
    .optional(),
});

export const questionSchema = z.discriminatedUnion('type', [
  choiceQuestion.extend({
    type: z.literal('multiple_choice'),
    choices: z.array(z.string().min(1)).length(4),
  }),
  choiceQuestion.extend({
    type: z.literal('true_false'),
    choices: z.tuple([z.literal('True'), z.literal('False')]),
  }),
]);

/** Foes that have sprite art; the rest are drawn as coloured placeholder shapes. */
export const FOE_SPRITES = [
  'slime-blue',
  'slime-lava',
  'thorn-plant',
  'fire-spirit',
  'hissling',
  'viper',
  'gust',
  'thunder-cloud',
  'wave',
  'deluge',
  'squall',
  'whirlwind',
  'grain-scarab',
  'grabsack',
  'rock-rhino',
  'stone-golem',
  'wind-wisp',
  'flame-wisp',
  'storm-wisp',
  'leaf-wisp',
  'shade-wisp',
  'surf-wisp',
  // Painted by scripts/art/paint_foes.py, then redrawn by SDXL img2img (scripts/art/comfy/).
  'pecking-crow',
  'empty-basket',
  // Painted, then its parts redrawn smooth and posed in code (scripts/art/comfy/build_smooth_snarl.py).
  'chain-snarl',
  // Built by the body-plan rig (scripts/art/foe_rig/), listed in a generated file.
  ...RIG_FOE_IDS,
] as const;
export type FoeSpriteId = (typeof FOE_SPRITES)[number];

export const foeSchema = z.object({
  id,
  name: z.string().min(1),
  maxHp: z.number().int().positive(),
  attack: z.number().int().positive(),
  color: hexColor,
  size: z.number().min(0.5).max(2),
  sprite: z.enum(FOE_SPRITES).optional(),
  /** Replaces the habit and guard its look has (core/content/foeFamilies.ts); `none` = just hits. */
  habit: z.enum([...HABIT_IDS, ...GUARD_IDS, 'none']).optional(),
});

/** The environments a passage can be set in (docs/DESIGN.md §2.1), in story order. */
export const SETTINGS = [
  'deep',
  'light',
  'shore',
  'wilds',
  'garden',
  'grove',
  'wilderness',
  'fields',
  'shipyard',
  'flood',
  'babel',
  'sodom',
  'plain',
  'brimstone',
  'canaan',
  'dothan',
  'caravan',
  'estate',
  'prison',
  'nile',
  'palace',
  'granary',
  'goshen',
  // The Gospel of John.
  'jordan',
  'cana',
  'temple',
  'well',
  'galilee',
  'lake-storm',
  'jerusalem',
  'sheepfold',
  'bethany',
  'upper-room',
  'vineyard',
  'gethsemane',
  'courtyard',
  'golgotha',
  'garden-tomb',
  // Not a passage's setting: the Cave Run trials (src/scenes/caveRun) run through it.
  'cave',
] as const;
export type Setting = (typeof SETTINGS)[number];

export const encounterFileSchema = z
  .object({
    id,
    title: z.string().min(1),
    /** Reference into the vendored source, e.g. "GEN 1:1-2". Never verse text. */
    passage: z.string(),
    /** Environment drawn behind the reading and the battle. */
    setting: z.enum(SETTINGS),
    /** Flood only: a storm, or the storm clearing with a rainbow. */
    weather: z.enum(['storm', 'clearing']).optional(),
    /**
     * The passage split into 1–4 readings, each followed by a fight with its foe (or a pair: a
     * foe with a `partner` standing behind it). `verses` is a range in the passage's chapter.
     */
    sections: z
      .array(
        z
          .object({
            verses: z
              .string()
              .regex(VERSE_LIST, 'a verse range like "3-5" (or "3-5,8" to leave verses out)'),
            foe: foeSchema.extend({ partner: foeSchema.optional() }).strict(),
            /** Energy orbs in this reading, each +1 energy. */
            orbs: z.array(z.object({ word: z.string().optional() }).strict()).max(4),
          })
          .strict(),
      )
      .min(1)
      .max(4),
    /** Armor awarded when this passage is first won. */
    unlocks: z.enum([...SPECIAL_IDS, 'ultimate']).optional(),
    /** Blessing awarded when this passage is first won (core/battle/runes.ts). */
    rune: z.enum(RUNE_IDS).optional(),
    /** A Forge recipe awarded instead of a blessing on the first win (core/battle/recipes.ts). */
    recipe: z.enum(RECIPE_IDS).optional(),
    questions: z.array(questionSchema).min(6),
  })
  .strict()
  .refine((f) => !(f.rune && f.recipe), 'give a rune or a recipe, not both');

export type EncounterFile = z.infer<typeof encounterFileSchema>;
