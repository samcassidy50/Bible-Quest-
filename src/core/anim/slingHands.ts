import type { HeroKind } from '../progress/progress';
import type { HeroFrame } from './heroSheet';

/** Where the throwing hand is, in native pixels from the hero's feet, facing right. */
type Hand = readonly [x: number, y: number];

interface SlingHands {
  /** The hand in each whirling frame. */
  whirl: Partial<Record<HeroFrame, Hand>> & { sling_1: Hand };
  /** The hand as it lets the stone go. */
  release: Hand;
}

/** How far above the hand the stone circles, in native pixels. */
export const WHIRL_LIFT = 13;

const SLING_HANDS: Record<HeroKind, SlingHands> = {
  boy: { whirl: { sling_1: [-11, -55], sling_2: [-17, -58] }, release: [23, -37] },
  girl: { whirl: { sling_1: [-14, -57], sling_2: [-19, -58] }, release: [22, -38] },
};

/** The hand the sling whirls from in `frame`. */
export function whirlHand(kind: HeroKind, frame: HeroFrame): Hand {
  const { whirl } = SLING_HANDS[kind];
  return whirl[frame] ?? whirl.sling_1;
}

export function releaseHand(kind: HeroKind): Hand {
  return SLING_HANDS[kind].release;
}
