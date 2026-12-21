import { expect, test } from '@playwright/test';
import { snap, state, waitFor } from './helpers';

/** AI-drafted foes: the body-plan rig (scripts/art/foe_rig/) and the painted-then-SDXL ones (gen-137's empty basket). */
test.describe.configure({ timeout: 90_000 });

test('the foe gallery tags an AI-drafted foe DRAFT', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/?scene=foes&encounter=gen-137&freeze=1');
  await waitFor(page, "s.scene === 'foes' && s.foeGallery && s.foeGallery.encounter === 'gen-137'");
  const gallery = (await state(page)).foeGallery!;
  expect(gallery.foes).toContain('empty-basket');
  expect(gallery.drafts).toEqual(['empty-basket']);
  expect(gallery.bakeoff).toBeNull();
  await snap(page, test.info().outputPath('draft-foe-gen-137.png'));
  expect(errors).toEqual([]);
});

test('bake-off mode shows each rig foe once per finisher', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/?scene=foes&bakeoff=1&encounter=gen-133&freeze=1');
  await waitFor(page, "s.scene === 'foes' && s.foeGallery && s.foeGallery.bakeoff");
  const gallery = (await state(page)).foeGallery!;
  expect(gallery.encounter).toBe('gen-133');
  expect(gallery.bakeoff![0]).toMatch(/^famine-cow@(parts|frames)$/);
  expect(new Set(gallery.bakeoff).size).toBe(gallery.bakeoff!.length);
  await snap(page, test.info().outputPath('rig-foe-bakeoff.png'));
  expect(errors).toEqual([]);
});

test('a drafted foe attacks with its body plan voice', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-137&seed=1&autoAnswer=wrong&fast=1&narration=off');
  await waitFor(page, "s.sounds.includes('foeObject')", 60_000);
  expect((await state(page)).sounds).not.toContain('foeAttack');
});
