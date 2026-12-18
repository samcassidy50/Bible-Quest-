import { expect, test } from '@playwright/test';
import {
  answer,
  battle,
  returningSave,
  seedSave,
  snap,
  state,
  tap,
  waitFor,
  wonAll,
} from './helpers';

test.describe.configure({ timeout: 90_000 });

test('tapping Receive takes the gift', async ({ page }) => {
  test.setTimeout(150_000);
  await page.goto('/?scene=battle&encounter=gen-001&seed=2&fast=1');
  // Win by tapping right answers.
  const deadline = Date.now() + 100_000;
  while (Date.now() < deadline) {
    const s = await state(page);
    if (s.battle?.gift || s.battle?.result) break;
    if (!s.busy && s.battle?.phase === 'HERO_CHOOSE' && s.targets['action:attack']) {
      await tap(page, 'action:attack');
      await waitFor(page, '(s.battle.question && !!s.targets["answer:0"]) || !!s.battle.gift');
      const q = (await battle(page)).question;
      if (q) await answer(page, q.answerIndex);
    }
    await page.waitForTimeout(150);
  }
  // The last foe leaves its blessing as a stone: tap it, and the angel comes after its card.
  await waitFor(page, '!!s.targets["blessing-stone"]', 30_000);
  await tap(page, 'blessing-stone');
  await waitFor(page, "s.battle.gift === 'sword' && !!s.targets['gift-continue']", 30_000);
  await tap(page, 'gift-continue');
  // The gift reaches the hero, then a page about the new armor waits for a tap.
  await waitFor(page, "!!s.targets['armor-continue']", 30_000);
  expect((await state(page)).sounds).toContain('poweredUp');
  await page.waitForTimeout(600);
  expect((await battle(page)).gift).toBe('sword');
  await snap(page, test.info().outputPath('armor-page.png'));
  await tap(page, 'armor-continue');
  await waitFor(page, "s.battle.gift === null && s.battle.result === 'VICTORY'", 30_000);
});

test('the map card opens without naming the armor reward', async ({ page }) => {
  // Beginnings won up to the last passage, which awards the Full Armor.
  const ids = Array.from({ length: 10 }, (_, i) => `gen-${String(i + 1).padStart(3, '0')}`);
  await seedSave(page, returningSave({ completed: wonAll(ids), seenOnMap: [...ids, 'gen-011'] }));
  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.scene === 'map' && !s.mapRevealing && !!s.targets['stage:gen-011']");
  await tap(page, 'stage:gen-011');
  await waitFor(page, "s.mapCard === 'gen-011'");
  const text = (await state(page)).mapCardText.join(' ');
  expect(text).toContain('Genesis 3:14');
  expect(text).not.toMatch(/armor|ultimate|reward|unlock/i);
  await snap(page, test.info().outputPath('map-card.png'));
});
