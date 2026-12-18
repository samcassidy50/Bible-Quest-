import type Phaser from 'phaser';
import { MUSIC_VOLUME, trackForScene, type MusicTrack } from '../core/audio/musicTracks';
import { updateTestState } from './testHooks';

const URLS = import.meta.glob('../assets/music/*.mp3', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;

const FADE_MS = 700;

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
    window.addEventListener('pointerdown', () => this.retry(), { passive: true });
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

  private fade(audio: HTMLAudioElement, to: number): void {
    clearInterval(this.fadeTimer);
    const step = (to - audio.volume) / (FADE_MS / 50);
    this.fadeTimer = setInterval(() => {
      const v = audio.volume + step;
      if ((step >= 0 && v >= to) || (step < 0 && v <= to)) {
        audio.volume = to;
        clearInterval(this.fadeTimer);
      } else audio.volume = v;
    }, 50);
  }

  private fadeOut(audio?: HTMLAudioElement): void {
    if (!audio) return;
    const timer = setInterval(() => {
      audio.volume = Math.max(0, audio.volume - 0.1);
      if (audio.volume <= 0) {
        clearInterval(timer);
        audio.pause();
      }
    }, FADE_MS / 10);
  }
}

export const music = new MusicService();
