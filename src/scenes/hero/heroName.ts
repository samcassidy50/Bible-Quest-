import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import { displayName, nameLine, type NameLine } from '../../core/progress/heroName';
import { progress } from '../../services/progress';
import { recordNameShown } from '../../services/testHooks';

/** The saved hero name, or `?name=` in dev builds (null when there is none). */
export function savedHeroName(scene: Phaser.Scene): string | null {
  const debug = scene.registry.get('debug') as DebugParams | undefined;
  return debug?.name ?? progress.save.settings.heroName;
}

/** The name to show: the player's, or the fallback ("Pilgrim"). */
export function currentHeroName(scene: Phaser.Scene): string {
  return displayName({ heroName: savedHeroName(scene) });
}

/** A name line (core/progress/heroName.ts) filled in, and recorded for tests under `place`. */
export function heroNameLine(scene: Phaser.Scene, line: NameLine, place: string): string {
  const text = nameLine(line, { heroName: savedHeroName(scene) });
  recordNameShown(place, text);
  return text;
}
