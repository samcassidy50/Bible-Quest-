import { expect, test, type Page } from '@playwright/test';
import {
  answer,
  battle,
  heroTurn,
  returningSave,
  seedSave,
  snap,
  state,
  tap,
  waitFor,
} from './helpers';

test.describe.configure({ timeout: 90_000 });

/** One Attack answered wrong, so the foe stands and strikes back; returns once the ring is up. */
async function drawAttack(page: Page): Promise<void> {
  await heroTurn(page);
  await tap(page, 'action:attack');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  const q = (await battle(page)).question!;
  await answer(page, (q.answerIndex + 1) % q.choices);
  await waitFor(page, '!!s.targets["continue"]');
  await tap(page, 'continue');
  await waitFor(page, 's.battle.blockRing && !!s.targets["block"]');
}

test('easy blocking: a tap while the ring is up softens the blow, and the hint goes', async ({
  page,
}) => {
  await seedSave(page, returningSave({}, { easyBlock: true }));
  await page.goto('/?scene=battle&seed=2&specials=&narration=off');
  await drawAttack(page);
  expect((await state(page)).save!.blockLearned).toBe(false);
  await tap(page, 'block');
  await waitFor(page, 's.battle.guards.length === 1');
  await snap(page, test.info().outputPath('blocked.png'));
  const b = await battle(page);
  expect(['good', 'perfect']).toContain(b.guards[0]);
  expect(b.heroHp).toBeLessThan(b.heroMaxHp);
  expect(b.blockRing).toBe(false);
  expect(b.heroAnims).toContain('block');
  expect((await state(page)).save!.blockLearned).toBe(true);
  expect((await state(page)).sounds).toContain('block');
  await heroTurn(page); // the fight goes on
});

test('no tap takes the full blow, and one tap too soon uses up the try', async ({ page }) => {
  await page.goto('/?scene=battle&seed=2&specials=&narration=off');
  await drawAttack(page);
  await snap(page, test.info().outputPath('ring.png'));
  await waitFor(page, 's.battle.guards.length === 1');
  expect((await battle(page)).guards).toEqual(['none']);
  expect((await battle(page)).heroAnims).toContain('hurt');

  await drawAttack(page);
  await tap(page, 'block'); // right as the ring appears, over a second early
  await waitFor(page, 's.battle.guards.length === 2');
  expect((await battle(page)).guards[1]).toBe('none');
});

test('leaving the prompt open pauses the ring, and its buttons are not a block', async ({
  page,
}) => {
  await seedSave(page, returningSave({}, { easyBlock: true }));
  await page.goto('/?scene=battle&seed=2&specials=&narration=off');
  await drawAttack(page);
  await tap(page, 'leave');
  await waitFor(page, '!!s.targets["leave-stay"]');
  await page.waitForTimeout(2_500); // longer than the whole ring
  expect((await battle(page)).blockRing).toBe(true);
  await tap(page, 'leave-stay');
  await waitFor(page, 's.battle.guards.length === 1');
  expect((await battle(page)).guards).toEqual(['none']);
});

test('a Shield block needs no tap, so no ring shows', async ({ page }) => {
  await page.goto(
    '/?scene=battle&seed=2&specials=shield&energy=4&fast=1&narration=off&autoBlock=perfect',
  );
  await heroTurn(page);
  await tap(page, 'action:shield');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  await answer(page, (await battle(page)).question!.answerIndex);
  await waitFor(page, 's.battle.question === null');
  await heroTurn(page);
  const b = await battle(page);
  expect(b.blocks).toBe(1);
  expect(b.guards).toEqual([]);
  expect(b.heroHp).toBe(b.heroMaxHp);
});

test('the Easy blocking setting toggles and is saved', async ({ page }) => {
  await page.goto('/?scene=settings');
  await waitFor(page, "!!s.targets['setting:easyBlock']");
  await tap(page, 'setting:easyBlock');
  await waitFor(page, 's.save.settings.easyBlock === true');
  await snap(page, test.info().outputPath('settings.png'));
});

// One passage per kind of attack: a walk-up hit, a beam, a horn charge, and heavy attacks up close
// and from afar.
for (const [kind, encounter, specials] of [
  ['beam', 'gen-006', ''],
  ['horn charge', 'gen-031', ''],
  ['heavy blast', 'gen-002', 'shield'],
] as const)
  test(`the ring also meets a ${kind}`, async ({ page }) => {
    await page.goto(
      `/?scene=battle&encounter=${encounter}&seed=3&specials=${specials}&hp=900&fast=1&narration=off&autoAnswer=correct&autoCollect=1&autoBlock=perfect`,
    );
    await waitFor(page, "s.battle?.result === 'VICTORY'", 60_000);
    const { guards, heroAnims } = await battle(page);
    expect(guards.length).toBeGreaterThan(0);
    expect(new Set(guards)).toEqual(new Set(['perfect']));
    expect(heroAnims).toContain('block');
  });
