/** Background music tracks and which scene plays which (tracks listed in src/assets/music/CREDITS.md). */
export const MUSIC_TRACKS = ['title', 'map', 'scripture', 'intro', 'battle'] as const;
export type MusicTrack = (typeof MUSIC_TRACKS)[number];

/** Playback volume per track (0–1); kept low so verse narration stays easy to hear. */
export const MUSIC_VOLUME: Record<MusicTrack, number> = {
  title: 0.45,
  map: 0.4,
  scripture: 0.25,
  intro: 0.4,
  battle: 0.4,
};

const BY_SCENE: Record<string, MusicTrack | null> = {
  title: 'title',
  heroSelect: 'title',
  intro: 'intro',
  map: 'map',
  settings: 'map',
  journal: 'map',
  character: 'map',
  runes: 'map',
  scripture: 'scripture',
  battle: 'battle',
  // The revive screen follows a lost battle: keep whatever is playing.
};

/**
 * The track a scene plays: a track name, `null` for silence, or `undefined` to leave the
 * current music alone (the revive screen, scenes this table doesn't know).
 */
export function trackForScene(sceneKey: string): MusicTrack | null | undefined {
  if (sceneKey === 'boot' || sceneKey === 'revive') return undefined;
  return sceneKey in BY_SCENE ? BY_SCENE[sceneKey] : null;
}
