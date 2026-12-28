import { expect, test } from '@playwright/test';
import {
  battle,
  closeCard,
  heroTurn,
  loggedState,
  logStates,
  playTurn,
  snap,
  state,
  tap,
  waitFor,
} from './helpers';

// Foe habits (docs/foe-habits-spec.md): gen-008 has storm foes, gen-006 fire foes,
// gen-007 blue slimes (life drain), gen-128 a thorn plant, gen-011 a leaf wisp in armor.
test.describe.configure({ timeout: 90_000 });

const ARMED = 'specials=sword,shield&energy=10&freeze=1&fast=1&narration=off';

test('a storm foe shows its charge, then a strike that the Shield stops', async ({ page }) => {
  await page.goto(`/?scene=battle&encounter=gen-008&seed=5&${ARMED}`);
  await waitFor(page, "s.battle && s.battle.habitCard === 'Big Strike!'");
  await snap(page, test.info().outputPath('habit-card.png'));
  await closeCard(page, 'Big Strike!');
  expect(await battle(page)).toMatchObject({ nextMove: 'charge', moveBadges: 1 });

  await playTurn(page, 'attack', false);
  await waitFor(page, "!s.busy && s.battle.nextMove === 'strike'");
  expect((await battle(page)).heroHp).toBe((await battle(page)).heroMaxHp);
  await snap(page, test.info().outputPath('charged.png'));

  // Tapping the badge explains the move again.
  await tap(page, 'next-move');
  await closeCard(page, 'Big Strike!');

  await playTurn(page, 'shield', false);
  await waitFor(page, "!s.busy && s.battle.nextMove === 'charge'");
  const b = await battle(page);
  expect(b.heroHp).toBe(b.heroMaxHp);
  expect(b.blocks).toBe(0);
  expect((await state(page)).sounds).toContain('foeStrike');

  // The card is not shown again.
  await page.reload();
  await heroTurn(page);
  expect((await state(page)).save!.habitsSeen).toEqual(['charge']);
});

test('a fire hit burns for two more turns', async ({ page }) => {
  await page.goto(`/?scene=battle&encounter=gen-006&seed=3&${ARMED}`);
  await closeCard(page, 'Fire Burns!');
  await playTurn(page, 'attack', false);
  await waitFor(page, '!s.busy && s.battle.burnTicks === 2');
  expect((await battle(page)).heroHp).toBeLessThan((await battle(page)).heroMaxHp);
  await snap(page, test.info().outputPath('burning.png'));
});

test('without the Shield the same foe just hits, with no card', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-008&seed=5&specials=sword&freeze=1&fast=1');
  await heroTurn(page);
  expect(await battle(page)).toMatchObject({ nextMove: 'hit', habitCard: null });
});

test('the thunder cloud charges in its own art, holds it, then lands its heavy attack', async ({
  page,
}) => {
  await page.goto(`/?scene=battle&encounter=gen-168&seed=5&${ARMED}`);
  await closeCard(page, 'Big Strike!');
  await playTurn(page, 'attack', false);
  await waitFor(page, "!s.busy && s.battle.nextMove === 'strike'");
  let b = await battle(page);
  expect(b.heroHp).toBe(b.heroMaxHp);
  expect(b.foeAnims).toContain('charge');
  expect(b.foeAnims).not.toContain('heavy');
  await snap(page, test.info().outputPath('cloud-charged.png'));

  await playTurn(page, 'attack', false);
  await waitFor(page, "!s.busy && s.battle.nextMove === 'charge'");
  b = await battle(page);
  expect(b.foeAnims).toContain('heavy');
  // Struck while it was charged, it flinched in its charged art and never dropped to the plain hurt.
  const charge = b.foeAnims.indexOf('charge');
  const between = b.foeAnims.slice(charge, b.foeAnims.indexOf('heavy'));
  expect(between).toEqual(['charge', 'chargedHurt']);
  expect(b.heroHp).toBeLessThan(b.heroMaxHp);
});

test('a wave charges too, and one Shield block stops its crash', async ({ page }) => {
  await page.goto(`/?scene=battle&encounter=gen-023&seed=5&${ARMED}`);
  await closeCard(page, 'Big Strike!');
  await playTurn(page, 'attack', false);
  await waitFor(page, "!s.busy && s.battle.nextMove === 'strike'");
  await playTurn(page, 'shield', false);
  await waitFor(page, "!s.busy && s.battle.nextMove === 'charge'");
  const b = await battle(page);
  expect(b.foeAnims).toEqual(expect.arrayContaining(['charge', 'heavy']));
  expect(b.heroHp).toBe(b.heroMaxHp);
});

test('a blue slime heals by what it drains, and a block stops both', async ({ page }) => {
  await page.goto(`/?scene=battle&encounter=gen-007&seed=5&${ARMED}`);
  await waitFor(page, "s.battle && s.battle.habitCard === 'Life Drain!'");
  await snap(page, test.info().outputPath('drain-card.png'));
  await closeCard(page, 'Life Drain!');
  expect(await battle(page)).toMatchObject({ nextMove: 'drain' });
  const full = (await battle(page)).foeHp;

  // A wrong Shield does no damage, and one block takes the drain.
  await playTurn(page, 'shield', false);
  await heroTurn(page);
  let b = await battle(page);
  expect(b).toMatchObject({ foeHp: full, heroHp: b.heroMaxHp, blocks: 0 });

  // A jab of about 10, then a drain of about 8 gives most of it back.
  await playTurn(page, 'attack', false);
  await heroTurn(page);
  b = await battle(page);
  expect(b.heroHp).toBeLessThan(b.heroMaxHp);
  expect(b.foeHp).toBeGreaterThan(full - 9);
  expect((await state(page)).sounds).toContain('heal');
  await snap(page, test.info().outputPath('drained.png'));
});

test('thorns warn on the Sword button, then hurt a hero who uses it', async ({ page }) => {
  await page.goto(`/?scene=battle&encounter=gen-128&seed=5&${ARMED}`);
  await closeCard(page, 'Sharp Thorns!');
  expect(await battle(page)).toMatchObject({ thornWarning: true, nextMove: 'hit' });
  await snap(page, test.info().outputPath('thorns.png'));
  await tap(page, 'thorns');
  await closeCard(page, 'Sharp Thorns!');

  // One block for the foe's own hit, none left for the thorns.
  await playTurn(page, 'shield', false);
  await heroTurn(page);
  const before = await battle(page);
  expect(before.heroHp).toBe(before.heroMaxHp);
  await playTurn(page, 'sword', false);
  await heroTurn(page);
  // The thorns and the foe's own hit: about 12 each.
  expect(before.heroHp - (await battle(page)).heroHp).toBeGreaterThan(18);
});

test('thorns can take the last health, and the hero then prays', async ({ page }) => {
  await logStates(page);
  await page.goto(`/?scene=battle&encounter=gen-128&seed=5&hp=5&${ARMED}`);
  await closeCard(page, 'Sharp Thorns!');
  await playTurn(page, 'sword', false);
  await waitFor(page, 's.revive && s.revive.ready', 60_000);
  const fell = (await loggedState(page, "s.battle && s.battle.result === 'DEFEAT'"))!;
  expect(fell.battle).toMatchObject({ heroHp: 0, asked: 1, phase: 'DEFEAT' });
  // It ended on the hero's own action: the foe never took a turn.
  const last = (await loggedState(page, 's.battle', 'last'))!;
  expect(last.battle!.foeAnims).not.toContain('attack');
});

test('armor is worn down first, and the Sword goes past it', async ({ page }) => {
  await page.goto(`/?scene=battle&encounter=gen-011&seed=5&${ARMED}`);
  await closeCard(page, 'Tough Armor!');
  let b = await battle(page);
  const { foeArmor, foeHp } = b;
  expect(foeArmor).toBeGreaterThan(0);
  await snap(page, test.info().outputPath('armor.png'));

  await playTurn(page, 'attack', false);
  await heroTurn(page);
  b = await battle(page);
  expect(b.foeArmor).toBeLessThan(foeArmor);
  expect(b.foeHp).toBe(foeHp);
  const left = b.foeArmor;
  await snap(page, test.info().outputPath('armor-worn.png'));

  await playTurn(page, 'sword', false);
  await heroTurn(page);
  b = await battle(page);
  expect(b.foeArmor).toBe(left);
  expect(b.foeHp).toBeLessThan(foeHp);
  await snap(page, test.info().outputPath('armor-past.png'));
});
