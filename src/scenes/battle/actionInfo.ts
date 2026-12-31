import type { ActionId, SpecialId } from '../../core/battle/types';

/** Display info for each hero action (`icon` is the emoji used inside text; buttons use the painted icons in scenes/icons.ts). */
export const ACTION_INFO: Record<
  ActionId | SpecialId,
  { name: string; short: string; icon: string; color: number }
> = {
  attack: { name: 'Attack', short: 'Attack', icon: '🗡️', color: 0xc0392b },
  sword: { name: 'Sword of the Spirit', short: 'Sword', icon: '⚔️', color: 0x2e86de },
  shield: { name: 'Shield of Faith', short: 'Shield', icon: '🛡️', color: 0x16a085 },
  sling: { name: "Shepherd's Sling", short: 'Sling', icon: '🪨', color: 0xa86a3c },
  breastplate: {
    name: 'Breastplate of Righteousness',
    short: 'Breastplate',
    icon: '💖',
    color: 0xd35490,
  },
  sandals: { name: 'Sandals of Peace', short: 'Sandals', icon: '🕊️', color: 0x8e6bd8 },
  ultimate: { name: 'Full Armor of God', short: 'Ultimate', icon: '✨', color: 0xe6a817 },
};

/** What each piece of armor (or the Sling) does, for the page shown after the angel gives it (original lines). */
export const ARMOR_ABOUT: Record<SpecialId | 'ultimate', string> = {
  sword: 'You can now channel your energy into the Sword for a more powerful attack.',
  shield: "You can now channel your energy into the Shield to block the foe's next attack.",
  // DRAFT until a human reviews it.
  sling:
    'Answer right to stun a foe with a stone, so it misses its next turn. It can even stop a big strike! A boss is only weakened.',
  breastplate:
    'While you read, a green orb of light will appear between fights. Tap it to heal your wounds.',
  sandals: 'Now every energy orb you collect while you read gives you one extra energy.',
  ultimate:
    'Answer well to fill your Faith meter, then unleash the Full Armor of God for a mighty strike that also heals you.',
};

export const COLOR = {
  correct: 0x27ae60,
  wrong: 0xc0392b,
  gold: 0xf4c95d,
  panel: 0x1d1838,
  card: 0xfdf6e3,
  ink: '#2b2140',
  heroHp: 0x4cd964,
  foeHp: 0xe74c3c,
  faith: 0xf4c95d,
  heal: '#5ee08a',
  damage: '#ffffff',
  armor: '#c3ccd8',
  powered: '#ffd34d',
} as const;
