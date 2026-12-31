import type { GuardId, HabitId, MoveId } from '../../core/battle/habits';
import type { IconId } from '../icons';

/** What a habit card says (scenes/battle/HabitCard.ts). DRAFT lines until a human reviews them. */
export interface MoveCard {
  title: string;
  /** Pictures along the top, joined by arrows. */
  icons: readonly IconId[];
  what: string;
  /** How to beat it, shown beside `answerIcon`. */
  answer: string;
  answerIcon: IconId;
}

export const HABIT_CARD: Record<HabitId | GuardId, MoveCard> = {
  charge: {
    title: 'Big Strike!',
    icons: ['move-charge', 'move-strike'],
    what: 'This foe gathers its strength for one turn. Then it strikes hard!',
    answer: 'Raise your Shield, or beat it before it strikes.',
    answerIcon: 'shield',
  },
  burn: {
    title: 'Fire Burns!',
    icons: ['move-burn'],
    what: 'Its fiery hits keep hurting you for two more turns.',
    answer: 'Block them with your Shield and you will not burn.',
    answerIcon: 'shield',
  },
  drain: {
    title: 'Life Drain!',
    icons: ['move-drain'],
    what: 'When its hit hurts you, this foe heals itself.',
    answer: 'Block it with your Shield and it heals nothing.',
    answerIcon: 'shield',
  },
  armor: {
    title: 'Tough Armor!',
    icons: ['move-armor'],
    what: 'Your hits must wear down the gray armor bar before they hurt this foe.',
    answer: 'Your Sword goes right past armor!',
    answerIcon: 'sword',
  },
  thorns: {
    title: 'Sharp Thorns!',
    icons: ['move-thorns'],
    what: 'If you hit this foe with your Sword, its thorns hurt you back.',
    answer: 'Use your Attack instead. It is safe.',
    answerIcon: 'attack',
  },
};

const PLAIN_HIT: MoveCard = {
  title: 'Attack',
  icons: ['move-hit'],
  what: 'This foe will attack on its next turn.',
  answer: 'Answer well to beat it quickly.',
  answerIcon: 'attack',
};

/** DRAFT, like the lines above. */
const STUNNED: MoveCard = {
  title: 'Stunned!',
  icons: ['move-stunned'],
  what: 'This foe is seeing stars. It will miss its next turn.',
  answer: 'Now is your chance to attack!',
  answerIcon: 'attack',
};

/** The card for a foe's next move or its thorns, opened by tapping the badge. */
export function moveCard(move: MoveId | GuardId): MoveCard {
  if (move === 'hit') return PLAIN_HIT;
  if (move === 'stunned') return STUNNED;
  return HABIT_CARD[move === 'strike' ? 'charge' : move];
}
