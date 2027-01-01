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

/**
 * Four varied environments stand for the rest in the real screens: rays, a storm, falling fire and
 * a room in Egypt. The backdrop viewer test below draws every passage.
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

test('backdrop viewer shows every passage with no text, tap for the next', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/?scene=backdrops&freeze=1');
  const firsts = new Set(ENVIRONMENTS.values());
  for (const { id } of ENCOUNTERS) {
    await waitFor(page, `s.scene === 'backdrops' && s.backdrop === '${id}'`);
    // John's pictures are still to be painted: a plain sky stands in for them.
    expect((await state(page)).backdropPicture).toBe(id.startsWith('jhn-') ? null : id);
    if (firsts.has(id)) await snap(page, test.info().outputPath(`clean-${id}.png`));
    const box = (await page.locator('#game canvas').boundingBox())!;
    await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2);
  }
  await waitFor(page, `s.backdrop === '${ENCOUNTERS[0]!.id}'`); // wraps around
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
  // Leaving while the last page's picture still loads makes WebKit report the cancelled downloads.
  await waitFor(page, `s.backdropPicture === '${ENCOUNTERS[4]!.id}'`);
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

test('a resize or another passage replaces the effects instead of piling them up', async ({
  page,
}) => {
  // Not frozen, so the storm's rain and mist loop.
  const storm = ENVIRONMENTS.get('flood-storm')!;
  const next = ENCOUNTERS[ENCOUNTERS.findIndex((e) => e.id === storm) + 1]!.id;
  await page.goto(`/?scene=backdrops&encounter=${storm}`);
  await waitFor(page, `s.scene === 'backdrops' && s.backdrop === '${storm}'`);
  const { backdropTweens: first, gameWidth } = await state(page);
  expect(first).toBeGreaterThan(50);
  // A narrower screen, then the first one again: each resize lays the backdrop out afresh.
  const viewport = page.viewportSize()!;
  await page.setViewportSize({ width: Math.round(viewport.height * 1.6), height: viewport.height });
  await waitFor(page, `s.gameWidth !== ${gameWidth}`);
  await page.setViewportSize(viewport);
  await waitFor(page, `s.gameWidth === ${gameWidth}`);
  expect((await state(page)).backdropTweens).toBe(first);
  // Away to the next passage and back.
  await page.keyboard.press('ArrowRight');
  await waitFor(page, `s.backdrop === '${next}'`);
  await page.keyboard.press('ArrowLeft');
  await waitFor(page, `s.backdrop === '${storm}'`);
  expect((await state(page)).backdropTweens).toBe(first);
});
