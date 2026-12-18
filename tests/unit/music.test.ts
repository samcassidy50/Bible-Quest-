import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { MUSIC_VOLUME } from '../../src/core/audio/musicTracks';

/** Just enough of HTMLAudioElement for the music service. `ios` mimics iOS: volume stays 1. */
class FakeAudio {
  static made: FakeAudio[] = [];
  static ios = false;
  loop = false;
  paused = true;
  private v = 1;
  constructor(readonly src: string) {
    FakeAudio.made.push(this);
  }
  get volume(): number {
    return FakeAudio.ios ? 1 : this.v;
  }
  set volume(v: number) {
    if (v < 0 || v > 1) throw new RangeError(`volume ${v}`);
    this.v = v;
  }
  play(): Promise<void> {
    this.paused = false;
    return Promise.resolve();
  }
  pause(): void {
    this.paused = true;
  }
}

describe('background music', () => {
  beforeEach(() => {
    FakeAudio.made = [];
    FakeAudio.ios = false;
    vi.stubGlobal('Audio', FakeAudio);
    vi.stubGlobal('window', {});
    vi.useFakeTimers();
    vi.resetModules();
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  const load = async () => (await import('../../src/services/music')).music;

  it('fades a new track in to its volume and the old one out, then stops it', async () => {
    const music = await load();
    music.setTrack('title');
    await vi.runAllTimersAsync();
    const [title] = FakeAudio.made;
    expect(title!.volume).toBeCloseTo(MUSIC_VOLUME.title);
    music.setTrack('map');
    await vi.advanceTimersByTimeAsync(1000);
    const map = FakeAudio.made[1]!;
    expect(title!.paused).toBe(true);
    expect(title!.volume).toBe(0);
    expect(map.paused).toBe(false);
    expect(map.volume).toBeCloseTo(MUSIC_VOLUME.map);
  });

  it('stops the old track on iOS too, where the volume always reads 1', async () => {
    FakeAudio.ios = true;
    const music = await load();
    music.setTrack('title');
    await vi.advanceTimersByTimeAsync(1000);
    music.setTrack('map');
    await vi.advanceTimersByTimeAsync(1000);
    expect(FakeAudio.made.map((a) => a.paused)).toEqual([true, false]);
    // Nothing keeps ticking once the fades are done.
    expect(vi.getTimerCount()).toBe(0);
  });

  it('switching back during a fade-in still leaves one track playing', async () => {
    const music = await load();
    music.setTrack('title');
    await vi.advanceTimersByTimeAsync(200);
    music.setTrack('map');
    music.setTrack('title');
    await vi.advanceTimersByTimeAsync(1000);
    expect(FakeAudio.made.filter((a) => !a.paused)).toHaveLength(1);
    expect(FakeAudio.made.at(-1)!.volume).toBeCloseTo(MUSIC_VOLUME.title);
    expect(vi.getTimerCount()).toBe(0);
  });
});
