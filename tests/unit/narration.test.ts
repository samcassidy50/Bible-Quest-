import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import {
  RecordedNarration,
  setNarrationSuspended,
  WebSpeechNarration,
  type Narration,
} from '../../src/services/narration';

/** Just enough of HTMLAudioElement for RecordedNarration. */
class FakeAudio {
  static made: FakeAudio[] = [];
  playbackRate = 1;
  paused = true;
  plays = 0;
  onended: (() => void) | null = null;
  onerror: (() => void) | null = null;
  constructor(readonly src: string) {
    FakeAudio.made.push(this);
  }
  play(): Promise<void> {
    this.plays++;
    this.paused = false;
    return Promise.resolve();
  }
  pause(): void {
    this.paused = true;
  }
  end(): void {
    this.paused = true;
    this.onended?.();
  }
}

const silent: Narration = { rate: 0.9, speak: () => Promise.resolve(), stop: () => undefined };
const clip = { url: 'verse.mp3', ms: 2000 };

describe('recorded narration', () => {
  beforeEach(() => {
    FakeAudio.made = [];
    vi.stubGlobal('Audio', FakeAudio);
    vi.useFakeTimers();
  });
  afterEach(() => {
    setNarrationSuspended(false);
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it('plays a clip and resolves when it ends', async () => {
    const n = new RecordedNarration(silent);
    let finished = false;
    const p = n.speak('In the beginning.', clip).then(() => (finished = true));
    const audio = FakeAudio.made[0]!;
    expect(audio.paused).toBe(false);
    audio.end();
    await p;
    expect(finished).toBe(true);
  });

  it('pauses the clip while the app is in the background and plays on after', async () => {
    const n = new RecordedNarration(silent);
    let finished = false;
    const p = n.speak('In the beginning.', clip).then(() => (finished = true));
    const audio = FakeAudio.made[0]!;
    setNarrationSuspended(true);
    expect(audio.paused).toBe(true);
    // The guard timer waits too: a long time away never skips the verse.
    await vi.advanceTimersByTimeAsync(60_000);
    expect(finished).toBe(false);
    setNarrationSuspended(false);
    expect(audio.paused).toBe(false);
    expect(audio.plays).toBe(2);
    audio.end();
    await p;
    expect(finished).toBe(true);
  });

  it('holds a clip asked for while in the background until the app comes back', () => {
    const n = new RecordedNarration(silent);
    setNarrationSuspended(true);
    void n.speak('In the beginning.', clip);
    const audio = FakeAudio.made[0]!;
    expect(audio.plays).toBe(0);
    setNarrationSuspended(false);
    expect(audio.plays).toBe(1);
  });

  it('a new line or stop() finishes the one before', async () => {
    const n = new RecordedNarration(silent);
    const first = n.speak('One.', clip);
    const second = n.speak('Two.', clip);
    await first; // resolved by the second line, not left waiting for its guard timer
    expect(FakeAudio.made[0]!.paused).toBe(true);
    n.stop();
    await second;
    expect(FakeAudio.made[1]!.paused).toBe(true);
  });

  it('gives up on a clip that never ends after its guard time', async () => {
    const n = new RecordedNarration(silent);
    let finished = false;
    void n.speak('In the beginning.', clip).then(() => (finished = true));
    await vi.advanceTimersByTimeAsync(2000 * 1.6 + 4000 + 10);
    expect(finished).toBe(true);
  });
});

/** The browser's speech engine: cancelling a line ends it with an error a moment later. */
class FakeUtterance {
  rate = 1;
  lang = '';
  voice: unknown = null;
  onend: (() => void) | null = null;
  onerror: (() => void) | null = null;
  constructor(readonly text: string) {}
}

describe('device voice', () => {
  let speaking: FakeUtterance[] = [];

  beforeEach(() => {
    speaking = [];
    vi.stubGlobal('SpeechSynthesisUtterance', FakeUtterance);
    vi.stubGlobal('window', {
      speechSynthesis: {
        getVoices: () => [],
        speak: (u: FakeUtterance) => speaking.push(u),
        cancel: () => {
          for (const u of speaking.splice(0)) queueMicrotask(() => u.onerror?.());
        },
      },
    });
  });

  afterEach(() => vi.unstubAllGlobals());

  it('stop() still ends a line that cut off an earlier one', async () => {
    const voice = new WebSpeechNarration();
    const first = voice.speak('One.');
    let secondDone = false;
    void voice.speak('Two.').then(() => (secondDone = true));
    await first; // the cut-off line ends (with an error) after the new one has started
    voice.stop();
    await Promise.resolve();
    expect(secondDone).toBe(true);
  });
});
