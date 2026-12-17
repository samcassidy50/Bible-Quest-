import { expect, test } from '@playwright/test';
import type { ScriptureTestState } from '../../src/services/testHooks';
import { battle, heroTurn, playTurn, state, waitFor } from './helpers';

test.describe.configure({ timeout: 150_000 });

const scripture = async (page: Parameters<typeof state>[0]) =>
  (await state(page)).scripture as ScriptureTestState;

test('the Sandals double orb energy and the Breastplate adds a heal orb between fights', async ({
  page,
}) => {
  await page.goto(
    '/?scene=scripture&encounter=gen-002&seed=1&fast=1&narration=off&autoCollect=1&specials=breastplate,sandals',
  );

  // The first reading starts at full health, so it has no heal orb; each orb is worth 2 energy.
  await waitFor(page, "s.scene === 'scripture' && s.scripture.section === 0");
  const first = await scripture(page);
  expect(first.orbs.length).toBeGreaterThan(0);
  expect(first.orbs.every((o) => o.id.startsWith('orb-'))).toBe(true);
  const orbs = first.orbs.length;
  await waitFor(page, "s.scene === 'battle' && !!s.battle", 60_000);
  await heroTurn(page);
  expect((await battle(page)).energy).toBe(Math.min(10, 2 * orbs));

  // Win the first fight; the reading that follows has a heal orb, and collecting it heals.
  // The fight is over once the next reading starts (no battle state).
  for (;;) {
    const s = await state(page);
    if (s.scene !== 'battle' || !s.battle || s.battle.wave !== 0) break;
    await playTurn(page, 'attack', true);
  }
  await waitFor(page, "s.scene === 'scripture' && s.scripture.section === 1", 60_000);
  expect((await scripture(page)).orbs.map((o) => o.id)).toContain('heal-0');
  await waitFor(page, 's.scripture && (s.scripture.healed > 0 || s.scripture.finishing)', 60_000);
  expect((await scripture(page)).healed).toBe(0.25);
});
