import { expect, test } from '@playwright/test';
import { returningSave, seedSave, snap, state, tap, waitFor } from './helpers';

/** Every Genesis passage on the way to John, won. */
function josephWon() {
  const save = returningSave();
  const range = (a: number, b: number) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
  const ids = [
    ...[...range(1, 11), ...range(19, 27), ...range(118, 120), ...range(124, 161)],
    ...range(166, 168),
  ].map((n) => `gen-${String(n).padStart(3, '0')}`);
  for (const id of ids) save.completed[id] = { stars: 3, bestAccuracy: 1 };
  save.seenOnMap = [...ids, 'gen-031', 'gen-052', 'jhn-001'];
  return save;
}

test('winning Joseph opens the Gospel of John, reached from the list of maps', async ({ page }) => {
  await seedSave(page, josephWon());
  await page.goto('/?scene=map&map=genesis&fast=1');
  await waitFor(page, "s.scene === 'map' && s.mapId === 'genesis' && !s.mapRevealing");
  await tap(page, 'mapSwitch');
  await waitFor(page, "!!s.targets['map:john-1'] && !!s.targets['map:egypt']");
  expect((await state(page)).targets['map:john-2']).toBeUndefined();
  await snap(page, test.info().outputPath('map-list.png'));
  await tap(page, 'map:john-1');
  await waitFor(page, "s.scene === 'map' && s.mapId === 'john-1' && !s.mapRevealing");
  expect((await state(page)).map!.find((m) => m.id === 'jhn-001')!.state).toBe('open');
  await snap(page, test.info().outputPath('map-john-1.png'));
});

test('a second tap on the map button closes the list', async ({ page }) => {
  await seedSave(page, josephWon());
  await page.goto('/?scene=map&map=egypt&fast=1');
  await waitFor(page, "s.scene === 'map' && s.mapId === 'egypt' && !s.mapRevealing");
  await tap(page, 'mapSwitch');
  await waitFor(page, "!!s.targets['map:genesis']");
  await tap(page, 'mapSwitch');
  await waitFor(page, "!s.targets['map:genesis'] && s.mapId === 'egypt'");
});

for (const map of ['john-2', 'john-3'])
  test(`shows the ${map} map`, async ({ page }) => {
    await page.goto(`/?scene=map&map=${map}&unlockAll=1&fast=1`);
    await waitFor(page, `s.scene === 'map' && s.mapId === '${map}' && !s.mapRevealing`);
    await snap(page, test.info().outputPath(`map-${map}.png`));
  });

test('plays a John passage through to the win screen', async ({ page }) => {
  await page.goto(
    '/?scene=battle&encounter=jhn-029&seed=7&fast=1&autoAnswer=correct&autoCollect=1&oneShot=1&narration=off',
  );
  await waitFor(page, 's.battle && s.targets');
  await snap(page, test.info().outputPath('battle-jhn-029.png'));
  await waitFor(page, "s.battle && s.battle.result === 'VICTORY'", 60_000);
});
