import { expect, test } from '@playwright/test';
import { loggedState, logStates, state, waitFor } from './helpers';

/** How foes attack: their voices and the distance they strike from. */
test.describe.configure({ timeout: 90_000 });

test('a drafted foe attacks with its own synthesized voice', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-137&seed=1&autoAnswer=wrong&fast=1&narration=off');
  await waitFor(page, "s.sounds.includes('foeObject')", 60_000);
  expect((await state(page)).sounds).not.toContain('foeAttack');
});

test('the chain snarl whips from a distance, unlike a foe that walks right up', async ({
  page,
}) => {
  await logStates(page);
  await page.goto(
    '/?scene=battle&encounter=gen-126&seed=1&autoAnswer=correct&fast=1&narration=off',
  );
  // Mid-attack, not just after one: when the viper falls, the state names the chain snarl while it
  // still holds the viper's animations and strike distance.
  const struck = (sprite: string) =>
    `s.battle && s.battle.foeSprite === '${sprite}' && s.battle.foeAnims.at(-1) === 'attack'`;
  await waitFor(page, `window.__TEST_LOG__.some((s) => !!s && ${struck('chain-snarl')})`, 60_000);
  const viper = await loggedState(page, struck('viper'), 'last');
  const snarl = await loggedState(page, struck('chain-snarl'), 'last');
  // Its whip lands about 320 px in front of it; the viper has to come much closer.
  expect(snarl!.battle!.foeStrikeGap).toBeGreaterThan(290);
  expect(snarl!.battle!.foeStrikeGap).toBeLessThan(350);
  expect(viper!.battle!.foeStrikeGap).toBeLessThan(260);
});

test('a charging foe runs at the hero from its own spot, lands its blow and walks back', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await logStates(page);
  await page.goto('/?scene=battle&encounter=gen-130&seed=1&autoAnswer=wrong&fast=1&narration=off');
  const back = `s.battle && s.battle.foeSprite === 'grain-scarab' && s.battle.foeAnims.includes('move')`;
  await waitFor(page, back, 60_000);
  const scarab = (await loggedState(page, back))!.battle!;
  // Other foes walk up first ('move', then 'attack'); a charge is the attack itself.
  expect(scarab.foeAnims.indexOf('attack')).toBeGreaterThanOrEqual(0);
  expect(scarab.foeAnims.indexOf('attack')).toBeLessThan(scarab.foeAnims.indexOf('move'));
  // Its legs run on the way there.
  expect(scarab.foeAnims[scarab.foeAnims.indexOf('attack') + 1]).toBe('run');
  expect(scarab.heroHp).toBeLessThan(scarab.heroMaxHp);
  expect(errors).toEqual([]);
});
