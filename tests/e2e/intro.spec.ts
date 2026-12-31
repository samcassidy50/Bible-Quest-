import { expect, test, type Page } from '@playwright/test';
import {
  heroTurn,
  loggedState,
  logStates,
  snap,
  state,
  tap,
  tapIfPresent,
  waitFor,
} from './helpers';

test.describe.configure({ timeout: 120_000 });

/**
 * Plays the guardian angel's intro by tapping, as a player would: the angel's lines, the orbs,
 * each phrase of the prayer, and one wrong then the right answer. Screenshots each line.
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
      // In fast mode an orb lives 0.4 s: wait in the page for the next one and tap it right away.
      await waitFor(page, "!s.intro || s.intro.waiting !== 'orbs' || !!s.targets.orb");
      await tapIfPresent(page, 'orb');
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

test('the angel intro plays through: orbs, a fall and the prayer, a question, then the map', async ({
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
  // A foe knocks the hero down; the right answer's ultimate slash defeats the last foe.
  for (const cue of ['orbCollect', 'hurt', 'wrong', 'ultimate', 'slam', 'foeDefeat'])
    expect(heard, cue).toContain(cue);
  // Four foes rise, the hero falls before praying, and only one foe is left for the question.
  expect(await loggedState(page, 's.intro && s.intro.foes === 4')).toBeDefined();
  expect(
    await loggedState(page, "s.intro && s.intro.kind === 'question' && s.intro.foes === 1"),
  ).toBeDefined();
  expect(
    await loggedState(page, "s.intro && s.intro.kind === 'question' && s.intro.foes > 1"),
  ).toBeUndefined();
  // The hero rises without the battle's "Full of life again!" words.
  expect(await loggedState(page, 's.revive && s.revive.revived')).toBeDefined();
  expect(await loggedState(page, 's.revive && s.revive.cheered')).toBeUndefined();
  // While the hero prays, the angel hovers beside the beam of light, not in it.
  const prayer = await loggedState(page, 's.revive && s.revive.ready');
  const angel = prayer!.revive!.angel!;
  expect(angel.left).toBeGreaterThanOrEqual(angel.beamRight);
});

test('a new player chooses a hero, names them, meets the angel and plays on; the hero is saved', async ({
  page,
}) => {
  test.setTimeout(150_000);
  await page.goto('/?narration=off&fast=1');
  await page.evaluate(() => localStorage.clear());
  await page.goto('/?narration=off&fast=1');
  await waitFor(page, "s.scene === 'title'");
  await page.locator('#game canvas').tap();
  await waitFor(page, "s.scene === 'heroSelect' && !!s.targets['hero:girl']");
  expect((await state(page)).targets['back']).toBeUndefined(); // a new player must pick
  await snap(page, test.info().outputPath('hero-select.png'));
  await tap(page, 'hero:girl');
  // Then names her (tests/e2e/heroName.spec.ts covers typing); Skip goes straight on.
  await waitFor(page, "s.scene === 'heroName' && !!s.targets.skip");
  await tap(page, 'skip');
  await waitFor(page, "s.scene === 'intro' && !!s.intro");
  await playIntro(page, false);
  await waitFor(page, "s.scene === 'map'");
  expect((await state(page)).save).toMatchObject({ introSeen: true, settings: { hero: 'girl' } });

  // Next time the title goes straight to the map.
  await page.goto('/?narration=off&fast=1');
  await waitFor(page, "s.scene === 'title'");
  await page.locator('#game canvas').tap();
  await waitFor(page, "s.scene === 'map'");

  // Later screens draw her, and Settings can change it back.
  await page.goto('/?scene=battle&encounter=gen-001&seed=1&fast=1');
  await heroTurn(page);
  expect((await state(page)).heroSkin).toBe('girl');
  await page.goto('/?scene=settings');
  await waitFor(page, "s.scene === 'settings' && !!s.targets.hero");
  await tap(page, 'hero');
  await waitFor(page, "s.scene === 'heroSelect' && !!s.targets['hero:boy'] && !!s.targets.back");
  await tap(page, 'hero:boy');
  await waitFor(page, "s.scene === 'settings' && s.save.settings.hero === 'boy'", 30_000);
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
