import { expect, test, type Page } from '@playwright/test';
import { snap, state, tap, waitFor } from './helpers';

test.describe.configure({ timeout: 90_000 });

const KEY = 'bible-quest-save';
const field = (page: Page) => page.locator('#game input');

/** A save past the first run (hero chosen, intro seen), optionally with a name. */
async function seedReturning(page: Page, heroName: string | null): Promise<void> {
  await page.addInitScript(
    ([k, v]) => {
      if (window.localStorage.getItem(k!) === null) window.localStorage.setItem(k!, v!);
    },
    [KEY, JSON.stringify({ version: 2, introSeen: true, settings: { hero: 'boy', heroName } })],
  );
}

test('a new player names their hero after choosing one, then meets the angel', async ({ page }) => {
  await page.goto('/?narration=off&fast=1');
  await waitFor(page, "s.scene === 'title'");
  await page.locator('#game canvas').tap();
  await waitFor(page, "s.scene === 'heroSelect' && !!s.targets['hero:girl']");
  await tap(page, 'hero:girl');

  await waitFor(page, "s.scene === 'heroName' && !!s.heroName && !!s.targets.skip");
  const s = await state(page);
  expect(s.targets['back']).toBeUndefined(); // a new player names (or skips) first
  expect(s.heroName).toEqual({ value: '', valid: false }); // Start waits for a name
  await expect(field(page)).toBeVisible();
  await snap(page, test.info().outputPath('hero-name-empty.png'));

  // What the player types is tidied: digits go, spaces are trimmed.
  await field(page).fill('  Sam99 ');
  await waitFor(page, "s.heroName && s.heroName.valid && s.heroName.value === 'Sam'");
  await expect(field(page)).toHaveValue('  Sam '); // digits never show in the field
  await snap(page, test.info().outputPath('hero-name-typed.png'));
  await field(page).press('Enter');

  await waitFor(page, "s.scene === 'intro' && !!s.intro");
  const after = await state(page);
  expect(after.save?.settings.heroName).toBe('Sam');
  expect(after.save?.settings.hero).toBe('girl');
  expect(after.nameShown['intro']).toBe('Welcome, Sam!');
  // The <input> goes away with the screen.
  await expect(field(page)).toHaveCount(0);
});

test('Skip keeps the hero nameless; they are called Pilgrim', async ({ page }) => {
  await page.goto('/?scene=heroName&narration=off&fast=1');
  await waitFor(page, "s.scene === 'heroName' && !!s.targets.skip");
  await tap(page, 'skip');
  await waitFor(page, "s.scene === 'intro' && !!s.intro");
  const s = await state(page);
  expect(s.save?.settings.heroName).toBeNull();
  expect(s.nameShown['intro']).toBe('Welcome, Pilgrim!');
});

test('Start works by tap, and a name with no letters is not accepted', async ({ page }) => {
  await page.goto('/?scene=heroName&narration=off&fast=1');
  await waitFor(page, "s.scene === 'heroName' && !!s.targets.start");
  await field(page).fill('1234');
  await waitFor(page, 's.heroName && !s.heroName.valid');
  await tap(page, 'start'); // disabled: nothing happens
  await page.waitForTimeout(400);
  expect((await state(page)).scene).toBe('heroName');
  await field(page).fill('Ana');
  await waitFor(page, 's.heroName && s.heroName.valid');
  await tap(page, 'start');
  await waitFor(page, "s.scene === 'intro'");
  expect((await state(page)).save?.settings.heroName).toBe('Ana');
});

test('Settings changes the name and comes back', async ({ page }) => {
  await seedReturning(page, 'Sam');
  await page.goto('/?scene=settings&fast=1');
  await waitFor(page, "s.scene === 'settings' && !!s.targets.name");
  expect((await state(page)).nameShown['settings']).toBe('Name: Sam ›');
  await tap(page, 'name');
  await waitFor(page, "s.scene === 'heroName' && !!s.targets.back && !!s.heroName");
  expect((await state(page)).targets['skip']).toBeUndefined();
  await expect(field(page)).toHaveValue('Sam'); // starts from the saved name
  await field(page).fill('Mary Ann');
  await waitFor(page, "s.heroName && s.heroName.value === 'Mary Ann'");
  await tap(page, 'start');
  await waitFor(page, "s.scene === 'settings' && s.nameShown.settings === 'Name: Mary Ann ›'");
  expect((await state(page)).save?.settings.heroName).toBe('Mary Ann');

  // Back leaves the name as it was.
  await tap(page, 'name');
  await waitFor(page, "s.scene === 'heroName' && !!s.targets.back");
  await field(page).fill('Zed');
  await tap(page, 'back');
  await waitFor(page, "s.scene === 'settings'");
  expect((await state(page)).save?.settings.heroName).toBe('Mary Ann');
});

test('the name shows on the title, map, character sheet and result panel', async ({ page }) => {
  await seedReturning(page, 'Sam');
  await page.goto('/?fast=1');
  await waitFor(page, "s.scene === 'title' && s.nameShown.title === 'Continue, Sam'");
  await snap(page, test.info().outputPath('title.png'));

  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.scene === 'map' && s.nameShown.map === 'Sam'");
  await snap(page, test.info().outputPath('map.png'));

  await page.goto('/?scene=character&fast=1');
  await waitFor(page, "s.scene === 'character' && s.nameShown.character === 'Sam'");
  await snap(page, test.info().outputPath('character.png'));

  await page.goto('/?scene=battle&encounter=gen-001&seed=1&autoAnswer=correct&fast=1');
  await waitFor(page, "s.battle && s.battle.result === 'VICTORY' && !!s.targets.primary", 60_000);
  expect((await state(page)).nameShown['result']).toBe('Well done, Sam!');
  await snap(page, test.info().outputPath('result.png'));
});

test('?name= overrides the saved name in dev builds', async ({ page }) => {
  await page.goto('/?scene=map&fast=1&name=Ruth');
  await waitFor(page, "s.scene === 'map' && s.nameShown.map === 'Ruth'");
});
