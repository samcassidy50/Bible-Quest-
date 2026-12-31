import { expect, test } from '@playwright/test';
import { returningSave, seedSave, snap, state, tap, waitFor } from './helpers';

/** A save with these passages won, some of their windows already seen lit. */
function saveWith(won: Record<string, 1 | 2 | 3>, seen: string[] = []) {
  const save = returningSave();
  for (const [id, stars] of Object.entries(won)) save.completed[id] = { stars, bestAccuracy: 1 };
  save.cardsSeen = seen;
  return save;
}

test('won passages light their windows once; three stars give a gold frame', async ({ page }) => {
  await seedSave(page, saveWith({ 'gen-001': 3, 'gen-002': 2 }, ['gen-001']));
  await page.goto('/?scene=map&fast=1');
  await waitFor(page, "s.scene === 'map' && !s.mapRevealing && !!s.targets.cards");
  expect((await state(page)).mapCardsGlow).toBe(true);
  await tap(page, 'cards');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  const wall = (await state(page)).cards!;
  expect(wall).toMatchObject({ page: 0, earned: 2, fresh: ['gen-002'] });
  expect(wall.shown.slice(0, 3)).toEqual([
    { id: 'gen-001', lit: true, gold: true, painted: true },
    { id: 'gen-002', lit: true, gold: false, painted: true },
    { id: 'gen-003', lit: false, gold: false, painted: true },
  ]);
  await page.waitForTimeout(500);
  await snap(page, test.info().outputPath('cards.png'));

  // Seen now: the map button rests, and nothing lights up again.
  await tap(page, 'back');
  await waitFor(page, "s.scene === 'map' && !s.mapRevealing && !!s.targets.cards");
  expect((await state(page)).mapCardsGlow).toBe(false);
  await tap(page, 'cards');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  expect((await state(page)).cards!.fresh).toEqual([]);
});

test('a lit window opens its passage to read again; a dark one stays shut', async ({ page }) => {
  await seedSave(page, saveWith({ 'gen-001': 3 }));
  await page.goto('/?scene=cards&fast=1');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  await tap(page, 'card:gen-002');
  await page.waitForTimeout(300);
  expect((await state(page)).cardOpen).toBeNull();
  await tap(page, 'card:gen-001');
  await waitFor(page, "s.cardOpen === 'gen-001'");
  await snap(page, test.info().outputPath('card-open.png'));
  await tap(page, 'back');
  await waitFor(page, "s.scene === 'cards' && !!s.cards && s.cardOpen === null");
});

test('a card that can move plays on hover, and when tapped before it opens', async ({ page }) => {
  await seedSave(page, saveWith({ 'gen-001': 3 }, ['gen-001']));
  await page.goto('/?scene=cards');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  const { targets, gameWidth, gameHeight } = await state(page);
  const box = (await page.locator('#game canvas').boundingBox())!;
  const over = (t: { x: number; y: number }) =>
    page.mouse.move(box.x + (t.x / gameWidth) * box.width, box.y + (t.y / gameHeight) * box.height);
  await over(targets['card:gen-001']!);
  await waitFor(page, "s.cardsMoving.includes('gen-001')");
  await page.waitForTimeout(500);
  await snap(page, test.info().outputPath('card-moving.png'));
  await waitFor(page, 's.cardsMoving.length === 0');
  expect((await state(page)).cardOpen).toBeNull();

  // Tapped: it moves first, then opens.
  await tap(page, 'card:gen-001');
  await waitFor(page, "s.cardsMoving.includes('gen-001') && s.cardOpen === null");
  await waitFor(page, "s.cardOpen === 'gen-001'");
  await tap(page, 'back');
  await waitFor(page, 's.cardOpen === null && !!s.cards');

  // A second tap opens it without waiting.
  await tap(page, 'card:gen-001');
  await tap(page, 'card:gen-001');
  await waitFor(page, "s.cardOpen === 'gen-001'");
});

test('with movement off a card opens at once', async ({ page }) => {
  await seedSave(page, saveWith({ 'gen-001': 3 }, ['gen-001']));
  await page.goto('/?scene=cards&freeze=1');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  await tap(page, 'card:gen-001');
  await waitFor(page, "s.cardOpen === 'gen-001'");
  expect((await state(page)).cardsMoving).toEqual([]);
});

test('the wall keeps only the movement of the page it shows', async ({ page }) => {
  await seedSave(page, saveWith({ 'gen-001': 3, 'gen-019': 1 }, ['gen-001', 'gen-019']));
  await page.goto('/?scene=cards&fast=1');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  expect((await state(page)).cardMovesLoaded).toEqual(['gen-001']);
  await tap(page, 'cards:next');
  await waitFor(page, '!!s.cards && s.cards.page === 1');
  expect((await state(page)).cardMovesLoaded).toEqual(['gen-019']);
  // Back again: loaded afresh, and it still plays.
  await tap(page, 'cards:prev');
  await waitFor(page, '!!s.cards && s.cards.page === 0');
  expect((await state(page)).cardMovesLoaded).toEqual(['gen-001']);
  await tap(page, 'card:gen-001');
  await waitFor(page, "s.cardsMoving.includes('gen-001')");
  await waitFor(page, "s.cardOpen === 'gen-001'");
});

test('arrows on an open card read on through the won passages', async ({ page }) => {
  await seedSave(page, saveWith({ 'gen-001': 3, 'gen-003': 1, 'gen-154': 2 }));
  await page.goto('/?scene=cards&fast=1');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  await tap(page, 'card:gen-001');
  await waitFor(page, "s.cardOpen === 'gen-001' && !!s.targets['card:next']");
  expect((await state(page)).targets['card:prev']).toBeUndefined();
  await tap(page, 'card:next');
  await waitFor(page, "s.cardOpen === 'gen-003'");
  await tap(page, 'card:next');
  await waitFor(page, "s.cardOpen === 'gen-154' && !s.targets['card:next']");
  // Back opens the wall where this card hangs.
  await tap(page, 'back');
  await waitFor(page, "!!s.cards && !!s.targets['card:gen-154']");
});

test('a save from before story cards still loads, with its windows lit', async ({ page }) => {
  const save = saveWith({ 'gen-001': 3, 'gen-020': 1 }) as Partial<ReturnType<typeof saveWith>>;
  delete save.cardsSeen;
  await seedSave(page, save as ReturnType<typeof saveWith>);
  await page.goto('/?scene=cards&fast=1');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  const wall = (await state(page)).cards!;
  expect(wall.earned).toBe(2);
  expect(wall.fresh).toContain('gen-001');
});

test('the wall turns page by page, keeps its page, and a long passage scrolls', async ({
  page,
}) => {
  // Everything but the last long passage has been seen, so the wall opens on the first page.
  await seedSave(page, saveWith({ 'gen-001': 3, 'gen-154': 2 }, ['gen-001', 'gen-154']));
  await page.goto('/?scene=cards&fast=1');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  const { pages } = (await state(page)).cards!;
  expect(pages).toBeGreaterThan(1);
  let at = 0;
  while (!(await state(page)).cards!.shown.some((c) => c.id === 'gen-154')) {
    await tap(page, 'cards:next');
    at++;
    await waitFor(page, `!!s.cards && s.cards.page === ${at}`);
  }
  await tap(page, 'card:gen-154');
  await waitFor(page, "s.cardOpen === 'gen-154' && s.cardScrollable");
  // Dragging up on the page scrolls the passage down.
  const box = (await page.locator('#game canvas').boundingBox())!;
  await page.mouse.move(box.x + box.width * 0.7, box.y + box.height * 0.7);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width * 0.7, box.y + box.height * 0.4, { steps: 8 });
  await page.mouse.up();
  await waitFor(page, 's.cardScrolled > 0');
  await snap(page, test.info().outputPath('card-scrolled.png'));

  // Back returns to the same page; from the map the wall starts at the first page again.
  await tap(page, 'back');
  await waitFor(page, `!!s.cards && s.cards.page === ${at}`);
  await tap(page, 'back');
  await waitFor(page, "s.scene === 'map' && !s.mapRevealing && !!s.targets.cards");
  await tap(page, 'cards');
  await waitFor(page, "s.scene === 'cards' && !!s.cards");
  expect((await state(page)).cards!.page).toBe(0);
});
