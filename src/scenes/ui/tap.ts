import type Phaser from 'phaser';

/**
 * Calls `handler` for a whole tap: pressed and let go on the same object. Buttons act as they are
 * pressed, so the finger that opened this scene is often still down when it appears; a plain
 * 'pointerup' listener would take that finger lifting as a tap on whatever is now under it.
 */
export function onTap<T extends Phaser.GameObjects.GameObject>(target: T, handler: () => void): T {
  let pressed = false;
  target.on('pointerdown', () => (pressed = true));
  target.on('pointerout', () => (pressed = false));
  target.on('pointerup', () => {
    if (!pressed) return;
    pressed = false;
    handler();
  });
  return target;
}
