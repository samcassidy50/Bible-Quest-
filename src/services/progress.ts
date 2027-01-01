import { Capacitor } from '@capacitor/core';
import { loadSave, newSave, type SaveData } from '../core/progress/progress';
import { music } from './music';
import { sfx } from './sfx';
import { updateTestState } from './testHooks';

const KEY = 'bible-quest-save';

/** Where saves live: native key-value storage on phones, localStorage on the web. */
export interface Storage {
  get(): Promise<string | null>;
  set(value: string): Promise<void>;
}

const nativeStorage: Storage = {
  async get() {
    const { Preferences } = await import('@capacitor/preferences');
    return (await Preferences.get({ key: KEY })).value;
  },
  async set(value) {
    const { Preferences } = await import('@capacitor/preferences');
    await Preferences.set({ key: KEY, value });
  },
};

const webStorage: Storage = {
  async get() {
    try {
      return window.localStorage.getItem(KEY);
    } catch {
      return null; // private mode or blocked storage: play without saving
    }
  },
  async set(value) {
    try {
      window.localStorage.setItem(KEY, value);
    } catch {
      /* ignore */
    }
  },
};

/**
 * The player's save (docs/DESIGN.md §2.5). Load once at startup, read `progress.save`, and change
 * it only through `progress.update(fn)` with the pure helpers in core/progress — every update is
 * written to storage straight away.
 */
export class ProgressStore {
  private data: SaveData = newSave();
  private writing: Promise<void> = Promise.resolve();

  constructor(
    private readonly storage: Storage = Capacitor.isNativePlatform() ? nativeStorage : webStorage,
  ) {}

  get save(): SaveData {
    return this.data;
  }

  /** Never throws: with storage that can't be read, the game starts from a fresh save. */
  async load(): Promise<void> {
    this.data = loadSave(await this.storage.get().catch(() => null));
    this.applySideEffects();
  }

  update(fn: (save: SaveData) => SaveData): SaveData {
    this.data = fn(this.data);
    this.applySideEffects();
    const json = JSON.stringify(this.data);
    // A write that fails is dropped, never the ones after it: each holds the whole save, so the
    // next one that works stores everything.
    this.writing = this.writing.then(() => this.storage.set(json)).catch(() => undefined);
    return this.data;
  }

  /** Resolves when every pending write has finished (tests). */
  flushed(): Promise<void> {
    return this.writing;
  }

  private applySideEffects(): void {
    sfx.setMuted(!this.data.settings.sound);
    music.setEnabled(this.data.settings.music);
    updateTestState({ save: this.data });
  }
}

export const progress = new ProgressStore();
