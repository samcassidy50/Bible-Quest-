import { expect, test } from '@playwright/test';
import { HERO_CLIP_NAMES } from '../../src/core/anim/heroClips';
import {
  battle,
  heroTurn,
  loggedState,
  logStates,
  snap,
  state,
  tap,
  waitFor,
  answer,
} from './helpers';

test.describe.configure({ timeout: 90_000 });

test('animation viewer renders every hero clip as a contact sheet', async ({ page }) => {
  for (const clip of HERO_CLIP_NAMES) {
    await page.goto(`/?scene=rig&clip=${clip}`);
    await waitFor(page, "s.scene === 'rig'");
    await snap(page, test.info().outputPath(`${clip}.png`));
  }
});

test('animation viewer plays a clip when tapped', async ({ page }) => {
  await page.goto('/?scene=rig');
  await waitFor(page, "s.scene === 'rig' && !!s.targets['clip:slash']");
  await tap(page, 'clip:slash');
  await page.waitForTimeout(250);
  await snap(page, test.info().outputPath('viewer.png'));
  expect((await state(page)).scene).toBe('rig');
});

test('a wrong answer jabs softly and the hero flinches; a right one lights the sword, swings and clangs', async ({
  page,
}) => {
  await page.goto('/?scene=battle&encounter=gen-001&seed=3&specials=&fast=1');
  await heroTurn(page);
  // Wrong first: a right answer fells the first foe outright, so it never strikes back.
  await tap(page, 'action:attack');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  let q = (await battle(page)).question!;
  await answer(page, (q.answerIndex + 1) % q.choices);
  await waitFor(page, '!!s.targets["continue"]');
  expect((await state(page)).heroBladeGlow).toBe(false);
  expect((await state(page)).heroBladeSparks).toBe(0);
  await tap(page, 'continue');
  await heroTurn(page);
  let anims = (await battle(page)).heroAnims;
  expect(anims).toContain('jab');
  expect(anims).not.toContain('slash');
  expect(anims).toContain('hurt');
  let sounds = (await state(page)).sounds;
  for (const cue of ['wave', 'uiTap', 'wrong', 'swingLight', 'jab', 'foeAttack', 'hurt']) {
    expect(sounds, cue).toContain(cue);
  }

  // Right: the sword glows until the blow lands, leaving sparks.
  await tap(page, 'action:attack');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  q = (await battle(page)).question!;
  await answer(page, q.answerIndex);
  await waitFor(page, 's.heroBladeGlow && s.heroBladeSparks > 0');
  await snap(page, test.info().outputPath('glowing-sword.png'));
  await heroTurn(page);
  const s = await state(page);
  expect(s.heroBladeGlow).toBe(false);
  expect(s.heroBladeSparks).toBeGreaterThan(0);
  anims = (await battle(page)).heroAnims;
  expect(anims).toContain('slash');
  sounds = s.sounds;
  for (const cue of ['poweredUp', 'swing', 'swordHit', 'explosion']) {
    expect(sounds, cue).toContain(cue);
  }
  expect(sounds.indexOf('swing')).toBeLessThan(sounds.indexOf('swordHit'));
  // The sword blow, and only it, set off an explosion (the wrong-answer jab did not).
  expect(s.hitExplosions).toBe(1);
});

test('powered Sword special slams, the hero celebrates a win and falls on a loss, each with its cues', async ({
  page,
}) => {
  // Two whole battles and the revive prayer, each waited on for up to a minute.
  test.setTimeout(180_000);
  // In fast mode the prayer and the rising pass in moments: log every state and check afterwards.
  await logStates(page);
  await page.goto(
    '/?scene=battle&encounter=gen-001&seed=1&autoAnswer=correct&fast=1&specials=sword&energy=10',
  );
  await waitFor(page, "s.battle && s.battle.result === 'VICTORY' && !!s.targets.primary", 60_000);
  const anims = (await battle(page)).heroAnims;
  expect(anims).toContain('slashPowered');
  // The win is celebrated, then the blessing is cast; the hero ends back at idle.
  expect(anims).toContain('victory');
  expect(anims.indexOf('victory')).toBeGreaterThan(anims.indexOf('slashPowered'));
  let sounds = (await state(page)).sounds;
  expect(sounds).toContain('slam');
  expect(sounds).toContain('foeDefeat');
  // The victory cue follows the last foe's fall (a first win's blessing card may chime after it).
  expect(sounds.slice(sounds.lastIndexOf('foeDefeat'))).toContain('victory');
  await snap(page, test.info().outputPath('victory.png'));

  await page.goto('/?scene=battle&encounter=gen-001&seed=1&autoAnswer=wrong&fast=1&specials=');
  await waitFor(page, 's.revive && s.revive.ready', 60_000);
  await snap(page, test.info().outputPath('defeat.png'));
  await waitFor(page, "s.scene === 'map' && s.revive === null", 60_000);
  const praying = (await loggedState(page, 's.revive && s.revive.ready'))!;
  expect(praying.battle!.heroAnims.at(-1)).toBe('die');
  // The hero prays: each phrase chimes, then the hero is healed.
  const rose = (await loggedState(page, 's.revive && s.revive.revived && !!s.battle', 'last'))!;
  sounds = rose.sounds;
  const fell = sounds.lastIndexOf('defeat');
  expect(fell).toBeGreaterThan(-1);
  expect(sounds.slice(fell).filter((c) => c === 'calm')).toHaveLength(5);
  expect(sounds[sounds.length - 1]).toBe('heal');
});
