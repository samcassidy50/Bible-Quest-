import type { FoeSpriteId } from '../../core/content/schema';
import slimeAttack from '../../assets/sfx/foes/slime-attack.ogg?url';
import slimeBurble from '../../assets/sfx/foes/slime-burble.ogg?url';
import slimeIdle from '../../assets/sfx/foes/slime-idle.ogg?url';

/** A recorded clip: `name` is what tests see in `window.__TEST__.sounds`. */
export interface FoeClip {
  name: string;
  url: string;
}

export interface FoeSounds {
  /** Played when the foe strikes (instead of the synthesized `foeAttack`). */
  attack?: FoeClip;
  /** Played one after another every few seconds while the foe stands idle. */
  idle?: FoeClip[];
}

const SLIME: FoeSounds = {
  attack: { name: 'foe:slime-attack', url: slimeAttack },
  idle: [
    { name: 'foe:slime-burble', url: slimeBurble },
    { name: 'foe:slime-idle', url: slimeIdle },
  ],
};

/**
 * Recorded foe voices (CC0, OpenGameArt "80 CC0 creature SFX" by rubberduck; see art/README.md).
 * Foes not listed keep the synthesized cues.
 */
export const FOE_SOUNDS: Partial<Record<FoeSpriteId, FoeSounds>> = {
  'slime-blue': SLIME,
  'slime-lava': SLIME,
};

/** Gap between idle sounds (ms). */
export const FOE_IDLE_SOUND_MS = 5200;
