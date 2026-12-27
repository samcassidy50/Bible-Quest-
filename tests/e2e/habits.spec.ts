import { expect, test } from '@playwright/test';
import { battle, heroTurn, playTurn, snap, state, tap, waitFor } from './helpers';

// Foe habits (docs/foe-habits-spec.md): gen-008 has storm foes, gen-006 fire foes.
test.describe.configure({ timeout: 90_000 });

const ARMED = 'specials=sword,shield&energy=10&freeze=1&fast=1&narration=off';

/** Waits for a habit card, then closes it. */
async function closeCard(page: Parameters<typeof tap>[0], title: string): Promise<void> {
  await waitFor(page, `s.battle && s.battle.habitCard === '${title}'`);
  await tap(page, 'habit-continue');
  await heroTurn(page);
}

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
