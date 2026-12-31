import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { newSave, updateSettings } from '../../src/core/progress/progress';
import { ProgressStore, type Storage } from '../../src/services/progress';

/** Storage that fails whenever `fails` says so, and remembers the last thing written. */
function storage(fails: { get?: boolean; set?: (n: number) => boolean }) {
  let writes = 0;
  const s = {
    stored: null as string | null,
    get: () =>
      fails.get ? Promise.reject(new Error('cannot read')) : Promise.resolve<string | null>(null),
    set: (value: string) => {
      if (fails.set?.(++writes)) return Promise.reject(new Error('disk full'));
      s.stored = value;
      return Promise.resolve();
    },
  } satisfies Storage & { stored: string | null };
  return s;
}

describe('ProgressStore', () => {
  // The test hooks write to window.__TEST__.
  beforeAll(() => vi.stubGlobal('window', {}));
  afterAll(() => vi.unstubAllGlobals());

  it('goes on saving after one write fails', async () => {
    const s = storage({ set: (n) => n === 1 });
    const store = new ProgressStore(s);
    store.update((save) => updateSettings(save, { timer: true }));
    store.update((save) => updateSettings(save, { caveSlow: true }));
    await store.flushed();
    // The second write holds the whole save, so the change the first one lost is stored too.
    expect(JSON.parse(s.stored!).settings).toMatchObject({ timer: true, caveSlow: true });
  });

  it('starts fresh when storage cannot be read', async () => {
    const store = new ProgressStore(storage({ get: true }));
    await expect(store.load()).resolves.toBeUndefined();
    expect(store.save).toEqual(newSave());
  });
});
