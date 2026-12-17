import { expect, test } from '@playwright/test';
import { state, waitFor } from './helpers';

test.describe.configure({ timeout: 90_000 });

test('a slime attacks with its recorded voice instead of the synthesized cue', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-005&seed=1&autoAnswer=wrong&fast=1&narration=off');
  await waitFor(page, "s.sounds.includes('foe:slime-attack')", 60_000);
  const sounds = (await state(page)).sounds;
  expect(sounds).not.toContain('foeAttack');
});
