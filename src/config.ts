import { leftOutBooks } from './core/content/hiddenBooks';

/** Design resolution (docs/DESIGN.md §5). Wider phones expand horizontally via Scale.EXPAND. */
export const DESIGN_WIDTH = 1280;
export const DESIGN_HEIGHT = 720;

export const COLORS = {
  background: 0x1b1530,
  gold: 0xf4c95d,
  text: '#fdf6e3',
  subtext: '#b9a9d9',
} as const;

/** Test hooks are on in dev and in e2e builds (VITE_TEST_HOOKS=true), never in store builds. */
export const TEST_HOOKS_ENABLED = import.meta.env.DEV || import.meta.env.VITE_TEST_HOOKS === 'true';

/**
 * The hidden books this build leaves out (core/content/hiddenBooks.ts). The setting is separate
 * from the test hooks; vite.config.ts fills it in, including every book on the dev server.
 */
export const LEFT_OUT_BOOKS = leftOutBooks(import.meta.env.VITE_INCLUDE_BOOKS as string);
