import type Phaser from 'phaser';
import { MUSIC_VOLUME, trackForScene, type MusicTrack } from '../core/audio/musicTracks';
import { updateTestState } from './testHooks';

const URLS = import.meta.glob('../assets/music/*.mp3', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;

const FADE_MS = 700;
/** Volume steps in a fade. */
const FADE_STEPS = 14;

/**
 * Background music: one looping track at a time, chosen by the active scene. A track that is
 * already playing carries on across scenes that share it. Browsers only allow audio after a tap,
 * so a blocked start is retried on the next tap. Fades are done with timers, not Phaser time, so
 * they also run while the game is paused for a scene change.
 */
class MusicService {
  private enabled = true;
  private wanted: MusicTrack | null = null;
  private audio?: HTMLAudioElement;
  private playing: MusicTrack | null = null;
  private fadeTimer?: ReturnType<typeof setInterval>;
  /** The app is in the background: the game is paused, so the music waits too. */
  private suspended = false;

  attach(game: Phaser.Game): void {
    // Every scene emits 'start' each time it starts; pick the track from its key.
    for (const scene of game.scene.getScenes(false)) {
      scene.events.on('start', () => this.setTrack(trackForScene(scene.scene.key)));
    }
    // A tap allows audio when it ends (pointerup); a mouse button when it is pressed.
    for (const type of ['pointerdown', 'pointerup'])
      window.addEventListener(type, () => this.retry(), { passive: true });
  }

  setEnabled(on: boolean): void {
    this.enabled = on;
    this.sync();
  }

  /**
   * The app went to the background or came back (main.ts). The game pauses there, but the music
   * plays outside Phaser, so it has to be paused and resumed here.
   */
  setSuspended(suspended: boolean): void {
    if (suspended === this.suspended) return;
    this.suspended = suspended;
    updateTestState({ musicSuspended: suspended });
    const audio = this.audio;
    if (!audio || !this.playing) return;
    if (suspended) {
      clearInterval(this.fadeTimer);
      audio.pause();
    } else this.start(audio, MUSIC_VOLUME[this.playing]);
  }

  /** `undefined` keeps the current music. */
  setTrack(track: MusicTrack | null | undefined): void {
    if (track === undefined) return;
    this.wanted = track;
    this.sync();
  }

  private sync(): void {
    const want = this.enabled ? this.wanted : null;
    updateTestState({ music: want });
    if (want === this.playing) return;
    clearInterval(this.fadeTimer); // a fade-in still running on the old track
    this.fadeOut(this.audio);
    this.audio = undefined;
    this.playing = null;
    if (!want) return;
    const url = URLS[`../assets/music/${want}.mp3`];
    if (!url || typeof Audio === 'undefined') return;
    const audio = new Audio(url);
    audio.loop = true;
    audio.volume = 0;
    this.audio = audio;
    this.playing = want;
    this.start(audio, MUSIC_VOLUME[want]);
  }

  private start(audio: HTMLAudioElement, volume: number): void {
    if (this.suspended) return; // setSuspended(false) starts it
    audio.play().then(
      () => this.fade(audio, volume),
      () => undefined, // blocked until the first tap; retry() starts it
    );
  }

  private retry(): void {
    const audio = this.audio;
    if (audio && this.playing && audio.paused) this.start(audio, MUSIC_VOLUME[this.playing]);
  }

  /**
   * Fades `audio` to a volume over FADE_MS, ending after a fixed number of steps: iOS ignores
   * writes to `volume` (it always reads 1), so a fade must never wait for the volume to arrive.
   */
  private fade(audio: HTMLAudioElement, to: number): void {
    clearInterval(this.fadeTimer);
    const timer = fadeVolume(audio, to, () => clearInterval(timer));
    this.fadeTimer = timer;
  }

  /** Fades the old track out and stops it, even where the volume can't be changed (iOS). */
  private fadeOut(audio?: HTMLAudioElement): void {
    if (!audio) return;
    const timer = fadeVolume(audio, 0, () => {
      clearInterval(timer);
      audio.pause();
    });
  }
}

/** Steps `audio.volume` to `to` over FADE_MS, then calls `done` (whatever the volume reads then). */
function fadeVolume(
  audio: HTMLAudioElement,
  to: number,
  done: () => void,
): ReturnType<typeof setInterval> {
  const from = audio.volume;
  let step = 0;
  return setInterval(() => {
    step++;
    const v = step >= FADE_STEPS ? to : from + ((to - from) * step) / FADE_STEPS;
    audio.volume = Math.min(1, Math.max(0, v));
    if (step >= FADE_STEPS) done();
  }, FADE_MS / FADE_STEPS);
}

export const music = new MusicService();
