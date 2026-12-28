import { expect, test } from '@playwright/test';
import { battle, closeCard, heroTurn, playTurn, snap, state, tap, waitFor } from './helpers';

// The Shepherd's Sling (docs/DESIGN.md §2.6). gen-168 opens with a thunder cloud, which charges.
test.describe.configure({ timeout: 90_000 });

const GEAR = 'specials=sword,shield,breastplate,sandals,sling&energy=10&narration=off';

test('a stone breaks a charge, the foe misses its turn, then the Sling must wait', async ({
  page,
}) => {
  await page.goto(`/?scene=battle&encounter=gen-168&seed=5&fast=1&freeze=1&${GEAR}`);
  await closeCard(page, 'Big Strike!');
  expect((await battle(page)).available).toEqual(['attack', 'sword', 'shield', 'sling']);
  await snap(page, test.info().outputPath('five-buttons.png'));

  await playTurn(page, 'attack', false);
  await waitFor(page, "!s.busy && s.battle.nextMove === 'strike'");
  await snap(page, test.info().outputPath('charged.png'));

  await playTurn(page, 'sling');
  await waitFor(page, "!s.busy && s.battle.stun === 'guarded'");
  const b = await battle(page);
  expect(b.heroHp).toBe(b.heroMaxHp); // the strike never came
  expect(b.nextMove).toBe('charge'); // it has to start again
  expect(b.energy).toBe(8);
  expect(b.heroAnims).toContain('sling');
  expect(b.foeAnims).not.toContain('heavy');
  expect(b.foeAnims.at(-1)).toBe('hurt'); // it flinched in its plain look, its charge gone
  expect(b.available).toEqual(['attack', 'sword', 'shield']);
  expect((await state(page)).sounds).toEqual(
    expect.arrayContaining(['slingWhirl', 'slingHit', 'stunned']),
  );
  await snap(page, test.info().outputPath('after.png'));
});

test('a wrong answer’s stone does not stun', async ({ page }) => {
  await page.goto(`/?scene=battle&encounter=gen-168&seed=5&fast=1&freeze=1&habits=off&${GEAR}`);
  await heroTurn(page);
  const before = await battle(page);
  await playTurn(page, 'sling', false);
  await heroTurn(page);
  const b = await battle(page);
  expect(b.foeHp).toBeLessThan(before.foeHp);
  expect(b.heroHp).toBeLessThan(b.heroMaxHp);
  expect(b).toMatchObject({ stun: 'none', energy: 8 });
  expect(b.available).toContain('sling');
});

test('the angel gives the Sling after Joseph’s Dreams', async ({ page }) => {
  await page.goto(
    '/?scene=battle&encounter=gen-118&seed=2&fast=1&oneShot=1&autoAnswer=correct&narration=off',
  );
  await waitFor(page, "s.battle && s.battle.gift === 'sling'", 60_000);
  await waitFor(page, "!!s.targets['armor-continue']", 30_000);
  await waitFor(page, "s.battle.gift === null && s.battle.result === 'VICTORY'", 30_000);
  expect((await state(page)).save!.completed['gen-118']).toBeTruthy();
});

test('in a pair, only the foe aimed at is stunned, and its badge says so', async ({ page }) => {
  await page.goto(`/?scene=battle&encounter=gen-022&seed=1&fast=1&habits=off&${GEAR}`);
  // The first foe falls to a few right answers; the next wave is a pair.
  for (let i = 0; i < 4 && (await state(page)).battle?.wave !== 1; i++) {
    await playTurn(page, 'attack');
    await waitFor(page, "s.battle && !s.busy && s.battle.phase === 'HERO_CHOOSE'", 40_000);
  }
  expect((await battle(page)).backFoeId).toBe('wave-2b');
  await tap(page, 'foe:back');
  await waitFor(page, "s.battle.target === 'back'");
  await playTurn(page, 'sling');
  // The front foe acts first, so the back one is still waiting to miss its own turn.
  await waitFor(page, "!s.busy && s.battle.backStun === 'stunned'");
  expect(await battle(page)).toMatchObject({ stun: 'none', nextMove: 'hit' });
  expect((await battle(page)).available).not.toContain('sling');
  await snap(page, test.info().outputPath('pair.png'));
  await tap(page, 'next-move-back');
  await closeCard(page, 'Stunned!');
  // The Sling is ready again for the other foe.
  await tap(page, 'foe:front');
  await waitFor(page, "s.battle.target === 'front'");
  expect((await battle(page)).available).toContain('sling');
});
