import { expect, type Page } from '@playwright/test';
import { newSave, type SaveData } from '../../src/core/progress/progress';
import type { BattleTestState, TestState } from '../../src/services/testHooks';

export const state = (page: Page) => page.evaluate(() => window.__TEST__ as TestState);
export const battle = async (page: Page) => (await state(page)).battle as BattleTestState;

/** Waits until a predicate over the test state is true. */
export async function waitFor(page: Page, fn: string, timeout = 20_000): Promise<void> {
  await page.waitForFunction(
    `(() => { const s = window.__TEST__; return !!s && (${fn}); })()`,
    null,
    {
      timeout,
    },
  );
}

/**
 * Where a named target is on the page, or null if there is no such target. Read in one round trip:
 * on a busy machine each one takes a few frames, and some targets move. Reads after the next frame,
 * because Phaser takes taps on a new object only from the frame after the one that made it.
 */
async function targetPoint(page: Page, key: string): Promise<{ x: number; y: number } | null> {
  const found = await page.evaluate(async (k) => {
    await new Promise(requestAnimationFrame);
    const s = window.__TEST__;
    const t = s?.targets[k];
    if (!s || !t) return null;
    const box = document.querySelector('#game canvas')?.getBoundingClientRect();
    if (!box?.width || !box.height) return 'canvas not visible';
    return {
      x: box.x + (t.x * box.width) / s.gameWidth,
      y: box.y + (t.y * box.height) / s.gameHeight,
    };
  }, key);
  if (typeof found === 'string') throw new Error(found);
  return found;
}

/**
 * Taps a named target at its on-screen position. Uses real touch events (both test devices are
 * touch phones), so this exercises the same input path as a finger on iOS/Android.
 */
export async function tap(page: Page, key: string): Promise<void> {
  const at = await targetPoint(page, key);
  expect(at, `target "${key}" should exist`).toBeTruthy();
  await page.touchscreen.tap(at!.x, at!.y);
}

/** Waits for the hero's turn (action bar enabled). */
export const heroTurn = (page: Page) =>
  waitFor(page, "!s.busy && s.battle && s.battle.phase === 'HERO_CHOOSE'");

/**
 * Taps an answer on the question card. Read-aloud mode (on by default) only selects it, so this
 * then taps Confirm.
 */
export async function answer(page: Page, index: number): Promise<void> {
  await tap(page, `answer:${index}`);
  const s = await state(page);
  if (!s.targets['confirm']) return;
  await waitFor(page, `s.battle.question && s.battle.question.selected === ${index}`);
  await tap(page, 'confirm');
}

/** Picks an action, answers its question (if any) right or wrong, and waits for the turn to end. */
export async function playTurn(page: Page, action: string, correct = true): Promise<void> {
  await heroTurn(page);
  await tap(page, `action:${action}`);
  if (action === 'ultimate') return;
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  const b = await battle(page);
  const q = b.question!;
  const index = correct ? q.answerIndex : (q.answerIndex + 1) % q.choices;
  await answer(page, index);
  if (!correct) {
    await waitFor(page, '!!s.targets["continue"]');
    await tap(page, 'continue');
  }
  // A foe's fall can lead straight into the next reading, where there is no battle state.
  await waitFor(page, '!s.battle || s.battle.question === null');
}

/**
 * Keeps every test-state snapshot from page load on (the game replaces window.__TEST__ on each
 * update), so a test can check states that only last a moment: in fast mode, or on a busy machine,
 * one can come and go between two polls. Call before page.goto.
 */
export async function logStates(page: Page): Promise<void> {
  await page.addInitScript(() => {
    const log: unknown[] = [];
    let current: unknown;
    Object.defineProperty(window, '__TEST_LOG__', { value: log });
    Object.defineProperty(window, '__TEST__', {
      configurable: true,
      get: () => current,
      set: (v: unknown) => {
        current = v;
        log.push(v);
      },
    });
  });
}

/** The first (or last) snapshot logged by logStates that matches a predicate over `s`. */
export async function loggedState(
  page: Page,
  fn: string,
  which: 'first' | 'last' = 'first',
): Promise<TestState | undefined> {
  return page.evaluate(
    `(() => { const log = window.__TEST_LOG__ || []; const f = (s) => !!s && (${fn}); ` +
      `return log.${which === 'first' ? 'find' : 'findLast'}(f); })()`,
  );
}

/** Closes the card that explains a foe's habit the first time it is met. */
export async function closeCard(page: Page, title: string): Promise<void> {
  await waitFor(page, `s.battle && s.battle.habitCard === '${title}'`);
  await tap(page, 'habit-continue');
  await heroTurn(page);
}

/** Screenshot after the canvas has drawn the latest state (state updates land a frame early). */
export async function snap(page: Page, path: string): Promise<void> {
  await page.waitForTimeout(150);
  await page.screenshot({ path });
}

/** Taps a target only if it still exists (for things that move or disappear, like orbs). */
export async function tapIfPresent(page: Page, key: string): Promise<boolean> {
  const at = await targetPoint(page, key);
  if (!at) return false;
  await page.touchscreen.tap(at.x, at.y);
  return true;
}

/** Where the game keeps its save (services/progress.ts). */
export const SAVE_KEY = 'bible-quest-save';

/**
 * A returning player's save: a fresh save with the boy hero chosen and the intro seen, plus any
 * changes. Settings are merged, so a test only names the ones it cares about.
 */
export function returningSave(
  patch: Partial<SaveData> = {},
  settings: Partial<SaveData['settings']> = {},
): SaveData {
  const s = newSave();
  return {
    ...s,
    introSeen: true,
    ...patch,
    settings: { ...s.settings, hero: 'boy', ...settings },
  };
}

/** The ids of won passages as a save's `completed` field, each with 3 stars. */
export const wonAll = (ids: readonly string[]): SaveData['completed'] =>
  Object.fromEntries(ids.map((id) => [id, { stars: 3, bestAccuracy: 1 }]));

/**
 * Puts a save in localStorage before the game first loads. Only when empty, so later page loads
 * keep what the game itself saved. Call before page.goto.
 */
export async function seedSave(page: Page, save: SaveData): Promise<void> {
  await page.addInitScript(
    ([k, v]) => {
      if (window.localStorage.getItem(k!) === null) window.localStorage.setItem(k!, v!);
    },
    [SAVE_KEY, JSON.stringify(save)],
  );
}
