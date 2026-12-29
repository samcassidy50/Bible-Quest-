import { existsSync, readdirSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ENCOUNTERS } from '../../src/content';

const DIR = 'src/assets/scenes';

describe('smooth backgrounds', () => {
  it('gives every built passage its own picture, cut into the three parallax layers', () => {
    const missing = ENCOUNTERS.flatMap((e) =>
      ['sky', 'land', 'ground'].map((layer) => `${e.id}-${layer}.webp`),
    ).filter((file) => !existsSync(`${DIR}/${file}`));
    expect(missing, 'paint these with scripts/art/comfy/paint_scenes.py').toEqual([]);
  });

  it('has no picture without a passage', () => {
    const ids = new Set(ENCOUNTERS.map((e) => e.id));
    const id = (file: string) => file.replace(/-(sky|land|ground)\.webp$/, '');
    expect(readdirSync(DIR).filter((f) => !ids.has(id(f)))).toEqual([]);
  });
});
