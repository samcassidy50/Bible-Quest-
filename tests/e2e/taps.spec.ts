import { expect, test, type Page } from '@playwright/test';
import type { SaveData } from '../../src/core/progress/progress';
import { MAP_NODES } from '../../src/core/map/worldMap';
import {
  loggedState,
  logStates,
  returningSave,
  seedSave,
  state,
  tap,
  waitFor,
  wonAll,
} from './helpers';

test.describe.configure({ timeout: 90_000 });

const upTo = (last: string) =>
  MAP_NODES.slice(0, MAP_NODES.findIndex((n) => n.id === last) + 1).map((n) => n.id);

/** A save with every passage up to `last` won. `seen`: those the map has already revealed. */
function wonUpTo(last: string, seen: readonly string[]): SaveData {
  return returningSave({ completed: wonAll(upTo(last)), seenOnMap: [...seen] });
}

/** Presses a target and keeps the finger down until `opened`, then lets go in the same place. */
async function pressUntil(page: Page, key: string, opened: string): Promise<void> {
  const s = await state(page);
  const t = s.targets[key]!;
  const box = (await page.locator('#game canvas').boundingBox())!;
  await page.mouse.move(
    box.x + (t.x * box.width) / s.gameWidth,
    box.y + (t.y * box.height) / s.gameHeight,
  );
  await page.mouse.down();
  await waitFor(page, opened);
  await page.waitForTimeout(300);
  await page.mouse.up();
  await page.waitForTimeout(500);
}

test('letting go of the button that opened a screen taps nothing on that screen', async ({
  page,
}) => {
  await seedSave(page, wonUpTo('gen-007', upTo('gen-008')));
  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.scene === 'map' && !s.mapRevealing && !!s.targets.runes");
  await pressUntil(page, 'runes', "s.scene === 'runes'");
  expect((await state(page)).runes!.item).toBeNull();
});

test('a tap on an open map card never opens the location under it', async ({ page }) => {
  await seedSave(page, wonUpTo('gen-006', upTo('gen-007')));
  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.scene === 'map' && !s.mapRevealing && !!s.targets['stage:gen-007']");
  await tap(page, 'stage:gen-007');
  await waitFor(page, "s.mapCard === 'gen-007'");
  await tap(page, 'stage:gen-006'); // under the card's left half
  await page.waitForTimeout(500);
  expect((await state(page)).mapCard).toBe('gen-007');
});

test('a tap on the frame of the map list never opens the location under it', async ({ page }) => {
  await seedSave(page, wonUpTo('gen-168', upTo('jhn-001'))); // three maps open, so there is a list
  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.mapId === 'john-1' && !s.mapRevealing && !!s.targets['stage:jhn-001']");
  await tap(page, 'mapSwitch');
  await waitFor(page, "!!s.targets['map:egypt']");
  // Just below the last button, where the frame covers the first location.
  const s = await state(page);
  const box = (await page.locator('#game canvas').boundingBox())!;
  await page.touchscreen.tap(
    box.x + (s.targets['stage:jhn-001']!.x * box.width) / s.gameWidth,
    box.y + ((s.targets['map:egypt']!.y + 36) * box.height) / s.gameHeight,
  );
  await page.waitForTimeout(500);
  const after = await state(page);
  expect(after.mapCard).toBeNull();
  expect(after.targets['map:egypt']).toBeTruthy(); // the list is still open
});

test('winning Beginnings draws all three paths on the map', async ({ page }) => {
  await logStates(page);
  await seedSave(page, wonUpTo('gen-011', upTo('gen-011')));
  await page.goto('/?scene=map&fast=1');
  const paths = ['gen-019', 'gen-031', 'gen-052'];
  await waitFor(page, `${JSON.stringify(paths)}.every((id) => s.save.seenOnMap.includes(id))`);
  expect(await loggedState(page, 's.mapRevealing')).toBeTruthy();
});
