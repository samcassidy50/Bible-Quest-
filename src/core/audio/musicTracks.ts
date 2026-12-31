/** Background music tracks and which scene plays which (tracks listed in src/assets/music/CREDITS.md). */
export const MUSIC_TRACKS = ['title', 'map', 'scripture', 'intro', 'battle'] as const;
export type MusicTrack = (typeof MUSIC_TRACKS)[number];

/** Playback volume per track (0–1); kept low so verse narration stays easy to hear. */
export const MUSIC_VOLUME: Record<MusicTrack, number> = {
  title: 0.22,
  map: 0.2,
  scripture: 0.12,
  intro: 0.2,
  battle: 0.2,
};

const BY_SCENE: Record<string, MusicTrack | null> = {
  title: 'title',
  heroSelect: 'title',
  heroName: 'title',
  intro: 'intro',
  map: 'map',
  settings: 'map',
  cards: 'map',
  character: 'map',
  runes: 'map',
  forge: 'map',
  // Reading and battle are silent so the narration and sound effects stand alone.
  scripture: null,
  battle: null,
  // The Cave Run plays the battle track: there is no narration to keep clear.
  caverun: 'battle',
  // The revive screen follows a lost battle: keep whatever is playing.
};

/**
 * The track a scene plays: a track name, `null` for silence, or `undefined` to leave the
 * current music alone (the revive screen). Scenes this table doesn't know (debug viewers) are silent.
 */
export function trackForScene(sceneKey: string): MusicTrack | null | undefined {
  if (sceneKey === 'boot' || sceneKey === 'revive') return undefined;
  return sceneKey in BY_SCENE ? BY_SCENE[sceneKey] : null;
}
