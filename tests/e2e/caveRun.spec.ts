import { expect, test, type Page } from '@playwright/test';
import type { CaveRunTestState } from '../../src/services/testHooks';
import type { SaveData } from '../../src/core/progress/progress';
import { snap, state, tap, waitFor } from './helpers';

test.describe.configure({ timeout: 90_000 });

const cave = async (page: Page) => (await state(page)).caveRun as CaveRunTestState;

const KEY = 'bible-quest-save';
const CREATION = ['001', '002', '003', '004', '005', '006', '007', '008'].map((n) => `gen-${n}`);

function save(patch: Partial<SaveData> = {}, settings: Partial<SaveData['settings']> = {}) {
  return {
    version: 2,
    completed: {},
    heard: [],
    asked: [],
    seenOnMap: [],
    introSeen: true,
    merges: {},
    trials: {},
    runes: {
      sword: [null, null],
      shield: [null, null],
      breastplate: [null, null],
      sandals: [null, null],
    },
    settings: {
      sound: true,
      music: true,
      narration: true,
      readingSpeed: 'normal',
      autoCollect: false,
      timer: false,
      caveSlow: false,
      readQuestions: true,
      quickTest: false,
      unlockAll: false,
      hero: 'boy',
      ...settings,
    },
    ...patch,
  } satisfies SaveData;
}

/** Puts a save in localStorage before the game first loads. */
async function seed(page: Page, data: SaveData): Promise<void> {
  await page.addInitScript(
    ([k, v]) => {
      if (window.localStorage.getItem(k!) === null) window.localStorage.setItem(k!, v!);
    },
    [KEY, JSON.stringify(data)],
  );
}

test('a winning run reaches the treasure chamber and opens the chest', async ({ page }) => {
  await page.goto('/?scene=caverun&seed=7&autoAnswer=correct&fast=1&narration=off');
  await waitFor(page, "s.scene === 'caverun' && s.caveRun && s.caveRun.ended", 60_000);
  const c = await cave(page);
  expect(c).toMatchObject({
    phase: 'won',
    hearts: 1,
    correctCount: 5,
    reward: 'creation-gem',
    firstWin: true,
  });
  expect(new Set(c.asked).size).toBe(5);
  expect((await state(page)).save!.trials['cave-creation']).toEqual({ wins: 1 });
  expect((await state(page)).sounds).toContain('victory');
  await snap(page, test.info().outputPath('cave-won.png'));
  await tap(page, 'map');
  await waitFor(page, "s.scene === 'map'");
});

test('a winning run by tapping the answers, and a second win finds the chest already opened', async ({
  page,
}) => {
  await seed(page, save({ trials: { 'cave-creation': { wins: 1 } } }));
  await page.goto('/?scene=caverun&seed=3&narration=off');
  const kinds = new Set<string>();
  for (let i = 0; i < 5; i++) {
    await waitFor(page, "!!s.caveRun && s.caveRun.phase === 'question' && !!s.targets['answer:0']");
    const c = await cave(page);
    if (!kinds.has(c.obstacle!)) {
      // One screenshot per obstacle kind (pit, rock, beam), once it is well on screen.
      await waitFor(page, 's.caveRun.obstacleProgress > 0.3');
      await snap(page, test.info().outputPath(`cave-${c.obstacle}.png`));
    }
    kinds.add(c.obstacle!);
    await tap(page, `answer:${c.question!.answerIndex}`);
    await waitFor(page, `s.caveRun.correctCount === ${i + 1}`);
  }
  await waitFor(page, 's.caveRun.ended', 30_000);
  const c = await cave(page);
  expect(c).toMatchObject({ phase: 'won', hearts: 1, firstWin: false, reward: null });
  expect(kinds.size).toBeGreaterThan(1);
  expect((await state(page)).save!.trials['cave-creation']).toEqual({ wins: 2 });
});

test('a losing run ends gently after one miss, and Try again starts a fresh run', async ({
  page,
}) => {
  // Normal speed: with one heart a fast run would end before a fresh one could be seen.
  await page.goto('/?scene=caverun&seed=11&autoAnswer=wrong&narration=off');
  await waitFor(page, 's.caveRun && s.caveRun.ended', 60_000);
  const c = await cave(page);
  expect(c).toMatchObject({ phase: 'lost', hearts: 0, correctCount: 0, reward: null });
  expect(c.asked).toHaveLength(1);
  const s = await state(page);
  expect(s.save!.trials).toEqual({});
  // Gentle feedback: the soft "wrong" cue, never the defeat fanfare.
  expect(s.sounds).toContain('wrong');
  expect(s.sounds).not.toContain('defeat');
  await snap(page, test.info().outputPath('cave-lost.png'));
  await tap(page, 'retry');
  // A fresh run (autoAnswer is still missing on purpose, so just check it restarted).
  await waitFor(
    page,
    '!!s.caveRun && !s.caveRun.ended && s.caveRun.asked.length <= 1 && s.caveRun.hearts === 1',
  );
});

test('running out of time ends the run; slow mode waits for the answer', async ({ page }) => {
  // Normal speed, so the 11 s question leaves time to watch the bar drain.
  await page.goto('/?scene=caverun&seed=5&narration=off');
  // The bottom time bar drains while the question is up.
  await waitFor(page, "!!s.caveRun && s.caveRun.phase === 'question' && s.caveRun.timeLeft < 0.9");
  const first = (await cave(page)).timeLeft!;
  await waitFor(page, `s.caveRun.phase !== 'question' || s.caveRun.timeLeft < ${first - 0.1}`);
  await waitFor(page, "s.caveRun && s.caveRun.hearts === 0 && s.caveRun.phase === 'lost'", 30_000);
  expect((await cave(page)).correctCount).toBe(0);

  const slow = await page.context().newPage();
  await seed(slow, save({}, { caveSlow: true }));
  await slow.goto('/?scene=caverun&seed=5&fast=1&narration=off');
  await waitFor(slow, "s.caveRun && s.caveRun.phase === 'question'");
  // The obstacle comes to its hold point (60% of the way)…
  await waitFor(slow, 's.caveRun.obstacleProgress > 0.599', 30_000);
  // …and waits there, however long the player takes (2 s here is 20 s of play).
  await slow.waitForTimeout(2000);
  const c = await cave(slow);
  expect(c).toMatchObject({ phase: 'question', hearts: 1, slowMode: true, timeLeft: null });
  expect(c.obstacleProgress).toBeCloseTo(0.6, 2);
});

test('the cave forks off the last Creation passage and does not block the main path', async ({
  page,
}) => {
  const completed = Object.fromEntries(
    CREATION.map((id) => [id, { stars: 3 as const, bestAccuracy: 1 }]),
  );
  await seed(page, save({ completed, seenOnMap: [...CREATION, 'gen-009'] }));
  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.scene === 'map' && !s.mapRevealing && !!s.targets['stage:cave-creation']");
  const s = await state(page);
  expect(s.mapTrials).toEqual([{ id: 'cave-creation', state: 'open' }]);
  expect(s.map!.find((m) => m.id === 'gen-009')!.state).toBe('open');
  expect(s.mapChoosing).toBe(false);
  await tap(page, 'stage:cave-creation');
  await waitFor(page, "s.mapCard === 'cave-creation' && !!s.targets.begin");
  await snap(page, test.info().outputPath('map-cave.png'));
  await tap(page, 'begin');
  await waitFor(page, "s.scene === 'caverun' && s.caveRun.trial === 'cave-creation'");
});

test('the cave is hidden until the Creation stories are read', async ({ page }) => {
  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.scene === 'map' && !!s.mapTrials");
  expect((await state(page)).mapTrials).toEqual([{ id: 'cave-creation', state: 'hidden' }]);
  expect((await state(page)).targets['stage:cave-creation']).toBeUndefined();
});
