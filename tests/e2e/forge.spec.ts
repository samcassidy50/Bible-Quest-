import { expect, test } from '@playwright/test';
import { returningSave, seedSave, snap, state, tap, waitFor, wonAll } from './helpers';

/** Beginnings won: the Might II recipe (gen-011) is found, and two Might to forge it with. */
const BEGINNINGS = Array.from({ length: 11 }, (_, i) => `gen-${String(i + 1).padStart(3, '0')}`);

test('a new recipe glows on the map and in Equipment until the Forge is opened; forging makes a tier II', async ({
  page,
}) => {
  test.setTimeout(120_000);
  // Might and Zeal are set, as winning the passages would have done; a second Might waits in the bag.
  const save = returningSave({ completed: wonAll(BEGINNINGS), recipesSeen: [] });
  save.runes.sword = ['gen-001', 'gen-002'];
  await seedSave(page, save);
  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.scene === 'map' && !s.mapRevealing && !!s.targets.runes");
  expect((await state(page)).mapEquipmentGlow).toBe(true);
  await snap(page, test.info().outputPath('map-glow.png'));

  await tap(page, 'runes');
  await waitFor(page, "s.scene === 'runes' && !!s.runes && !!s.targets.forge");
  expect((await state(page)).runes!.forge).toEqual({ shown: true, glowing: true });
  await snap(page, test.info().outputPath('equipment-forge.png'));

  await tap(page, 'forge');
  await waitFor(page, "s.scene === 'forge' && !!s.forge && !!s.targets.forge");
  let s = await state(page);
  expect(s.forge).toMatchObject({ known: ['might-2'], ready: ['might-2'], selected: 'might-2' });
  // The panel says what forging would change before the player spends anything.
  expect(s.forge!.preview).toEqual(['Attack 11 → 13', 'Right-answer hit 41 → 49']);
  // The fire burns in browsers that can play the loop (WebKit's test build on a PC may not).
  if (test.info().project.name === 'android-landscape')
    await waitFor(page, "s.scene === 'forge' && s.forge.burning");
  // Opening the Forge settles the new recipe.
  expect(s.save!.recipesSeen).toEqual(['might-2']);
  await snap(page, test.info().outputPath('forge.png'));

  await tap(page, 'forge');
  await waitFor(page, "s.scene === 'forge' && !!s.forge && s.forge.made === 'forge-1'");
  await waitFor(page, "s.sounds.includes('anvil')");
  await snap(page, test.info().outputPath('forge-strike.png'));
  // The two Might are used up into one Might II; the screen redraws ready for the next.
  await waitFor(page, "s.scene === 'forge' && !!s.forge && s.forge.made === null");
  s = await state(page);
  expect(s.save!.forged.map((f) => [f.id, f.recipe])).toEqual([['forge-1', 'might-2']]);
  expect(s.forge!.ready).toEqual([]);

  // Back on the map, nothing glows any more.
  await tap(page, 'back');
  await waitFor(page, "s.scene === 'runes' && !!s.runes && !!s.targets.forge");
  expect((await state(page)).runes!.forge).toEqual({ shown: true, glowing: false });
});

test('the Forge button is hidden until a recipe is found; the Forge lists locked recipes', async ({
  page,
}) => {
  await seedSave(page, returningSave({ completed: wonAll(['gen-001', 'gen-002']) }));
  await page.goto('/?scene=runes&fast=1');
  await waitFor(page, "s.scene === 'runes' && !!s.runes && !!s.targets.back");
  const s = await state(page);
  expect(s.runes!.forge).toEqual({ shown: false, glowing: false });
  expect(s.targets.forge).toBeUndefined();
  // Opened directly (dev), it shows every recipe sealed.
  await page.goto('/?scene=forge&fast=1&freeze=1');
  await waitFor(page, "s.scene === 'forge' && !!s.forge");
  expect((await state(page)).forge).toMatchObject({
    known: [],
    ready: [],
    selected: null,
    burning: false,
  });
  await snap(page, test.info().outputPath('forge-empty.png'));
});

test('a passage that gives a recipe drops a scroll stone and opens the New Recipe card', async ({
  page,
}) => {
  test.setTimeout(120_000);
  await seedSave(page, returningSave({ completed: wonAll(BEGINNINGS.slice(0, 10)) }));
  await page.goto('/?scene=battle&encounter=gen-011&seed=1&autoAnswer=correct&fast=1&oneShot=1');
  await waitFor(
    page,
    "!!s.battle && !!s.battle.stone && s.battle.stone.rune === 'recipe:might-2'",
    60_000,
  );
  await waitFor(page, "!!s.battle && s.battle.blessing === 'recipe:might-2'", 30_000);
  await snap(page, test.info().outputPath('recipe-card.png'));
  await waitFor(page, '!!s.battle && s.battle.winSettled', 30_000);
  expect((await state(page)).save!.completed['gen-011']).toBeTruthy();
});
