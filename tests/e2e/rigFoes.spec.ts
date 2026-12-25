import { expect, test } from '@playwright/test';
import { state, waitFor } from './helpers';

/** Foes built by the body-plan rig (scripts/art/foe_rig/, `/new-foe` skill). */
test.describe.configure({ timeout: 90_000 });

test('a rig foe attacks with its body plan voice', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-137&seed=1&autoAnswer=wrong&fast=1&narration=off');
  await waitFor(page, "s.sounds.includes('foeObject')", 60_000);
  expect((await state(page)).sounds).not.toContain('foeAttack');
});
