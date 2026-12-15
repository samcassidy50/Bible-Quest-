import Phaser from 'phaser';
import type { ObstacleKind } from '../../core/caveRun/caveRun';

/**
 * Placeholder obstacles for the Cave Run, drawn in code: a pit in the floor (jump it), a boulder
 * (slash it) and a low beam hanging from the ceiling (roll under it). The container's x is the
 * obstacle's middle and its y is the floor, so art can replace each drawing without moving it.
 */
export class Obstacle extends Phaser.GameObjects.Container {
  constructor(
    scene: Phaser.Scene,
    x: number,
    floorY: number,
    readonly kind: ObstacleKind,
  ) {
    super(scene, x, floorY);
    const g = scene.add.graphics();
    if (kind === 'pit') drawPit(g, scene.scale.gameSize.height - floorY);
    else if (kind === 'rock') drawRock(g);
    else drawBeam(g, floorY);
    this.add(g);
    this.setDepth(kind === 'beam' ? 12 : 4);
    scene.add.existing(this);
  }

  /** Breaks apart (a cleared boulder) or fades as it goes past. */
  async vanish(shatter: boolean): Promise<void> {
    const scene = this.scene;
    if (shatter) {
      for (let i = 0; i < 6; i++) {
        const bit = scene.add
          .rectangle(this.x, this.y - 50, 18, 14, 0x8a8494)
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

/**
 * A hole cut through the floor, down to the bottom of the screen: dark walls falling away into
 * blackness, with crumbling lips on both edges. `depth` is the floor's height below its top.
 */
function drawPit(g: Phaser.GameObjects.Graphics, depth: number): void {
  const w = 160;
  // The hole: darker the deeper it goes.
  g.fillGradientStyle(0x1a1222, 0x1a1222, 0x020104, 0x020104, 1).fillRect(-w / 2, 0, w, depth);
  // Its far wall, lit a little at the top, so it reads as a drop and not a black box.
  g.fillStyle(0x2a1d2c, 1).fillRect(-w / 2 + 10, 0, w - 20, 14);
  g.fillStyle(0x3b2c3a, 1)
    .fillTriangle(-w / 2 - 4, 0, -w / 2 + 16, 0, -w / 2, 30)
    .fillTriangle(w / 2 + 4, 0, w / 2 - 16, 0, w / 2, 30);
  // The floor's lit edge breaks off at the lips.
  g.fillStyle(0x5a4350, 1)
    .fillRect(-w / 2 - 14, 0, 18, 6)
    .fillRect(w / 2 - 4, 0, 18, 6);
  g.fillStyle(0x07040c, 1).fillRect(-w / 2 + 4, 0, w - 8, 3);
}

function drawRock(g: Phaser.GameObjects.Graphics): void {
  g.fillStyle(0x000000, 0.3).fillEllipse(0, 2, 120, 16);
  g.fillStyle(0x6b6577, 1).fillPoints(
    [
      { x: -55, y: 0 },
      { x: -50, y: -60 },
      { x: -20, y: -96 },
      { x: 25, y: -90 },
      { x: 55, y: -48 },
      { x: 52, y: 0 },
    ].map((p) => new Phaser.Geom.Point(p.x, p.y)),
    true,
  );
  g.fillStyle(0x8a8494, 1).fillEllipse(-14, -64, 40, 26);
  g.lineStyle(3, 0x3b3644, 1).lineBetween(-6, -30, 18, -58).lineBetween(18, -58, 10, -80);
}

function drawBeam(g: Phaser.GameObjects.Graphics, floorY: number): void {
  // Hangs at head height: low enough that only a roll gets under it.
  const y = -150;
  g.lineStyle(4, 0x8b6b3d, 1).lineBetween(-60, -floorY, -60, y).lineBetween(60, -floorY, 60, y);
  g.fillStyle(0x6b4a22, 1).fillRect(-90, y, 180, 36);
  g.fillStyle(0x8b6b3d, 1).fillRect(-90, y, 180, 8);
  g.fillStyle(0x3a2410, 1)
    .fillCircle(-70, y + 20, 4)
    .fillCircle(70, y + 20, 4);
}
