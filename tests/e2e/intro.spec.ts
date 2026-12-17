import { expect, test, type Page } from '@playwright/test';
import { loggedState, logStates, snap, state, tap, tapIfPresent, waitFor } from './helpers';

test.describe.configure({ timeout: 120_000 });

/**
 * Plays the guardian angel's intro by tapping, as a player would: the angel's lines, the orbs,
 * one wrong then the right answer, and each phrase of the prayer. Screenshots each line.
 */
async function playIntro(page: Page, shots: boolean): Promise<Set<string>> {
  // The page only keeps its last 40 cues, and the intro plays more than that: gather them as we go.
  const heard = new Set<string>();
  let wrongTried = false;
  let orbShot = false;
  let prayerShot = false;
  for (let guard = 0; guard < 2000; guard++) {
    const s = await state(page);
    for (const cue of s.sounds) heard.add(cue);
    if (s.scene !== 'intro' || !s.intro || s.intro.done) return heard;
    const i = s.intro;
    if (s.revive?.ready && s.targets['pray']) {
      const prayed = s.revive.prayed;
      if (shots && !prayerShot && prayed === 2) {
        await snap(page, test.info().outputPath('prayer.png'));
        prayerShot = true;
      }
      await tap(page, 'pray');
      await waitFor(page, `!s.revive || s.revive.prayed > ${prayed}`);
    } else if (i.waiting === 'tap' && s.targets['next']) {
      if (shots)
        await snap(page, test.info().outputPath(`step-${String(i.step).padStart(2, '0')}.png`));
      await tap(page, 'next');
      await waitFor(page, `!s.intro || s.intro.step !== ${i.step} || s.intro.waiting !== 'tap'`);
    } else if (i.waiting === 'orbs') {
      if (shots && !orbShot && s.targets['orb']) {
        await snap(page, test.info().outputPath('orb.png'));
        orbShot = true;
      }
      await tapIfPresent(page, 'orb');
      await page.waitForTimeout(60);
    } else if (i.waiting === 'question' && s.targets['answer:1']) {
      if (!wrongTried) {
        if (shots) await snap(page, test.info().outputPath(`step-${i.step}-question.png`));
        await tap(page, 'answer:0');
        await waitFor(page, `s.intro.line && s.intro.line.startsWith('Remember')`);
        if (shots) await snap(page, test.info().outputPath(`step-${i.step}-hint.png`));
        wrongTried = true;
      } else {
        await tap(page, 'answer:1');
        await waitFor(page, `!s.intro || s.intro.waiting !== 'question'`);
      }
    } else {
      await page.waitForTimeout(80);
    }
  }
  throw new Error('intro did not finish');
}

test('the angel intro plays through: orbs, a question and the prayer, then the map', async ({
  page,
}) => {
  // Log every state: the hero rises and the prayer ends in moments.
  await logStates(page);
  await page.goto('/?scene=intro&narration=off&fast=1&seed=1');
  await waitFor(page, "s.scene === 'intro' && !!s.intro");
  const heard = await playIntro(page, true);
  await waitFor(page, "s.scene === 'map'");
  const s = await state(page);
  expect(s.save?.introSeen).toBe(true);
  for (const cue of ['orbCollect', 'wrong', 'foeDefeat']) expect(heard, cue).toContain(cue);
  // The hero rises without the battle's "Full of life again!" words.
  expect(await loggedState(page, 's.revive && s.revive.revived')).toBeDefined();
  expect(await loggedState(page, 's.revive && s.revive.cheered')).toBeUndefined();
});

test('a new player meets the angel after choosing and naming a hero, and plays on to the map', async ({
  page,
}) => {
  await page.goto('/?narration=off&fast=1');
  await page.evaluate(() => localStorage.clear());
  await page.goto('/?narration=off&fast=1');
  await waitFor(page, "s.scene === 'title'");
  await page.locator('#game canvas').tap();
  await waitFor(page, "s.scene === 'heroSelect' && !!s.targets['hero:girl']");
  await tap(page, 'hero:girl');
  // Then names her (tests/e2e/heroName.spec.ts covers typing); Skip goes straight on.
  await waitFor(page, "s.scene === 'heroName' && !!s.targets.skip");
  await tap(page, 'skip');
  await waitFor(page, "s.scene === 'intro' && !!s.intro");
  await playIntro(page, false);
  await waitFor(page, "s.scene === 'map'");
  expect((await state(page)).save?.introSeen).toBe(true);

  // Next time the title goes straight to the map.
  await page.goto('/?narration=off&fast=1');
  await waitFor(page, "s.scene === 'title'");
  await page.locator('#game canvas').tap();
  await waitFor(page, "s.scene === 'map'");
});

test('Settings plays the intro again and returns to Settings', async ({ page }) => {
  await page.goto('/?scene=settings&narration=off&fast=1');
  await waitFor(page, "s.scene === 'settings' && !!s.targets['intro']");
  await tap(page, 'intro');
  await waitFor(page, "s.scene === 'intro' && s.intro && s.intro.waiting === 'tap'");
  await playIntro(page, false);
  await waitFor(page, "s.scene === 'settings'");
});

test('auto-answer plays the whole intro by itself', async ({ page }) => {
  await page.goto('/?scene=intro&narration=off&fast=1&autoAnswer=wrong&autoCollect=1');
  await waitFor(page, "s.scene === 'map'", 60_000);
  expect((await state(page)).save?.introSeen).toBe(true);
});
