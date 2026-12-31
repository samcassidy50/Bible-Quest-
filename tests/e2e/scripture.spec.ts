import { expect, test } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { ScriptureTestState } from '../../src/services/testHooks';
import { ENCOUNTERS } from './content';
import {
  battle,
  heroTurn,
  loggedState,
  logStates,
  playTurn,
  returningSave,
  seedSave,
  snap,
  state,
  tap,
  tapIfPresent,
  waitFor,
} from './helpers';

test.describe.configure({ timeout: 90_000 });

const scripture = async (page: Parameters<typeof state>[0]) =>
  (await state(page)).scripture as ScriptureTestState;

test('tapping an energy orb during the reading carries energy into the fight', async ({
  browser,
}, info) => {
  // Real-time reading plus a fight; software rendering in the slower browser profile needs headroom.
  test.setTimeout(150_000);
  // Tapping a moving orb needs the page to answer quickly. At the Android profile's 2.6x pixel
  // density, software rendering alongside other workers can take seconds per tap, by which time the
  // orb has risen out of reach, so this test renders at 1x (same layout, same touch input).
  const context = await browser.newContext({ ...info.project.use, deviceScaleFactor: 1 });
  const page = await context.newPage();
  await page.goto('/?scene=scripture&seed=1&narration=off');
  await waitFor(page, "s.scene === 'scripture' && !!s.scripture");
  const s0 = await scripture(page);
  expect(s0.canSkip).toBe(false); // first time hearing this verse
  expect(s0.orbs.map((o) => o.id)).toEqual(['orb-0', 'orb-1']); // the first reading's two orbs
  expect(s0.energy).toBe(0);

  // Like a real player: tap an orb as it drifts up. If the busy test machine misses every orb,
  // press Replay (missed orbs come back) and try again. The orb keeps rising while a tap is on its
  // way, so tap straight from the state just read (canvas measured once, screenshot afterwards).
  const box = (await page.locator('#game canvas').boundingBox())!;
  for (let reading = 0; reading < 3; reading++) {
    await waitFor(
      page,
      "s.scripture && (s.scripture.energy > 0 || s.scripture.finishing || Object.keys(s.targets).some((k) => k.startsWith('orb:')))",
      45_000,
    );
    while (true) {
      const st = await state(page);
      const s = st.scripture;
      if (!s || s.energy > 0 || s.finishing) break;
      const key = Object.keys(st.targets).find((k) => k.startsWith('orb:'));
      if (!key) break;
      const t = st.targets[key]!;
      await page.touchscreen.tap(
        box.x + (t.x * box.width) / st.gameWidth,
        box.y + (t.y * box.height) / st.gameHeight,
      );
      if (reading === 0) await snap(page, test.info().outputPath('reading-orb.png'));
      await page.waitForTimeout(150);
    }
    const s = (await state(page)).scripture;
    if (!s || s.energy > 0 || s.finishing) break;
    await tapIfPresent(page, 'replay');
  }
  await waitFor(page, 's.scene === "battle" || (s.scripture && s.scripture.energy > 0)', 45_000);

  await waitFor(page, "s.scene === 'battle' && !!s.battle", 60_000);
  await heroTurn(page);
  expect((await battle(page)).energy).toBeGreaterThan(0);
  await context.close();
});

test('the reading uses the recorded voice for every verse, timed by the clips', async ({
  page,
}) => {
  // gen-002's first reading. Narration on (no narration=off or fast=1), so the recorded clips play.
  await page.goto('/?scene=scripture&encounter=gen-002&seed=1');
  await waitFor(page, "s.scripture && s.scripture.encounter === 'gen-002'");
  const s0 = await scripture(page);
  const verses = ENCOUNTERS.find((e) => e.id === 'gen-002')!.sections[0]!.verses;
  expect(s0.recordedRefs).toEqual(verses.map((v) => v.ref));
  // The reading lasts as long as its clips, at normal speed (lengths from the narration manifest).
  const clips = JSON.parse(
    readFileSync(join(import.meta.dirname, '../../src/assets/narration/manifest.json'), 'utf8'),
  ) as Record<string, { ms: number }>;
  const clipMs = verses.reduce((sum, v) => sum + clips[`GEN ${v.ref}`]!.ms, 0);
  expect(Math.abs(s0.durationMs - clipMs)).toBeLessThan(50);

  // With narration off, nothing plays and the reading falls back to the estimated pace.
  await page.goto('/?scene=scripture&encounter=gen-002&seed=1&narration=off');
  await waitFor(page, "s.scripture && s.scripture.encounter === 'gen-002'");
  expect((await scripture(page)).recordedRefs).toEqual([]);
});

test('every verse of the passage is read before the battle starts', async ({ page }) => {
  // The first reading of gen-007: Genesis 2:8–9.
  await logStates(page);
  await page.goto('/?scene=scripture&encounter=gen-007&seed=1&fast=1');
  await waitFor(page, "s.scripture && s.scripture.encounter === 'gen-007'");
  const s0 = await scripture(page);
  expect(s0.verseRefs).toEqual(['2:8', '2:9']);
  expect(s0.spokenRefs.length).toBeLessThan(2);
  // The first word starts in the middle of the screen, where the spoken word stays.
  // Read from the log: by the time the page is asked, the text may have moved on.
  const first = (await loggedState(page, "s.scripture && s.scripture.encounter === 'gen-007'"))!;
  expect(Math.abs(first.scripture!.tickerX - first.gameWidth / 2)).toBeLessThan(60);

  // The moment the hero heads into the fight, the whole passage has been read, in order.
  await waitFor(page, 's.scripture && s.scripture.finishing', 60_000);
  const s = await scripture(page);
  expect(s.narrationDone).toBe(true);
  expect(s.spokenRefs).toEqual(s.verseRefs);
  // The last word ends in the middle: no leftover text has to rush across after the voice stops.
  expect(Math.abs(s.tickerX + s.tickerWidth - (await state(page)).gameWidth / 2)).toBeLessThan(5);
  await waitFor(page, "s.scene === 'battle' && !!s.battle");
});

test('missing every orb means no energy in the fight', async ({ page }) => {
  await page.goto('/?scene=scripture&seed=1&fast=1');
  await waitFor(page, "s.scripture && s.scripture.orbs.every((o) => o.status === 'missed')");
  await waitFor(page, "s.scene === 'battle' && !!s.battle");
  await heroTurn(page);
  expect((await battle(page)).energy).toBe(0);
});

test('auto-collect setting collects every orb without a tap; orbs sparkle and chime', async ({
  page,
}) => {
  await page.goto('/?scene=scripture&seed=1&fast=1&autoCollect=1');
  await waitFor(page, "s.scene === 'battle' && !!s.battle");
  const sounds = (await state(page)).sounds;
  expect(sounds).toContain('orbSpawn');
  expect(sounds).toContain('orbCollect');
  await heroTurn(page);
  // Every orb of gen-001's first reading.
  const orbs = ENCOUNTERS.find((e) => e.id === 'gen-001')!.sections[0]!.orbs.length;
  expect((await battle(page)).energy).toBe(orbs);
});

test('Replay restarts the reading and brings back a missed orb', async ({ page }) => {
  await page.goto('/?scene=scripture&seed=1&narration=off');
  await waitFor(page, 's.scripture && s.scripture.elapsedMs > 1500');
  await tap(page, 'replay');
  await waitFor(page, 's.scripture.readings === 2');
  const s = await scripture(page);
  expect(s.elapsedMs).toBeLessThan(1500);
  expect(s.orbs[0]!.status).toBe('pending');
});

test('Full text panel opens and closes without stopping the reading', async ({ page }) => {
  await page.goto('/?scene=scripture&seed=1&narration=off&freeze=1');
  await waitFor(page, 's.scripture && !!s.targets.fulltext');
  await tap(page, 'fulltext');
  await waitFor(page, 's.scripture.fullTextOpen');
  const before = (await scripture(page)).elapsedMs;
  // The scene publishes its progress every 200 ms of reading, however long the frames take.
  await waitFor(page, `s.scripture.fullTextOpen && s.scripture.elapsedMs > ${before}`);
  await snap(page, test.info().outputPath('full-text.png'));
  await tap(page, 'fulltext');
  await waitFor(page, '!s.scripture.fullTextOpen');
});

test('a long section scrolls inside the Full text panel instead of running off the screen', async ({
  page,
}) => {
  // Genesis 47:1-6: six long verses, taller than the room above the banner.
  await page.goto('/?scene=scripture&encounter=gen-156&seed=1&narration=off&freeze=1');
  await waitFor(page, 's.scripture && !!s.targets.fulltext');
  await tap(page, 'fulltext');
  await waitFor(page, 's.scripture.fullTextOpen && s.scripture.fullTextScrollable');
  const box = (await page.locator('#game canvas').boundingBox())!;
  const s = await state(page);
  const at = (x: number, y: number) => ({
    x: box.x + (x * box.width) / s.gameWidth,
    y: box.y + (y * box.height) / s.gameHeight,
  });
  const from = at(s.gameWidth / 2, s.gameHeight * 0.55);
  const to = at(s.gameWidth / 2, s.gameHeight * 0.25);
  await page.mouse.move(from.x, from.y);
  await page.mouse.down();
  await page.mouse.move(to.x, to.y, { steps: 8 });
  await page.mouse.up();
  await waitFor(page, 's.scripture.fullTextScrolled > 0');
  await snap(page, test.info().outputPath('full-text-scrolled.png'));
});

test('Skip appears once the passage has been heard, and forfeits orbs', async ({ page }) => {
  // The first full reading marks a passage as heard (scripture.spec's other tests read it).
  await seedSave(page, returningSave({ heard: ['gen-001'] }));
  await page.goto('/?scene=scripture&encounter=gen-001&seed=1&fast=1');
  await waitFor(
    page,
    "s.scene === 'scripture' && s.scripture && s.scripture.canSkip && !!s.targets.skip",
  );
  await tap(page, 'skip');
  await waitFor(page, "s.scene === 'battle' && !!s.battle");
  await heroTurn(page);
  expect((await battle(page)).energy).toBe(0); // skipped orbs are forfeited
});

test('reading and fighting take turns, and each fight only asks about what has been read', async ({
  page,
}) => {
  test.setTimeout(150_000);
  const e = ENCOUNTERS.find((x) => x.id === 'gen-002')!;
  const sectionOf = new Map(e.questions.map((q) => [q.id, q.section]));
  await page.goto('/?scene=scripture&encounter=gen-002&seed=1&fast=1&narration=off');
  for (let i = 0; i < e.sections.length; i++) {
    await waitFor(page, `s.scene === 'scripture' && s.scripture.section === ${i}`, 60_000);
    const sc = await scripture(page);
    expect(sc.sectionCount).toBe(3);
    expect(sc.verseRefs).toEqual(e.sections[i]!.verses.map((v) => v.ref));
    if (i === 1) await snap(page, test.info().outputPath('second-reading.png'));
    await waitFor(page, `s.scene === 'battle' && s.battle && s.battle.wave === ${i}`, 60_000);
    expect((await battle(page)).foeId).toBe(e.waves[i]!.id);
    // Win this fight, checking every question belongs to a section already read.
    // The fight is over once the next reading starts (no battle state) or the passage is won.
    for (;;) {
      const s = await state(page);
      if (s.scene !== 'battle' || !s.battle || s.battle.result || s.battle.wave !== i) break;
      await playTurn(page, 'attack', true);
      const asked = (await state(page)).save!.asked.at(-1)!;
      expect(sectionOf.get(asked), asked).toBeLessThanOrEqual(i + 1);
    }
  }
  await waitFor(page, "s.battle && s.battle.result === 'VICTORY'", 60_000);
});
