import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { SFX } from '../../src/core/audio/sfxRecipes';
import { FOE_SPRITES } from '../../src/core/content/schema';
import { PAINTED_FOES, foeVoice, isDraftFoe } from '../../src/core/content/foeArt';

const ROOT = resolve(__dirname, '../..');

/** Width and height from a PNG's IHDR chunk. */
function pngSize(path: string): [number, number] {
  const b = readFileSync(path);
  return [b.readUInt32BE(16), b.readUInt32BE(20)];
}

describe('foe art', () => {
  it('tags painted, then redrawn drafts and gives them their voice', () => {
    expect(foeVoice('famine-cow')).toBe('foeBeast');
    expect(foeVoice('pecking-crow')).toBe('foeFlyer');
    expect(foeVoice('empty-basket')).toBe('foeObject');
    expect(foeVoice('chain-snarl')).toBe('foeObject');
    for (const [id, foe] of Object.entries(PAINTED_FOES)) {
      expect(FOE_SPRITES).toContain(id);
      expect(Object.keys(SFX)).toContain(foeVoice(id));
      expect(isDraftFoe(id)).toBe(foe.status === 'draft');
      // 8 columns by 4 rows of square cells: the smooth redraw, or the chain snarl's own sheet.
      const file = id === 'chain-snarl' ? id : `${id}-smooth`;
      const [width, height] = pngSize(resolve(ROOT, `src/assets/foes/${file}.png`));
      expect(width).toBe(height! * 2);
    }
  });

  it('leaves other foes alone', () => {
    expect(isDraftFoe('stone-golem')).toBe(false);
    expect(foeVoice('hissling')).toBe('foeAttack');
    expect(foeVoice(undefined)).toBe('foeAttack');
  });
});
