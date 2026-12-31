import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { SFX } from '../../src/core/audio/sfxRecipes';
import { FOE_SPRITES } from '../../src/core/content/schema';
import {
  PAINTED_FOES,
  RIG_FOE_IDS,
  isDraftFoe,
  rigFoe,
  rigFoeVoice,
} from '../../src/core/content/rigFoe';

const ROOT = resolve(__dirname, '../..');

/** Width and height from a PNG's IHDR chunk. */
function pngSize(path: string): [number, number] {
  const b = readFileSync(path);
  return [b.readUInt32BE(16), b.readUInt32BE(20)];
}

describe('rig foes (scripts/art/foe_rig/)', () => {
  it('are sprite ids the encounter schema accepts', () => {
    for (const id of RIG_FOE_IDS) expect(FOE_SPRITES).toContain(id);
  });

  it.each(RIG_FOE_IDS)('%s matches its spec and has a painted-layout sheet', (id) => {
    const spec = JSON.parse(readFileSync(resolve(ROOT, `art/foe-specs/${id}.json`), 'utf8'));
    const foe = rigFoe(id)!;
    expect(spec.id).toBe(id);
    expect(foe.plan).toBe(spec.plan);
    expect(foe.status).toBe(spec.status);
    expect(foe.finisher).toBe(spec.finisher);
    // 128px cells, 8 columns, rows idle / attack / hurt / death
    expect(pngSize(resolve(ROOT, `src/assets/foes/${id}.png`))).toEqual([1024, 512]);
    for (const v of foe.variants) {
      expect(v).not.toBe(foe.finisher);
      expect(existsSync(resolve(ROOT, `src/assets/foes/variants/${id}@${v}.png`))).toBe(true);
    }
    expect(foe.bodyHeight).toBeGreaterThan(10);
    expect(foe.bodyHeight).toBeLessThanOrEqual(120);
    expect(foe.impact).toBeGreaterThanOrEqual(0);
    expect(foe.impact).toBeLessThan(8);
  });

  it('tags AI drafts and gives each plan its own synthesized voice', () => {
    for (const id of RIG_FOE_IDS) {
      expect(isDraftFoe(id)).toBe(rigFoe(id)!.status === 'draft');
      expect(Object.keys(SFX)).toContain(rigFoeVoice(id));
      expect(rigFoeVoice(id)).not.toBe('foeAttack');
    }
  });

  it('tags painted, then redrawn drafts and gives them their voice', () => {
    expect(rigFoeVoice('pecking-crow')).toBe('foeFlyer');
    expect(rigFoeVoice('empty-basket')).toBe('foeObject');
    expect(rigFoeVoice('chain-snarl')).toBe('foeObject');
    for (const [id, foe] of Object.entries(PAINTED_FOES)) {
      expect(FOE_SPRITES).toContain(id);
      expect(rigFoe(id)).toBeUndefined();
      expect(isDraftFoe(id)).toBe(foe.status === 'draft');
      // 8 columns by 4 rows of square cells: the smooth redraw, or the chain snarl's own sheet.
      const file = id === 'chain-snarl' ? id : `${id}-smooth`;
      const [width, height] = pngSize(resolve(ROOT, `src/assets/foes/${file}.png`));
      expect(width).toBe(height! * 2);
    }
  });

  it('leaves other foes alone', () => {
    expect(rigFoe('stone-golem')).toBeUndefined();
    expect(rigFoe(undefined)).toBeUndefined();
    expect(isDraftFoe('stone-golem')).toBe(false);
    expect(rigFoeVoice('hissling')).toBe('foeAttack');
    expect(rigFoeVoice(undefined)).toBe('foeAttack');
  });
});
