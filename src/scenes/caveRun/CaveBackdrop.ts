import Phaser from 'phaser';
import { createRng } from '../../core/rng';

/**
 * Placeholder cave for the Cave Run, drawn in code (no art yet): a dark gradient, a far rock wall
 * and a near layer of stalactites and floor, each a seamless strip that scrolls as the hero runs.
 * Replace the textures below with painted strips when the cave has art.
 */
const TILE = 512;
const FAR = 'cave-far';
const NEAR = 'cave-near';

export class CaveBackdrop {
  private readonly far: Phaser.GameObjects.TileSprite;
  private readonly near: Phaser.GameObjects.TileSprite;
  private readonly glow: Phaser.GameObjects.Graphics;

  constructor(
    private readonly scene: Phaser.Scene,
    /** Where the hero's feet are. */
    readonly floorY: number,
  ) {
    const { width: W, height: H } = scene.scale.gameSize;
    makeTextures(scene, H, floorY);
    scene.add
      .graphics()
      .fillGradientStyle(0x150f24, 0x150f24, 0x2a1d33, 0x2a1d33, 1)
      .fillRect(0, 0, W, H)
      .setDepth(-30);
    this.far = scene.add.tileSprite(0, 0, W, H, FAR).setOrigin(0).setDepth(-20);
    this.near = scene.add.tileSprite(0, 0, W, H, NEAR).setOrigin(0).setDepth(-10);
    // Warm light in the treasure chamber, off until the run is won.
    this.glow = scene.add.graphics().setDepth(-5).setAlpha(0);
    this.glow.fillStyle(0xf4c95d, 0.08);
    for (let r = 420; r > 60; r -= 60) this.glow.fillCircle(W * 0.64, floorY - 80, r);
  }

  /** Scrolls by `px` (the near layer moves with the floor; the far wall slower). */
  scroll(px: number): void {
    this.near.tilePositionX += px;
    this.far.tilePositionX += px * 0.35;
  }

  /** Lights the treasure chamber. */
  lightChamber(): void {
    this.scene.tweens.add({ targets: this.glow, alpha: 1, duration: 600 });
    this.far.setTint(0xffd9a0);
  }
}

function makeTextures(scene: Phaser.Scene, H: number, floorY: number): void {
  // Redrawn each run: the game height (and so the floor) can change with the screen.
  for (const key of [FAR, NEAR]) if (scene.textures.exists(key)) scene.textures.remove(key);
  const rng = createRng(0xca7e);
  const g = scene.make.graphics({}, false);

  // Far wall: soft lumps of rock and a few glinting crystals.
  for (let i = 0; i < 14; i++) {
    const x = rng.int(0, TILE);
    const y = rng.int(Math.round(H * 0.15), Math.round(floorY - 40));
    const r = rng.int(50, 120);
    g.fillStyle(rng.next() < 0.5 ? 0x2f2340 : 0x382a48, 1);
    for (const dx of [-TILE, 0, TILE]) g.fillEllipse(x + dx, y, r * 2, r * 1.4);
  }
  for (let i = 0; i < 6; i++) {
    const x = rng.int(20, TILE - 20);
    const y = rng.int(Math.round(H * 0.2), Math.round(floorY - 80));
    g.fillStyle(0x7fd3ff, 0.55).fillTriangle(x, y - 14, x - 6, y + 6, x + 6, y + 6);
  }
  g.generateTexture(FAR, TILE, H);
  g.clear();

  // Near layer: the ceiling's stalactites and the floor with pebbles.
  g.fillStyle(0x1c1428, 1).fillRect(0, 0, TILE, 34);
  for (let x = 0; x < TILE; x += 32) {
    const len = rng.int(20, 70);
    g.fillTriangle(x, 30, x + 32, 30, x + 16, 30 + len);
  }
  g.fillStyle(0x3b2c3a, 1).fillRect(0, floorY, TILE, H - floorY);
  g.fillStyle(0x5a4350, 1).fillRect(0, floorY, TILE, 6);
  for (let i = 0; i < 24; i++) {
    const x = rng.int(0, TILE - 8);
    const y = rng.int(Math.round(floorY + 14), Math.round(H - 6));
    g.fillStyle(0x2b1f2c, 1).fillEllipse(x, y, rng.int(6, 16), rng.int(3, 6));
  }
  g.generateTexture(NEAR, TILE, H);
  g.destroy();
}
