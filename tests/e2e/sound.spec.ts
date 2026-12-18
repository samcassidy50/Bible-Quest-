import { expect, test } from '@playwright/test';
import { state, tap, waitFor } from './helpers';

test('sound board plays every effect without errors', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/?scene=sounds');
  await waitFor(page, "s.scene === 'sounds' && !!s.targets['sound:victory']");
  const names = Object.keys((await state(page)).targets).map((k) => k.replace('sound:', ''));
  for (const name of names) await tap(page, `sound:${name}`);
  expect((await state(page)).sounds).toEqual(names);
  expect(errors).toEqual([]);
});
