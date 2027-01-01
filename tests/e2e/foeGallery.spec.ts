import { expect, test } from '@playwright/test';
import { state, waitFor } from './helpers';

/** The foe gallery's mode buttons: one animation on repeat instead of the whole loop. */
test.describe.configure({ timeout: 90_000 });

test('the gallery buttons pick one animation for every foe, and a tap on them keeps the page', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/?scene=foes&encounter=gen-129');
  await waitFor(page, "s.scene === 'foes' && s.foeGallery && s.foeGallery.encounter === 'gen-129'");
  const gallery = (await state(page)).foeGallery!;
  expect(gallery.mode).toBe('loop');
  expect(gallery.buttons.map((b) => b.mode)).toEqual([
    'loop',
    'idle',
    'move',
    'attack',
    'hurt',
    'death',
    'heavy',
    'guard',
    'trick',
  ]);

  // Tap the Attack button: every foe attacks on repeat, and the passage stays.
  const box = (await page.locator('#game canvas').boundingBox())!;
  const attack = gallery.buttons.find((b) => b.mode === 'attack')!;
  await page.mouse.click(box.x + attack.x * box.width, box.y + attack.y * box.height);
  await waitFor(page, "s.foeGallery.mode === 'attack'");
  await waitFor(page, "s.foeGallery.playing.every((p) => p === 'attack')");
  expect((await state(page)).foeGallery!.encounter).toBe('gen-129');

  // Keys 1–9 pick too; the mode carries over to the next passage.
  await page.keyboard.press('3');
  await waitFor(
    page,
    "s.foeGallery.mode === 'move' && s.foeGallery.playing.every((p) => p === 'move')",
  );
  await page.keyboard.press('ArrowRight');
  await waitFor(page, "s.foeGallery.encounter !== 'gen-129'");
  expect((await state(page)).foeGallery!.mode).toBe('move');
  await page.keyboard.press('5');
  await waitFor(page, "s.foeGallery.playing.every((p) => p === 'hurt')");
  expect(errors).toEqual([]);
});

test('the pixel guides page through the gallery with their own guard and second attack', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/?scene=foes&guide=dither-crab');
  await waitFor(page, "s.scene === 'foes' && s.foeGallery");
  expect((await state(page)).foeGallery!.foes).toContain('guide-dither-crab');
  await page.keyboard.press('8');
  await waitFor(page, "s.foeGallery.playing.every((p) => p === 'guard')");
  await page.keyboard.press('9');
  await waitFor(page, "s.foeGallery.playing.every((p) => p === 'trick')");
  expect(errors).toEqual([]);
});
