import { expect, test } from '@playwright/test';
import { ENCOUNTERS } from './content';
import { snap, state, waitFor } from './helpers';

test.describe.configure({ timeout: 150_000 });

/** Each environment variant (flood twice: storm and clearing) with the first passage set in it. */
const ENVIRONMENTS = new Map<string, string>();
for (const e of ENCOUNTERS) {
  const name = e.setting === 'flood' ? `flood-${e.weather}` : e.setting;
  if (!ENVIRONMENTS.has(name)) ENVIRONMENTS.set(name, e.id);
}

/** The backdrop viewer's order (BACKDROP_VARIANTS in src/scenes/debug/BackdropViewerScene.ts). */
const VIEWER_ORDER = [
  'deep',
  'light',
  'shore',
  'wilds',
  'garden',
  'grove',
  'wilderness',
  'fields',
  'shipyard',
  'flood-storm',
  'flood-clearing',
  'babel',
  'sodom',
  'plain',
  'brimstone',
  'canaan',
  'dothan',
  'caravan',
  'estate',
  'prison',
  'nile',
  'palace',
  'granary',
  'goshen',
  'jordan',
  'cana',
  'temple',
  'well',
  'galilee',
  'lake-storm',
  'jerusalem',
  'sheepfold',
  'bethany',
  'upper-room',
  'vineyard',
  'gethsemane',
  'courtyard',
  'golgotha',
  'garden-tomb',
  'cave', // the Cave Run's, with no passage
];

test('every environment but the cave has a passage set in it', () => {
  expect([...ENVIRONMENTS.keys()].sort()).toEqual(VIEWER_ORDER.filter((n) => n !== 'cave').sort());
});

/**
 * Four varied environments stand for the rest in the real screens: rays, a storm, falling fire and
 * a room in Egypt. The backdrop viewer test below draws every environment.
 */
for (const name of ['light', 'flood-storm', 'brimstone', 'palace']) {
  const id = ENVIRONMENTS.get(name);
  test(`${name}: renders in the reading and the battle without errors`, async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (e) => errors.push(e.message));
    await page.goto(`/?scene=scripture&encounter=${id}&seed=1&fast=1&freeze=1`);
    await waitFor(page, "s.scene === 'scripture' && !!s.scripture && s.scripture.elapsedMs > 3000");
    await snap(page, test.info().outputPath(`${name}-reading.png`));
    await page.goto(`/?scene=battle&encounter=${id}&seed=1&freeze=1`);
    await waitFor(page, "s.scene === 'battle' && !!s.battle && !s.busy");
    await snap(page, test.info().outputPath(`${name}-battle.png`));
    expect(errors).toEqual([]);
  });
}

/** Painted pixel-art layers (scripts/art/paint_backdrops.py); the rest falls back to code. */
const PAINTED: Record<string, string[]> = {
  grove: ['sky', 'far', 'mid', 'ground', 'landmark'],
  fields: ['sky', 'far', 'mid', 'ground', 'landmark'],
  shipyard: ['sky', 'far', 'mid', 'ground', 'landmark'],
  'flood-storm': ['sky', 'far', 'mid', 'ground', 'landmark'],
  'flood-clearing': ['sky', 'far', 'mid', 'ground', 'landmark'],
  babel: ['sky', 'far', 'mid', 'ground', 'landmark'],
  sodom: ['sky', 'far', 'mid', 'ground', 'landmark'],
  canaan: ['sky', 'far', 'mid', 'ground', 'landmark'],
  dothan: ['sky', 'far', 'mid', 'ground', 'landmark'],
  caravan: ['sky', 'far', 'mid', 'ground', 'landmark'],
  estate: ['sky', 'far', 'mid', 'ground', 'landmark'],
  palace: ['sky', 'far', 'mid', 'ground', 'landmark'],
  granary: ['sky', 'far', 'mid', 'ground', 'landmark'],
  goshen: ['sky', 'far', 'mid', 'ground', 'landmark'],
  temple: ['sky', 'far', 'mid', 'ground', 'landmark'],
  well: ['sky', 'far', 'mid', 'ground', 'landmark'],
  galilee: ['sky', 'far', 'mid', 'ground', 'landmark'],
  jerusalem: ['sky', 'far', 'mid', 'ground', 'landmark'],
  sheepfold: ['sky', 'far', 'mid', 'ground', 'landmark'],
  bethany: ['sky', 'far', 'mid', 'ground', 'landmark'],
  'upper-room': ['sky', 'far', 'mid', 'ground', 'landmark'],
  'garden-tomb': ['sky', 'far', 'mid', 'ground', 'landmark'],
};

test('backdrop viewer shows every environment with no text, tap for the next', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/?scene=backdrops&freeze=1');
  for (const name of VIEWER_ORDER) {
    await waitFor(page, `s.scene === 'backdrops' && s.backdrop === '${name}'`);
    const painted = (await state(page)).backdropPainted;
    expect(painted, `${name} painted layers`).toEqual(
      PAINTED[name] ?? ['sky', 'far', 'mid', 'ground'],
    );
    await snap(page, test.info().outputPath(`clean-${name}.png`));
    const box = (await page.locator('#game canvas').boundingBox())!;
    await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2);
  }
  await waitFor(page, "s.backdrop === 'deep'"); // wraps around
  expect(errors).toEqual([]);
});

test('each passage shows its own smooth picture', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  // The viewer turns through the passages' pictures, dropping each one as the next loads.
  await page.goto('/?scene=backdrops&encounter=gen-001');
  for (const { id } of ENCOUNTERS.slice(0, 4)) {
    await waitFor(page, `s.scene === 'backdrops' && s.backdrop === '${id}'`);
    expect((await state(page)).backdropPicture).toBe(id);
    await page.keyboard.press('ArrowRight');
  }
  for (const scene of ['scripture', 'battle']) {
    await page.goto(`/?scene=${scene}&encounter=gen-118&seed=1&freeze=1`);
    await waitFor(page, `s.scene === '${scene}' && s.backdropPicture === 'gen-118'`);
  }
  expect(errors).toEqual([]);
});

test('the menus stand in front of smooth pictures', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  for (const [scene, picture] of [
    ['heroSelect', 'gen-008'],
    ['heroName', 'gen-008'],
    ['runes', 'gen-136'],
    ['settings', 'gen-026'],
  ]) {
    await page.goto(`/?scene=${scene}&freeze=1`);
    await waitFor(page, `s.scene === '${scene}' && s.backdropPicture === '${picture}'`);
    await snap(page, test.info().outputPath(`menu-${scene}.png`));
  }
  expect(errors).toEqual([]);
});

test('a resize or another environment replaces the effects instead of piling them up', async ({
  page,
}) => {
  // Not frozen, so the storm's rain and mist loop.
  await page.goto('/?scene=backdrops&env=flood-storm');
  await waitFor(page, "s.scene === 'backdrops' && s.backdrop === 'flood-storm'");
  const { backdropTweens: first, gameWidth } = await state(page);
  expect(first).toBeGreaterThan(50);
  // A narrower screen, then the first one again: each resize lays the backdrop out afresh.
  const viewport = page.viewportSize()!;
  await page.setViewportSize({ width: Math.round(viewport.height * 1.6), height: viewport.height });
  await waitFor(page, `s.gameWidth !== ${gameWidth}`);
  await page.setViewportSize(viewport);
  await waitFor(page, `s.gameWidth === ${gameWidth}`);
  expect((await state(page)).backdropTweens).toBe(first);
  // Away to the next environment and back.
  await page.keyboard.press('ArrowRight');
  await waitFor(page, "s.backdrop === 'flood-clearing'");
  await page.keyboard.press('ArrowLeft');
  await waitFor(page, "s.backdrop === 'flood-storm'");
  expect((await state(page)).backdropTweens).toBe(first);
});
