import Phaser from 'phaser';
import { sfx } from '../../services/sfx';

/**
 * A burst where a powered blow lands: a white-hot flash, an orange shockwave ring and sparks
 * flying outward. Fixed angles (no randomness) so every hit looks the same under test.
 */
export function hitExplosion(scene: Phaser.Scene, x: number, y: number, scale = 1): void {
  const depth = 105;
  sfx.play('explosion', { vary: true, volume: Math.min(1, 0.6 * scale) });
  const flash = scene.add
    .circle(x, y, 40 * scale, 0xffffff, 0.95)
    .setDepth(depth)
    .setBlendMode(Phaser.BlendModes.ADD);
  const fire = scene.add
    .circle(x, y, 60 * scale, 0xff9a2e, 0.6)
    .setDepth(depth - 1)
    .setBlendMode(Phaser.BlendModes.ADD);
  const ring = scene.add
    .circle(x, y, 30 * scale)
    .setStrokeStyle(8 * scale, 0xffd34d, 1)
    .setDepth(depth);
  const done = (o: Phaser.GameObjects.GameObject) => () => o.destroy();
  scene.tweens.add({
    targets: flash,
    scale: 1.8,
    alpha: 0,
    duration: 220,
    ease: 'Quad.out',
    onComplete: done(flash),
  });
  scene.tweens.add({
    targets: fire,
    scale: 2.2,
    alpha: 0,
    duration: 380,
    ease: 'Quad.out',
    onComplete: done(fire),
  });
  scene.tweens.add({
    targets: ring,
    scale: 5,
    alpha: 0,
    duration: 420,
    ease: 'Cubic.out',
    onComplete: done(ring),
  });
  const count = 12;
  for (let i = 0; i < count; i++) {
    const a = (i / count) * Math.PI * 2 + 0.2;
    const dist = (i % 2 ? 150 : 100) * scale;
    const spark = scene.add
      .text(x, y, '✦', { fontSize: `${(i % 2 ? 30 : 22) * scale}px`, color: '#ffe9a0' })
      .setOrigin(0.5)
      .setDepth(depth);
    scene.tweens.add({
      targets: spark,
      x: x + Math.cos(a) * dist,
      y: y + Math.sin(a) * dist,
      alpha: 0,
      angle: 180,
      duration: 450,
      ease: 'Quad.out',
      onComplete: done(spark),
    });
  }
}
