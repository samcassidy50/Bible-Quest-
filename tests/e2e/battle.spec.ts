import { expect, test } from '@playwright/test';
import { ENCOUNTERS } from './content';
import {
  battle,
  heroTurn,
  loggedState,
  logStates,
  playTurn,
  snap,
  state,
  tap,
  waitFor,
  answer,
} from './helpers';

const ALL = 'sword,shield,breastplate,sandals';

// Whole fights take a while, even with ?fast=1.
test.describe.configure({ timeout: 90_000 });

test('auto-play with correct answers wins every wave', async ({ page }) => {
  await page.goto('/?scene=battle&seed=1&autoAnswer=correct&fast=1');
  await waitFor(page, "s.battle && s.battle.result === 'VICTORY' && !!s.targets.primary", 60_000);
  const b = await battle(page);
  // One wave per section of gen-001, with a reading between them.
  expect(b.waveCount).toBe(ENCOUNTERS.find((e) => e.id === 'gen-001')!.sections.length);
  expect(b.wave).toBe(b.waveCount - 1);
  expect(b.foeHp).toBe(0);
  expect(b.correct).toBe(b.asked);
  await snap(page, test.info().outputPath('victory.png'));
});

test('a fight is over within one passage’s questions, and asked questions are saved', async ({
  page,
}) => {
  await page.goto('/?scene=battle&seed=2&autoAnswer=correct&fast=1');
  await waitFor(page, "s.battle && s.battle.result === 'VICTORY'", 60_000);
  const b = await battle(page);
  const asked = (await state(page)).save!.asked;
  // gen-001 has 6 questions; a perfect fight needs fewer, so none repeats.
  expect(b.asked).toBeLessThanOrEqual(5);
  expect(asked).toHaveLength(b.asked);
  expect(new Set(asked).size).toBe(asked.length);
  expect(asked.every((id) => id.startsWith('gen-001-'))).toBe(true);
});

test('a fallen hero prays in the light, rises at full life and returns to the map', async ({
  page,
}) => {
  // In fast mode the prayer and the rising pass in moments: log every state and check afterwards.
  await logStates(page);
  await page.goto('/?scene=battle&seed=1&autoAnswer=wrong&fast=1&specials=');
  await waitFor(page, 's.revive && s.revive.ready', 60_000);
  await snap(page, test.info().outputPath('prayer.png'));
  await waitFor(page, "s.scene === 'map' && s.revive === null", 60_000);

  const fell = (await loggedState(page, 's.revive && s.revive.ready'))!;
  expect(fell.battle!.result).toBe('DEFEAT');
  expect(fell.battle!.heroHp).toBe(0);
  const rose = (await loggedState(page, 's.revive && s.revive.revived && !!s.battle', 'last'))!;
  expect(rose.battle!.heroHp).toBe(rose.battle!.heroMaxHp);
  expect(rose.battle!.heroAnims.at(-1)).toBe('victory');
  expect(rose.revive!.prayed).toBe(rose.revive!.phrases);
  expect(await loggedState(page, 's.revive && s.revive.cheered')).toBeDefined();
  expect((await state(page)).save!.completed).not.toHaveProperty('gen-001');
});

test('tapping through a fight: question card, specials and the ultimate', async ({ page }) => {
  await page.goto(`/?scene=battle&seed=3&specials=${ALL}&faith=5&energy=10&freeze=1&fast=1`);
  await heroTurn(page);
  let b = await battle(page);
  expect(b.available).toEqual(['attack', 'sword', 'shield', 'ultimate']);
  await snap(page, test.info().outputPath('battle.png'));

  // Ultimate: no question, big hit, Faith resets.
  const foeHp = b.foeHp;
  await playTurn(page, 'ultimate');
  await heroTurn(page);
  b = await battle(page);
  expect(b.faith).toBe(0);
  expect(b.foeHp < foeHp || b.wave > 0).toBe(true);

  // Sword with a correct answer: question card appears first.
  await tap(page, 'action:sword');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  await snap(page, test.info().outputPath('question.png'));
  const q = (await battle(page)).question!;
  await answer(page, q.answerIndex);
  await waitFor(page, 's.battle.question === null');
  await heroTurn(page);
  b = await battle(page);
  expect(b.faith).toBe(1);
  expect(b.energy).toBe(7); // Sword costs 3 energy

  // Shield with a wrong answer: shows the verse and Continue, still adds a block.
  await tap(page, 'action:shield');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  const q2 = (await battle(page)).question!;
  await answer(page, (q2.answerIndex + 1) % q2.choices);
  await waitFor(page, '!!s.targets["continue"]');
  await snap(page, test.info().outputPath('wrong-answer.png'));
  await tap(page, 'continue');
  await heroTurn(page);
  b = await battle(page);
  expect(b.energy).toBe(5); // Shield costs 2, even with a wrong answer
  expect(b.faith).toBe(1); // wrong answers don't drain faith
});

test('read-aloud mode: the question and each tapped answer are read; Confirm answers', async ({
  page,
}) => {
  await page.goto('/?scene=battle&seed=4&specials=sword&energy=10&freeze=1&narration=off');
  await heroTurn(page);
  await tap(page, 'action:sword');
  await waitFor(
    page,
    's.battle.question && !!s.targets["confirm"] && s.battle.spoken.length === 1',
  );
  const q = (await battle(page)).question!;
  expect(q.selected).toBeNull();

  // Tapping an answer selects and reads it but does not answer.
  const wrong = (q.answerIndex + 1) % q.choices;
  await tap(page, `answer:${wrong}`);
  await waitFor(page, `s.battle.question.selected === ${wrong}`);
  await tap(page, `answer:${q.answerIndex}`);
  await waitFor(page, `s.battle.question.selected === ${q.answerIndex}`);
  let b = await battle(page);
  expect(b.spoken).toHaveLength(3);
  expect(b.feedback).toBeNull();
  expect(b.phase).toBe('HERO_QUESTION');
  await snap(page, test.info().outputPath('read-aloud-selected.png'));

  // Confirm locks in the last one tapped.
  await tap(page, 'confirm');
  await waitFor(page, 's.battle.question === null');
  b = await battle(page);
  expect(b.correct).toBe(1);
});

test('one tap on a special opens exactly one question and nothing else happens', async ({
  page,
}) => {
  await page.goto('/?scene=battle&seed=4&specials=sword&energy=10&freeze=1');
  await heroTurn(page);
  const before = await battle(page);
  await tap(page, 'action:sword');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  await page.waitForTimeout(1500); // a stray second event would have answered by now
  const b = await battle(page);
  expect(b.phase).toBe('HERO_QUESTION');
  expect(b.feedback).toBeNull();
  expect(b.asked).toBe(1);
  expect(b.foeHp).toBe(before.foeHp);
  expect(b.faith).toBe(before.faith);
});

test('specials not yet earned are hidden from the action bar', async ({ page }) => {
  await page.goto('/?scene=battle&seed=2&specials=sword&energy=10&freeze=1');
  await heroTurn(page);
  expect((await battle(page)).available).toEqual(['attack', 'sword']);
  const targets = Object.keys((await state(page)).targets);
  expect(targets).toContain('action:sword');
  for (const hidden of ['shield', 'breastplate', 'sandals']) {
    expect(targets).not.toContain(`action:${hidden}`);
  }
  const b = await battle(page);
  expect(b.question).toBeNull();
  expect(b.phase).toBe('HERO_CHOOSE');
});

test('title → choose hero → passage select → chosen passage', async ({ page }) => {
  // autoAnswer and autoCollect play the angel's intro through by themselves (orbs need the
  // second); tests/e2e/intro.spec.ts taps through it.
  await page.goto('/?seed=1&narration=off&unlockAll=1&autoAnswer=correct&autoCollect=1');
  await waitFor(page, "s.ready && s.scene === 'title'");
  const box = (await page.locator('#game canvas').boundingBox())!;
  await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2);
  // A new player picks a hero first.
  await waitFor(page, "s.scene === 'heroSelect' && !!s.targets['hero:boy']");
  await tap(page, 'hero:boy');
  // Then names the hero (Skip here; tests/e2e/heroName.spec.ts covers typing a name).
  await waitFor(page, "s.scene === 'heroName' && !!s.targets.skip");
  await tap(page, 'skip');
  await waitFor(page, "s.scene === 'intro'");
  await waitFor(
    page,
    "s.scene === 'map' && !s.mapRevealing && !!s.targets['stage:gen-027']",
    60_000,
  );
  await snap(page, test.info().outputPath('map.png'));
  await tap(page, 'stage:gen-027'); // ?unlockAll centres the map on the end of the Noah path
  await waitFor(page, '!!s.targets.begin');
  await tap(page, 'begin');
  await waitFor(page, "s.scene === 'scripture' && !!s.scripture");
  expect((await state(page)).scripture!.encounter).toBe('gen-027');
  const first = ENCOUNTERS.find((e) => e.id === 'gen-027')!.sections[0]!;
  expect((await state(page)).scripture!.orbs).toHaveLength(first.orbs.length);
});

test('victory → Next passage goes to the next reading', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-001&seed=1&autoAnswer=correct&fast=1');
  // A first win shows its blessing card over the victory card: tap once that is done.
  await waitFor(page, 's.battle && s.battle.winSettled && !!s.targets.primary', 60_000);
  await tap(page, 'primary');
  await waitFor(page, "s.scene === 'scripture' && !!s.scripture");
  expect((await state(page)).scripture!.encounter).toBe('gen-002');
});

test('a first win leaves a glowing stone; tapping it shows the blessing, then the victory card', async ({
  page,
}) => {
  // Real time, not ?fast=1: under autoAnswer the stone picks itself up 2.5 s after its hint, and
  // the 10× clock would leave too short a window to tap it. Tap it as soon as it is down.
  await logStates(page);
  await page.goto(
    '/?scene=battle&encounter=gen-001&seed=1&autoAnswer=correct&oneShot=1&narration=off',
  );
  // The stone lies where the last foe fell; no victory card yet.
  await waitFor(page, 's.battle && s.battle.stone && !!s.targets["blessing-stone"]', 60_000);
  const b = await battle(page);
  expect(b.stone!.rune).toBe('might');
  expect(b.result).toBe('VICTORY');
  expect((await state(page)).targets.primary).toBeUndefined();
  await tap(page, 'blessing-stone');
  await waitFor(page, "s.battle.stone === null && s.battle.blessing === 'might'");
  await snap(page, test.info().outputPath('blessing-card-from-stone.png'));
  // The card has no button: it closes by itself after 5 seconds, then the victory card shows.
  expect((await state(page)).targets.primary).toBeUndefined();
  await waitFor(page, 's.battle.winSettled && !!s.targets.primary');
  expect((await state(page)).sounds).toEqual(expect.arrayContaining(['orbCollect', 'victory']));
  // Tapped straight away, so no hint arrow was needed.
  expect(
    await loggedState(page, 's.battle && s.battle.stone && s.battle.stone.hint'),
  ).toBeUndefined();
});

test('left untapped, the stone shows a hint arrow, then (autoplay) picks itself up', async ({
  page,
}) => {
  await logStates(page);
  await page.goto('/?scene=battle&encounter=gen-001&seed=1&autoAnswer=correct&fast=1');
  await waitFor(page, 's.battle && s.battle.winSettled && !!s.targets.primary', 60_000);
  expect(await loggedState(page, 's.battle && s.battle.stone && s.battle.stone.hint')).toBeTruthy();
  // The blessing card came after the stone, and the victory card after both.
  expect(await loggedState(page, "s.battle && s.battle.blessing === 'might'")).toBeTruthy();
  expect(
    await loggedState(page, 's.battle && s.battle.blessing && !!s.targets.primary'),
  ).toBeUndefined();
});

test('a replayed passage drops no stone: the victory card comes straight up', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-001&seed=1&autoAnswer=correct&fast=1');
  await waitFor(page, 's.battle && s.battle.winSettled', 60_000);
  await logStates(page);
  await page.goto('/?scene=battle&encounter=gen-001&seed=1&autoAnswer=correct&fast=1');
  await waitFor(page, 's.battle && s.battle.winSettled && !!s.targets.primary', 60_000);
  expect(await loggedState(page, 's.battle && !!s.battle.stone')).toBeUndefined();
});

test('answer choices are shuffled, not always first', async ({ page }) => {
  const positions = new Set<number>();
  for (const seed of [1, 2, 3, 4, 5]) {
    await page.goto(`/?scene=battle&encounter=gen-004&seed=${seed}&freeze=1&fast=1`);
    await heroTurn(page);
    await tap(page, 'action:attack');
    await waitFor(page, 's.battle.question && s.targets["answer:0"]');
    const q = (await battle(page)).question!;
    if (q.choices === 4) positions.add(q.answerIndex);
  }
  expect(positions.size).toBeGreaterThan(1);
});

test('sprite foes play their attack, hurt and death frames', async ({ page }) => {
  test.setTimeout(120_000); // two auto-played fights, with foes walking up to attack
  const foes = [
    ['gen-006', 'flame-wisp'],
    ['gen-011', 'leaf-wisp'],
    ['gen-031', 'fire-spirit'],
  ] as const;
  for (const [encounter, sprite] of foes) {
    await page.goto(`/?scene=battle&encounter=${encounter}&seed=1&specials=&freeze=1`);
    await heroTurn(page);
    expect((await battle(page)).foeSprite).toBe(sprite);
    await snap(page, test.info().outputPath(`${sprite}.png`));
  }

  await page.goto('/?scene=battle&encounter=gen-001&seed=1&autoAnswer=correct&fast=1');
  await waitFor(page, "s.battle && s.battle.foeSprite === 'shade-wisp'");
  // Between fights the next section is read and there is no battle state.
  await waitFor(
    page,
    "s.battle && s.battle.foeAnims.includes('hurt') && s.battle.foeAnims.includes('attack')",
  );
  // Foes walk up to the hero, attack there, then walk back to their spot.
  await waitFor(page, "s.battle && s.battle.foeAnims.join(' ').includes('move attack move')");
  await waitFor(page, "s.battle && s.battle.result === 'VICTORY' && !!s.targets.primary", 60_000);
  expect((await battle(page)).foeAnims).toContain('death');
});

test('painted foes open the serpent, storm and flood passages', async ({ page }) => {
  const foes = [
    ['gen-009', 'hissling'],
    ['gen-019', 'fire-spirit'],
    ['gen-024', 'squall'],
    ['gen-021', 'squall'],
    ['gen-022', 'wave'],
    ['gen-027', 'squall'],
  ] as const;
  for (const [encounter, sprite] of foes) {
    await page.goto(`/?scene=battle&encounter=${encounter}&seed=1&specials=&freeze=1`);
    await heroTurn(page);
    expect((await battle(page)).foeSprite).toBe(sprite);
    await snap(page, test.info().outputPath(`${sprite}.png`));
  }
});

test('painted bosses arrive on the last wave and play their defeat frames', async ({ page }) => {
  test.setTimeout(240_000);
  const bosses = [
    ['gen-021', 'storm-wisp'],
    ['gen-007', 'hissling'],
  ] as const;
  for (const [encounter, boss] of bosses) {
    await page.goto(
      `/?scene=battle&encounter=${encounter}&seed=1&autoAnswer=correct&fast=1&oneShot=1`,
    );
    await waitFor(
      page,
      `s.battle && s.battle.wave === s.battle.waveCount - 1 && s.battle.foeSprite === '${boss}'`,
      60_000,
    );
    await waitFor(page, "s.battle && s.battle.result === 'VICTORY' && !!s.targets.primary", 60_000);
    expect((await battle(page)).foeAnims).toContain('death');
  }
});

test('foe gallery shows every passage with sprite art for all of its foes', async ({ page }) => {
  test.setTimeout(300_000); // every passage in the book, one screen each
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/?scene=foes&freeze=1');
  for (const id of ENCOUNTERS.map((e) => e.id)) {
    await waitFor(page, `s.scene === 'foes' && s.foeGallery && s.foeGallery.encounter === '${id}'`);
    const foes = (await state(page)).foeGallery!.foes;
    expect(foes, `${id} foes`).toHaveLength(ENCOUNTERS.find((e) => e.id === id)!.waves.length);
    expect(
      foes.every((sprite) => !!sprite),
      `${id} sprites`,
    ).toBe(true);
    if (id === 'gen-001') await snap(page, test.info().outputPath(`foes-${id}.png`));
    const box = (await page.locator('#game canvas').boundingBox())!;
    await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2);
  }
  await waitFor(page, "s.foeGallery.encounter === 'gen-001'"); // wraps around
  expect(errors).toEqual([]);
});

test('?oneShot=1 wins each wave in one hit, and the health bar empties before the next foe', async ({
  page,
}) => {
  await page.goto('/?scene=battle&encounter=gen-004&seed=1&oneShot=1&autoAnswer=wrong');
  // The engine is already on wave 2 while the first foe dies: its bar must read 0, not 50/50.
  await waitFor(page, 's.battle && s.battle.wave === 1 && s.battle.foeBarHp === 0');
  await waitFor(page, "s.battle && s.battle.result === 'VICTORY'", 60_000);
  // One question per wave: each one-shot hit ends its wave.
  expect((await battle(page)).asked).toBe(ENCOUNTERS.find((e) => e.id === 'gen-004')!.waves.length);
});

test('a pair wave: two foes on the field, and the back one steps up when the front falls', async ({
  page,
}) => {
  await page.goto('/?scene=battle&encounter=gen-022&seed=1&oneShot=1&fast=1');
  const hit = async () => {
    await heroTurn(page);
    await tap(page, 'action:attack');
    await waitFor(page, '!!s.targets["answer:0"]');
    await answer(page, (await battle(page)).question!.answerIndex);
  };
  await hit(); // wave 1 falls in one hit
  await waitFor(
    page,
    "s.battle && s.battle.wave === 1 && s.battle.backFoeId === 'wave-2b'",
    30_000,
  );
  await heroTurn(page);
  await snap(page, test.info().outputPath('pair.png'));
  expect((await battle(page)).foeId).toBe('wave-2a');

  await hit(); // the front wave falls; the back one steps up and the wave goes on
  await waitFor(
    page,
    "s.battle && s.battle.foeId === 'wave-2b' && s.battle.backFoeId === null",
    30_000,
  );
  expect((await battle(page)).wave).toBe(1);
  await hit();
  await waitFor(page, "s.battle && s.battle.wave === 2 && s.battle.foeId === 'surge'", 30_000);
});

test('tapping the back foe of a pair targets it, and the hit lands there', async ({ page }) => {
  await page.goto('/?scene=battle&encounter=gen-022&seed=1&oneShot=1&fast=1');
  const hit = async () => {
    await heroTurn(page);
    await tap(page, 'action:attack');
    await waitFor(page, '!!s.targets["answer:0"]');
    await answer(page, (await battle(page)).question!.answerIndex);
  };
  await hit(); // wave 1
  await waitFor(
    page,
    "s.battle && s.battle.backFoeId === 'wave-2b' && !!s.targets['foe:back']",
    30_000,
  );
  await heroTurn(page);
  expect((await battle(page)).target).toBe('front');
  await tap(page, 'foe:back');
  await waitFor(page, "s.battle.target === 'back'");
  await snap(page, test.info().outputPath('target-back.png'));

  await hit(); // the back foe falls; the front one is untouched and becomes the target again
  await waitFor(
    page,
    "s.battle && s.battle.backFoeId === null && s.battle.foeId === 'wave-2a'",
    30_000,
  );
  const b = await battle(page);
  const front = ENCOUNTERS.find((e) => e.id === 'gen-022')!.waves[1]!;
  expect(b.foeHp).toBe(front.maxHp);
  expect(b.target).toBe('front');
});

test('Leave asks first, Keep fighting resumes, Leave goes back to the map', async ({ page }) => {
  await page.goto('/?scene=battle&seed=1&freeze=1&fast=1');
  await heroTurn(page);
  await tap(page, 'leave');
  await waitFor(page, '!!s.targets["leave-confirm"]');
  await snap(page, test.info().outputPath('leave-confirm.png'));

  await tap(page, 'leave-stay');
  await waitFor(page, '!s.targets["leave-confirm"]');
  await tap(page, 'action:attack');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');

  // Leaving mid-question works too.
  await tap(page, 'leave');
  await waitFor(page, '!!s.targets["leave-confirm"]');
  await tap(page, 'leave-confirm');
  await waitFor(page, "s.scene === 'map'");
});

test('a right answer drops the card and bursts POWER UP over the field', async ({ page }) => {
  await page.goto('/?scene=battle&seed=1&freeze=1');
  await heroTurn(page);
  await tap(page, 'action:attack');
  await waitFor(page, 's.battle.question && s.targets["answer:0"]');
  const q = (await battle(page)).question!;
  await answer(page, q.answerIndex);
  await waitFor(page, 's.battle.powerUps === 1');
  await page.waitForTimeout(450);
  await snap(page, test.info().outputPath('power-up.png'));
  await heroTurn(page);
  expect((await battle(page)).powerUps).toBe(1);
});
