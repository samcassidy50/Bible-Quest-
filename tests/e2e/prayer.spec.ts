import { expect, test, type Page } from '@playwright/test';
import { snap, state, tap, waitFor } from './helpers';

test.describe.configure({ timeout: 90_000 });

/** Records the source of every audio clip the page starts playing. */
async function spyOnAudio(page: Page): Promise<void> {
  await page.addInitScript(() => {
    const played: string[] = [];
    (window as unknown as { __played: string[] }).__played = played;
    const play = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = function (this: HTMLMediaElement) {
      played.push(this.src);
      return play.call(this);
    };
  });
}

const played = (page: Page) =>
  page.evaluate(() => (window as unknown as { __played: string[] }).__played);

/** The last phrase read aloud, after waiting for the read count to reach `count`. */
async function lastRead(page: Page, count: number) {
  await waitFor(page, `s.revive && s.revive.read.length >= ${count}`);
  const read = (await state(page)).revive!.read;
  expect(read).toHaveLength(count);
  return read.at(-1)!;
}

test('each line of the Lord’s Prayer is read aloud when tapped, and a prayed line again', async ({
  page,
}) => {
  await spyOnAudio(page);
  // Narration on (the default), not fast: the angel's voice plays its recorded clips.
  await page.goto('/?scene=revive');
  await waitFor(page, 's.revive && s.revive.ready && !!s.targets.pray', 45_000);

  // Praying a line reads just that line, from its own clip.
  await tap(page, 'pray');
  let read = await lastRead(page, 1);
  expect(read.line).toBe(0);
  expect(read.clip).toContain('angel-prayer-0');
  await tap(page, 'pray');
  read = await lastRead(page, 2);
  expect(read.line).toBe(1);
  expect(read.clip).toContain('angel-prayer-1');
  await snap(page, test.info().outputPath('prayer.png'));

  // Tapping a line already prayed reads it again without praying on.
  await tap(page, 'line:0');
  read = await lastRead(page, 3);
  expect(read.line).toBe(0);
  expect(read.clip).toContain('angel-prayer-0');
  expect((await state(page)).revive!.prayed).toBe(2);

  // Every clip read was actually started by an audio element.
  const clips = (await state(page)).revive!.read.map((r) => r.clip!);
  const started = await played(page);
  for (const clip of clips) expect(started.some((src) => src.endsWith(clip))).toBe(true);

  // The rest of the prayer, each line with its own clip, then the hero rises.
  for (let i = 2; i < 5; i++) {
    await waitFor(page, `s.revive && s.revive.prayed === ${i} && !!s.targets.pray`);
    await tap(page, 'pray');
    read = await lastRead(page, i + 2);
    expect(read.line).toBe(i);
    expect(read.clip).toContain(`angel-prayer-${i}`);
  }
  await waitFor(page, "s.scene === 'map'", 30_000);
});

test('with narration off the prayer is silent, but each line still counts as read', async ({
  page,
}) => {
  await page.goto('/?scene=revive&narration=off&fast=1');
  await waitFor(page, 's.revive && s.revive.ready && !!s.targets.pray', 30_000);
  await tap(page, 'pray');
  const read = await lastRead(page, 1);
  expect(read).toEqual({ line: 0, clip: null });
});
