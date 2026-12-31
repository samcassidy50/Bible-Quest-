import { existsSync, readdirSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ENCOUNTERS } from '../../src/content';

const DIR = 'src/assets/scenes';
/** John's pictures are still to be painted; until then its passages show their pixel backdrops. */
const waiting = (id: string) => id.startsWith('jhn-');

describe('smooth backgrounds', () => {
  it("gives every built passage (but John's, for now) its own picture, cut into the three parallax layers", () => {
    const missing = ENCOUNTERS.filter((e) => !waiting(e.id))
      .flatMap((e) => ['sky', 'land', 'ground'].map((layer) => `${e.id}-${layer}.webp`))
      .filter((file) => !existsSync(`${DIR}/${file}`));
    expect(missing, 'paint these with scripts/art/comfy/paint_scenes.py').toEqual([]);
  });

  it('has no picture without a passage, but for the Cave Run', () => {
    const ids = new Set([...ENCOUNTERS.map((e) => e.id), 'cave']);
    for (const layer of ['sky', 'land', 'ground'])
      expect(existsSync(`${DIR}/cave-${layer}.webp`), 'scripts/art/paint_cave.py').toBe(true);
    const id = (file: string) => file.replace(/-(sky|land|ground)\.webp$/, '');
    expect(readdirSync(DIR).filter((f) => !ids.has(id(f)))).toEqual([]);
  });
});
