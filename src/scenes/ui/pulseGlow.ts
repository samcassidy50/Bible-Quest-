import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';

/**
 * A soft golden halo that breathes behind a button, to say "something new is in here" (a new
 * Forge recipe glows on the map's Equipment button and on the Forge button). It sits under the
 * button and follows nothing: draw it once the button is placed. Still under ?freeze.
 */
export function pulseGlow(
  scene: Phaser.Scene,
  target: { x: number; y: number; depth: number },
  width: number,
  height: number,
  color = 0xffd54a,
): Phaser.GameObjects.Rectangle {
  const halo = scene.add
    .rectangle(target.x, target.y, width + 28, height + 24, color, 0.55)
    .setDepth(target.depth - 0.5)
    .setBlendMode(Phaser.BlendModes.ADD);
  halo.setStrokeStyle(6, 0xfff4c0, 0.9);
  const frozen = (scene.registry.get('debug') as DebugParams | undefined)?.freeze ?? false;
  if (!frozen)
    scene.tweens.add({
      targets: halo,
      alpha: 0.12,
      scaleX: 1.08,
      scaleY: 1.14,
      duration: 750,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
  return halo;
}
