/**
 * The first-launch intro (docs/intro-script.md): the hero's guardian angel explains the power of
 * God's Word, lets the player gather energy, shows the armor, warns of the foes ahead, tries one
 * question, and prays the start of the Lord's Prayer with the player.
 *
 * Pure data: IntroScene plays the steps in order. Every line is an AI DRAFT until a human reviews it.
 */

/** What the scene stages just before a line is shown. */
export const INTRO_CUES = [
  /** Black screen, then a beam of light; the angel floats down it. */
  'arrive',
  /** The verse below glows in the sky. */
  'verse',
  /** The verse fades and the hero's energy counter appears. */
  'energy',
  /** Outlines of the four armor pieces appear around the hero. */
  'armor',
  /** The sky darkens and foes rise on the horizon. */
  'foes',
  /** The sky clears and the foes are gone. */
  'clear',
  /** The light dims and the hero falls. */
  'fall',
] as const;
export type IntroCue = (typeof INTRO_CUES)[number];

export type IntroStep =
  | { kind: 'say'; text: string; cue?: IntroCue }
  /** Orbs float up one at a time until this many are gathered (a missed orb comes back). */
  | { kind: 'orbs'; count: number }
  /** A sample question; a wrong tap shows the hint and lets the player try again. */
  | { kind: 'question'; question: string; choices: string[]; answerIndex: number; hint: string }
  /** The revive prayer (core/content/prayer.ts), tapped one phrase at a time. */
  | { kind: 'pray' };

/**
 * Hebrews 4:12, retold for children from the World English Bible (public domain: "For the word of
 * God is living, and active, and sharper than any two-edged sword"). DRAFT until a human reviews it.
 */
export const INTRO_VERSE = {
  reference: 'Hebrews 4:12',
  text: 'God’s word is alive and powerful, sharper than any sword with two edges.',
} as const;

/** The foe sheets that rise on the horizon (FOE_SPRITES ids), nearest the hero first. */
export const INTRO_FOES = ['viper', 'thunder-cloud', 'deluge', 'stone-golem'] as const;

export const INTRO_STEPS: readonly IntroStep[] = [
  {
    kind: 'say',
    cue: 'arrive',
    text: 'Peace be with you! Don’t be afraid. I am Gabriel, your guardian angel. The Lord sent me to watch over you on your journey.',
  },
  {
    kind: 'say',
    text: 'You are about to walk through the great stories of the Bible, from the very beginning of the world.',
  },
  {
    kind: 'say',
    cue: 'verse',
    text: 'Listen closely. God’s Word is not just words on a page. It is alive, and it has power.',
  },
  {
    kind: 'say',
    text: 'Every time you read and listen to His Word, you gather some of that power.',
  },
  {
    kind: 'say',
    cue: 'energy',
    text: 'See the glowing lights? That is the power of the Word. Tap them to gather it!',
  },
  { kind: 'orbs', count: 3 },
  { kind: 'say', text: 'Well done! Your energy is growing.' },
  {
    kind: 'say',
    cue: 'armor',
    text: 'This power strengthens the armor of the Lord: the Sword of the Spirit, the Shield of Faith, the Breastplate of Righteousness, and the Sandals of Peace.',
  },
  {
    kind: 'say',
    text: 'You don’t have them yet. I will bring you each piece as you grow. The power you gather from His Word lets you use them in battle.',
  },
  {
    kind: 'say',
    cue: 'foes',
    text: 'On your way you will face many enemies. Darkness takes many forms: temptation, chaos, fear and pride.',
  },
  {
    kind: 'say',
    text: 'But don’t worry. I’ll be watching. I will ask you questions about what you have read. Answer them rightly, and the Lord’s strength will fill you!',
  },
  { kind: 'say', text: 'Let’s try one together.' },
  {
    kind: 'question',
    question: 'God’s word is sharper than any…',
    choices: ['Feather', 'Sword', 'Pillow'],
    answerIndex: 1,
    hint: 'Remember the verse: God’s word is alive and powerful, sharper than any… Try again!',
  },
  {
    kind: 'say',
    cue: 'clear',
    text: 'That’s it! Every right answer makes you stronger.',
  },
  {
    kind: 'say',
    cue: 'fall',
    text: 'And if you ever fall along the way, don’t be afraid. The Lord your God is watching over you too, and He has the power to lift you up again.',
  },
  {
    kind: 'say',
    text: 'Just pray the prayer Jesus taught us. Let’s pray it together now.',
  },
  { kind: 'pray' },
  {
    kind: 'say',
    text: 'Amen! Remember, you never walk alone. Now come, your journey begins in the beginning…',
  },
];

/** The words the angel says at a step, or null when the player acts instead. */
export function introLine(step: IntroStep): string | null {
  if (step.kind === 'say') return step.text;
  if (step.kind === 'question') return step.question;
  return null;
}

/**
 * Every line the angel speaks, in script order (each step's words, then a question's hint).
 * scripts/audio/narrate.py records these (clips 'INTRO n'); a unit test checks each has a clip.
 */
export function introSpokenLines(): string[] {
  const lines: string[] = [];
  for (const step of INTRO_STEPS) {
    const line = introLine(step);
    if (line) lines.push(line);
    if (step.kind === 'question') lines.push(step.hint);
  }
  return lines;
}
