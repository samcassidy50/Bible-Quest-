import Phaser from 'phaser';
import type { ObstacleKind } from '../../core/caveRun/caveRun';
import { caveKey } from './caveArt';

/** The outline of a chip of broken boulder. */
const CHIP = [0, 8, 9, 0, 22, 3, 25, 14, 12, 20];

/** Each obstacle's picture, and how far down it (in its own pixels) the floor is. */
const ART: Record<ObstacleKind, { key: string; floor: number }> = {
  rock: { key: caveKey('boulder'), floor: 121 },
  spikes: { key: caveKey('spikes'), floor: 150 },
  pit: { key: caveKey('pit'), floor: 15 },
};

/**
 * Obstacles for the Cave Run, painted by scripts/art/paint_cave.py: a wide pit in the floor and a
 * row of rock spikes from the ground (jump them both) and a boulder (slash it). The container's
 * x is the obstacle's middle and its y is the floor.
 */
export class Obstacle extends Phaser.GameObjects.Container {
  constructor(
    scene: Phaser.Scene,
    x: number,
    floorY: number,
    readonly kind: ObstacleKind,
    /** Design px per pixel of the painted floor, which the pit is cut through. */
    floorScale: number,
  ) {
    super(scene, x, floorY);
    const { key, floor } = ART[kind];
    const image = scene.add.image(0, 0, key).setOrigin(0);
    // As deep as the painted floor, but always as wide, so the jump stays the same.
    if (kind === 'pit') image.setScale(1, floorScale);
    image.setPosition(-image.displayWidth / 2, -floor * image.scaleY);
    this.add(image);
    this.setDepth(4);
    scene.add.existing(this);
  }

  /** Breaks apart (a cleared boulder) or fades as it goes past. */
  async vanish(shatter: boolean): Promise<void> {
    const scene = this.scene;
    if (shatter) {
      for (let i = 0; i < 6; i++) {
        const bit = scene.add
          .polygon(this.x, this.y - 50, CHIP, i % 2 ? 0xc9ab8c : 0xa58672)
          .setStrokeStyle(3, 0x18102c)
          .setDepth(this.depth + 1)
          .setAngle(i * 30);
        scene.tweens.add({
          targets: bit,
          x: this.x + (i - 2.5) * 40,
          y: this.y - 50 - 60 + i * 12,
          alpha: 0,
          angle: i * 90,
          duration: 500,
          ease: 'Quad.out',
          onComplete: () => bit.destroy(),
        });
      }
      this.setVisible(false);
    } else {
      await new Promise<void>((resolve) =>
        scene.tweens.add({ targets: this, alpha: 0, duration: 400, onComplete: () => resolve() }),
      );
    }
    this.destroy();
  }
}
