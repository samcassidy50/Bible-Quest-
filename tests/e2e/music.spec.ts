import { expect, test } from '@playwright/test';
import { state, tap, waitFor } from './helpers';

test('each scene picks its background track, and Music can be switched off', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-001&seed=3&fast=1');
  // Battles and readings are silent on purpose, so the narration and sound effects stand alone.
  await waitFor(page, "s.scene === 'battle' && !!s.targets['action:attack']");
  expect((await state(page)).music).toBeNull();

  await page.goto('/?scene=settings');
  await waitFor(page, "s.scene === 'settings' && !!s.targets['setting:music']");
  expect((await state(page)).music).toBe('map');

  await tap(page, 'setting:music');
  await waitFor(page, 's.save.settings.music === false && s.music === null');
  await waitFor(page, "!!s.targets['setting:music']");
  await tap(page, 'setting:music');
  await waitFor(page, "s.save.settings.music === true && s.music === 'map'");
});

test('the music pauses while the app is in the background and resumes after', async ({ page }) => {
  await page.goto('/?scene=settings');
  await waitFor(page, "s.scene === 'settings' && s.music === 'map'");
  const setHidden = (hidden: boolean) =>
    page.evaluate((h) => {
      Object.defineProperty(document, 'hidden', { configurable: true, get: () => h });
      document.dispatchEvent(new Event('visibilitychange'));
    }, hidden);

  await setHidden(true);
  await waitFor(page, 's.paused && s.musicSuspended');
  await setHidden(false);
  await waitFor(page, "!s.paused && !s.musicSuspended && s.music === 'map'");
});
