import { readdirSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import { parseVpl } from '../../src/core/content/bible';
import { buildEncounter, canonicalOrder, validateCollection } from '../../src/core/content/build';
import type { Encounter } from '../../src/core/content/types';

/**
 * The encounters as the game builds them (src/content/index.ts), for specs that need to know the
 * content. Playwright loads specs with plain Node, which can't read src/content's Vite-only
 * imports (`?raw`, `import.meta.glob`), so this reads the same files from disk and runs the same
 * core build and checks.
 */
const ROOT = join(import.meta.dirname, '..', '..');
const BOOK_ORDER = ['GEN'] as const;

const bible = parseVpl(readFileSync(join(ROOT, 'content/source/retelling/GEN.txt'), 'utf8'));

function encounterFiles(dir: string): string[] {
  return readdirSync(dir, { recursive: true, encoding: 'utf8' })
    .filter((f) => f.endsWith('.json'))
    .map((f) => join(dir, f));
}

export const ENCOUNTERS: readonly Encounter[] = (() => {
  const built = encounterFiles(join(ROOT, 'content/encounters')).map((file) =>
    buildEncounter(
      JSON.parse(readFileSync(file, 'utf8')),
      bible,
      relative(ROOT, file).replaceAll('\\', '/'),
    ),
  );
  const errors = validateCollection(built);
  if (errors.length > 0) throw new Error(`Content errors:\n${errors.join('\n')}`);
  return canonicalOrder(built, BOOK_ORDER);
})();
