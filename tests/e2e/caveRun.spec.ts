import { expect, test, type Page } from '@playwright/test';
import type { CaveRunTestState } from '../../src/services/testHooks';
import { returningSave, seedSave, snap, state, tap, waitFor, wonAll } from './helpers';

test.describe.configure({ timeout: 90_000 });

const cave = async (page: Page) => (await state(page)).caveRun as CaveRunTestState;

const CREATION = ['001', '002', '003', '004', '005', '006', '007', '008'].map((n) => `gen-${n}`);

test('a winning run reaches the treasure chamber; its three stones collect themselves under autoplay', async ({
  page,
}) => {
  await page.goto('/?scene=caverun&seed=7&autoAnswer=correct&fast=1&narration=off');
  await waitFor(page, "s.scene === 'caverun' && s.caveRun && s.caveRun.ended", 60_000);
  const c = await cave(page);
  expect(c).toMatchObject({
    phase: 'won',
    missed: null,
    correctCount: 5,
    reward: 'creation-gem',
    firstWin: true,
    stones: [],
    card: null,
  });
  expect([...c.collected].sort()).toEqual(['creation-gem', 'recipe:valor', 'zeal']);
  expect(new Set(c.asked).size).toBe(5);
  expect(c.painted).toEqual(['sky', 'land', 'ground', 'ceiling']);
  const s = await state(page);
  expect(s.save!.trials['cave-creation']).toEqual({ wins: 1 });
  // Zeal goes straight into the sword; the Valor recipe waits for the Forge.
  expect(s.save!.runes.sword).toEqual(['cave-creation#zeal', null]);
  expect(s.save!.runes.shield).toEqual([null, null]);
  expect(s.save!.recipesSeen).toEqual([]); // new, so the Equipment button glows
  expect(s.sounds).toContain('victory');
  await snap(page, test.info().outputPath('cave-won.png'));
  await tap(page, 'map');
  await waitFor(page, "s.scene === 'map'");
});

test('a first win by tapping the answers, then tapping each stone on the chamber floor', async ({
  page,
}) => {
  // Five questions at normal speed, then three blessing cards of 5 s each.
  test.setTimeout(180_000);
  await page.goto('/?scene=caverun&seed=3&narration=off');
  const kinds = new Set<string>();
  for (let i = 0; i < 5; i++) {
    await waitFor(page, "!!s.caveRun && s.caveRun.phase === 'question' && !!s.targets['answer:0']");
    const c = await cave(page);
    if (!kinds.has(c.obstacle!)) {
      // One screenshot per obstacle kind (pit, rock, spikes), stopped in front of the hero.
      await snap(page, test.info().outputPath(`cave-${c.obstacle}.png`));
    }
    kinds.add(c.obstacle!);
    await tap(page, `answer:${c.question!.answerIndex}`);
    await waitFor(page, `s.caveRun.correctCount === ${i + 1}`);
  }
  expect(kinds.size).toBeGreaterThan(1);
  // Three stones lie on the floor, the treasure in the middle; an arrow hints at untapped ones.
  await waitFor(
    page,
    "s.caveRun.stones.length === 3 && s.caveRun.stones.every((x) => x.hint) && !!s.targets['stone:zeal']",
    30_000,
  );
  expect((await cave(page)).stones.map((x) => x.key)).toEqual([
    'zeal',
    'creation-gem',
    'recipe:valor',
  ]);
  await snap(page, test.info().outputPath('cave-stones.png'));
  // Any order: each tap opens that stone's card.
  for (const key of ['creation-gem', 'recipe:valor', 'zeal']) {
    await waitFor(page, `s.caveRun.card === null && !!s.targets['stone:${key}']`, 20_000);
    await tap(page, `stone:${key}`);
    await waitFor(page, `s.caveRun.card === '${key}'`);
    if (key !== 'zeal')
      await snap(page, test.info().outputPath(`cave-card-${key.replace(':', '-')}.png`));
    expect((await cave(page)).ended).toBe(false);
  }
  await waitFor(page, 's.caveRun.ended', 20_000);
  expect(await cave(page)).toMatchObject({
    firstWin: true,
    stones: [],
    collected: ['creation-gem', 'recipe:valor', 'zeal'],
  });
});

test('a later win finds the chamber empty', async ({ page }) => {
  await seedSave(page, returningSave({ trials: { 'cave-creation': { wins: 1 } } }));
  await page.goto('/?scene=caverun&seed=3&autoAnswer=correct&fast=1&narration=off');
  await waitFor(page, 's.caveRun && s.caveRun.ended', 60_000);
  const c = await cave(page);
  expect(c).toMatchObject({ phase: 'won', firstWin: false, reward: null, collected: [] });
  expect((await state(page)).save!.trials['cave-creation']).toEqual({ wins: 2 });
  expect((await state(page)).save!.runes.sword).not.toContain('cave-creation#zeal');
});

test('a wrong answer ends the run on a screen with the right answer; Try again starts over', async ({
  page,
}) => {
  await page.goto('/?scene=caverun&seed=11&autoAnswer=wrong&narration=off');
  await waitFor(page, 's.caveRun && s.caveRun.ended', 60_000);
  const c = await cave(page);
  expect(c).toMatchObject({ phase: 'lost', correctCount: 0, reward: null });
  expect(c.asked).toHaveLength(1);
  expect(c.missed!.id).toBe(c.asked[0]);
  expect(c.missed!.chosen).not.toBeNull();
  expect(c.missed!.answer.length).toBeGreaterThan(0);
  const s = await state(page);
  expect(s.save!.trials).toEqual({});
  // Gentle feedback: the soft "wrong" cue, never the defeat fanfare.
  expect(s.sounds).toContain('wrong');
  expect(s.sounds).not.toContain('defeat');
  await snap(page, test.info().outputPath('cave-wrong.png'));
  await tap(page, 'retry');
  await waitFor(page, '!!s.caveRun && !s.caveRun.ended && s.caveRun.missed === null');
});

test('the run pauses while a question is up; time running out ends it; slow mode has no limit', async ({
  page,
}) => {
  // Normal speed, so the 11 s question leaves time to watch the bar drain.
  await page.goto('/?scene=caverun&seed=5&narration=off');
  await waitFor(page, "!!s.caveRun && s.caveRun.phase === 'question' && s.caveRun.timeLeft < 0.9");
  const first = await cave(page);
  // Paused: the obstacle has stopped in front of the hero.
  expect(first.obstacleProgress).toBe(1);
  await waitFor(
    page,
    `s.caveRun.phase !== 'question' || s.caveRun.timeLeft < ${first.timeLeft! - 0.1}`,
  );
  await waitFor(page, "s.caveRun.phase === 'lost' && s.caveRun.ended", 30_000);
  expect((await cave(page)).missed).toMatchObject({ chosen: null });

  // Close the first game before the second opens: two at once starve a slow machine.
  const context = page.context();
  await page.close();
  const slow = await context.newPage();
  await seedSave(slow, returningSave({}, { caveSlow: true }));
  await slow.goto('/?scene=caverun&seed=5&fast=1&narration=off');
  await waitFor(slow, "s.caveRun && s.caveRun.phase === 'question'");
  await slow.waitForTimeout(2000); // 20 s of play at ?fast=1: longer than the time limit
  expect(await cave(slow)).toMatchObject({ phase: 'question', slowMode: true, timeLeft: null });
});

test('the cave forks off the last Creation passage and does not block the main path', async ({
  page,
}) => {
  await seedSave(
    page,
    returningSave({ completed: wonAll(CREATION), seenOnMap: [...CREATION, 'gen-009'] }),
  );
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
