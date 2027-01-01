import { describe, expect, it } from 'vitest';
import { MUSIC_TRACKS, MUSIC_VOLUME, trackForScene } from '../../src/core/audio/musicTracks';

describe('trackForScene', () => {
  it('maps the main scenes to tracks', () => {
    expect(trackForScene('title')).toBe('title');
    expect(trackForScene('map')).toBe('map');
    expect(trackForScene('intro')).toBe('intro');
  });

  it('keeps the title music while a new player picks and names their hero', () => {
    expect(trackForScene('heroSelect')).toBe('title');
    expect(trackForScene('heroName')).toBe('title');
  });

  it('is silent while reading and fighting', () => {
    expect(trackForScene('scripture')).toBeNull();
    expect(trackForScene('battle')).toBeNull();
  });

  it('keeps the music going on boot and revive', () => {
    expect(trackForScene('boot')).toBeUndefined();
    expect(trackForScene('revive')).toBeUndefined();
  });

  it('is silent in debug scenes', () => {
    expect(trackForScene('sounds')).toBeNull();
    expect(trackForScene('rig')).toBeNull();
  });

  it('gives every track a quiet volume', () => {
    for (const t of MUSIC_TRACKS) {
      expect(MUSIC_VOLUME[t]).toBeGreaterThan(0);
      expect(MUSIC_VOLUME[t]).toBeLessThanOrEqual(0.5);
    }
  });
});
