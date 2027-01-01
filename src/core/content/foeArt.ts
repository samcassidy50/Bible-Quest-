/**
 * AI-drafted foe art (sheets listed in FoeSprite.ts): its review status (the gallery tags drafts)
 * and, for foes without their own recorded or default voice, the synthesized one they attack with.
 */
export interface FoeArt {
  /** AI-drafted art stays `draft` until a human approves it (the foe gallery tags it DRAFT). */
  status: 'draft' | 'approved';
  /** Which synthesized voice it attacks with. */
  voice?: 'beast' | 'flyer' | 'object';
}

export const PAINTED_FOES: Readonly<Record<string, FoeArt>> = {
  'pecking-crow': { status: 'approved', voice: 'flyer' },
  'empty-basket': { status: 'approved', voice: 'object' },
  'chain-snarl': { status: 'draft', voice: 'object' },
  'slime-blue': { status: 'approved' },
  'slime-lava': { status: 'approved' },
  'thorn-plant': { status: 'approved' },
  'fire-spirit': { status: 'approved' },
  hissling: { status: 'approved' },
  viper: { status: 'approved' },
  gust: { status: 'approved' },
  wave: { status: 'approved' },
  deluge: { status: 'approved' },
  whirlwind: { status: 'approved' },
  'grain-scarab': { status: 'draft' }, // its new charge and death wait for review
  grabsack: { status: 'approved' },
  'rock-rhino': { status: 'draft' }, // the same
  'famine-cow': { status: 'approved', voice: 'beast' },
};

function paintedFoe(id: string | undefined): FoeArt | undefined {
  return id && id in PAINTED_FOES ? PAINTED_FOES[id] : undefined;
}

/** Foes whose art is still an AI draft waiting for human review. */
export function isDraftFoe(id: string | undefined): boolean {
  return paintedFoe(id)?.status === 'draft';
}

const VOICE_CUES = { beast: 'foeBeast', flyer: 'foeFlyer', object: 'foeObject' } as const;

/** The synthesized attack cue for a foe without a recorded voice. */
export function foeVoice(
  id: string | undefined,
): 'foeAttack' | (typeof VOICE_CUES)[keyof typeof VOICE_CUES] {
  const voice = paintedFoe(id)?.voice;
  return voice ? VOICE_CUES[voice] : 'foeAttack';
}
