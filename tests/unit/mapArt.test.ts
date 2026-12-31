import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { WORLD_MAPS } from '../../src/core/map/worldMap';

const DIR = 'src/assets/map';

/** Width and height of a lossy WebP without alpha (a VP8 chunk straight after the header). */
function size(file: string): { width: number; height: number } {
  const b = readFileSync(`${DIR}/${file}`);
  expect(b.toString('latin1', 12, 16), file).toBe('VP8 ');
  return { width: b.readUInt16LE(26) & 0x3fff, height: b.readUInt16LE(28) & 0x3fff };
}

describe('smooth map art', () => {
  it.each(WORLD_MAPS.map((m) => [m.id, m.width] as const))(
    '%s is as wide as its world, in parts small enough for every phone',
    (id, width) => {
      const parts = readdirSync(DIR).filter((f) => new RegExp(`^${id}-\\d+\\.webp$`).test(f));
      const sizes = parts.map(size);
      expect(
        sizes.reduce((sum, s) => sum + s.width, 0),
        'run scripts/art/paint_map_smooth.py',
      ).toBe(width);
      for (const s of sizes) {
        expect(s.width).toBeLessThanOrEqual(2048);
        expect(s.height).toBe(1000);
      }
    },
  );

  it('has the cave mouth', () => {
    expect(existsSync(`${DIR}/cave.webp`)).toBe(true);
  });
});
