import Phaser from 'phaser';
import type { ObstacleKind } from '../../core/caveRun/caveRun';

/**
 * Obstacles for the Cave Run, drawn in code (no painted art yet): a wide pit in the floor and a
 * row of rock spikes from the ground (jump them both) and a boulder (slash it). The container's
 * x is the obstacle's middle and its y is the floor, so art can replace each drawing in place.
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
    else drawSpikes(g);
    this.add(g);
    this.setDepth(4);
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

/** How wide the pit is (design px): a long jump. */
export const PIT_WIDTH = 250;

/**
 * A hole cut through the floor, down to the bottom of the screen: dark walls falling away into
 * blackness, with crumbling lips on both edges. `depth` is the floor's height below its top.
 * Its colours match the painted cave floor.
 */
function drawPit(g: Phaser.GameObjects.Graphics, depth: number): void {
  const w = PIT_WIDTH;
  // The hole: darker the deeper it goes.
  g.fillGradientStyle(0x1b1726, 0x1b1726, 0x020104, 0x020104, 1).fillRect(-w / 2, 0, w, depth);
  // Its far wall, lit a little at the top, so it reads as a drop and not a black box.
  g.fillStyle(0x231d30, 1).fillRect(-w / 2 + 12, 0, w - 24, 16);
  g.fillStyle(0x2c243a, 1).fillRect(-w / 2 + 24, 16, w - 48, 6);
  // Crumbling lips, and the floor's lit edge breaking off at them.
  g.fillStyle(0x362c46, 1)
    .fillTriangle(-w / 2 - 4, 0, -w / 2 + 20, 0, -w / 2, 36)
    .fillTriangle(w / 2 + 4, 0, w / 2 - 20, 0, w / 2, 36)
    .fillTriangle(-w / 2 + 4, 30, -w / 2 + 14, 40, -w / 2 + 2, 52);
  g.fillStyle(0x544566, 1)
    .fillRect(-w / 2 - 16, -1, 20, 6)
    .fillRect(w / 2 - 4, -1, 20, 6);
  g.fillStyle(0x07040c, 1).fillRect(-w / 2 + 4, 0, w - 8, 3);
}

/**
 * A row of sharp rock spikes thrust up through the floor, paler than the cave around them so they
 * stand out: each lit on its right face with a bright edge and tip, over a heap of broken rock.
 */
function drawSpikes(g: Phaser.GameObjects.Graphics): void {
  const spikes: [x: number, w: number, h: number][] = [
    [-84, 40, 66],
    [-44, 46, 108],
    [2, 52, 136],
    [46, 44, 100],
    [84, 36, 62],
  ];
  g.fillStyle(0x000000, 0.4).fillEllipse(0, 3, 240, 20);
  const pt = (x: number, y: number) => new Phaser.Geom.Point(x, y);
  for (const [x, w, h] of spikes) {
    const tipX = x + w * 0.08;
    // Dark outline, then the shadowed left face and the lit right face.
    g.fillStyle(0x07050c, 1).fillPoints(
      [pt(x - w / 2 - 4, 2), pt(tipX, -h - 6), pt(x + w / 2 + 4, 2)],
      true,
    );
    g.fillStyle(0x5a4a78, 1).fillPoints([pt(x - w / 2, 0), pt(tipX, -h), pt(x, 0)], true);
    g.fillStyle(0x9484b8, 1).fillPoints([pt(x, 0), pt(tipX, -h), pt(x + w / 2, 0)], true);
    // Bands of darker rock across the spike.
    g.fillStyle(0x3e3258, 0.55);
    for (const f of [0.22, 0.5]) {
      const y = -h * f;
      const half = (w / 2) * (1 - f);
      g.fillRect(x - half, y, half * 2, 5);
    }
    // A bright line down the lit edge and a pale tip, catching the crystal light.
    g.lineStyle(3, 0xd8ccf4, 0.85).lineBetween(tipX + 1, -h + 8, x + w * 0.34, -h * 0.28);
    g.fillStyle(0xf2ecff, 1).fillPoints(
      [pt(tipX - 3, -h + 14), pt(tipX, -h), pt(tipX + 4, -h + 14)],
      true,
    );
  }
  // Broken rock heaped around their feet.
  g.fillStyle(0x2c243a, 1)
    .fillEllipse(-90, -3, 46, 16)
    .fillEllipse(0, 0, 70, 14)
    .fillEllipse(88, -3, 40, 14);
  g.fillStyle(0x4a3c62, 1)
    .fillEllipse(-84, -7, 20, 8)
    .fillEllipse(10, -4, 26, 7)
    .fillEllipse(92, -6, 18, 7);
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
