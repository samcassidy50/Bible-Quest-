import Phaser from 'phaser';
import { BACKDROP_PX, Backdrop, backdropImageKey } from '../backdrop/Backdrop';

/**
 * The Cave Run's cave: the painted `cave` environment (scripts/art/paint_backdrops.py) with its
 * drips and drifting crystal light, plus a ceiling of stalactites along the top of the screen,
 * all scrolling as the hero runs. The treasure chamber lights up warm at the end.
 */
export class CaveBackdrop {
  private readonly backdrop: Backdrop;
  private readonly ceiling?: Phaser.GameObjects.TileSprite;
  /** Design px per ceiling image px. */
  private readonly ceilingScale: number = BACKDROP_PX;
  private readonly glow: Phaser.GameObjects.Graphics;
  private readonly warmth: Phaser.GameObjects.Rectangle;

  constructor(
    private readonly scene: Phaser.Scene,
    /** Where the hero's feet are. */
    readonly floorY: number,
    freeze = false,
  ) {
    const { width: W, height: H } = scene.scale.gameSize;
    this.backdrop = new Backdrop(scene, 'cave', undefined, freeze);
    this.backdrop.layout(W, H, floorY);
    const key = backdropImageKey('cave', 'ceiling');
    if (scene.textures.exists(key)) {
      const img = scene.textures.getFrame(key);
      // Strips are 512 native px wide, each shown BACKDROP_PX design px wide.
      this.ceilingScale = (512 * BACKDROP_PX) / img.width;
      this.ceiling = scene.add
        .tileSprite(0, 0, W, img.height * this.ceilingScale, key)
        .setOrigin(0)
        .setTileScale(this.ceilingScale)
        .setDepth(-22);
    }
    // Warm light in the treasure chamber, off until the run is won.
    this.warmth = scene.add
      .rectangle(0, 0, W, H, 0xffa040, 0)
      .setOrigin(0)
      .setBlendMode(Phaser.BlendModes.ADD)
      .setDepth(-21);
    this.glow = scene.add.graphics().setDepth(-21).setAlpha(0);
    this.glow.fillStyle(0xf4c95d, 0.08);
    for (let r = 420; r > 60; r -= 60) this.glow.fillCircle(W * 0.64, floorY - 80, r);
  }

  /** Painted layers in use (exposed to tests). */
  get paintedLayers(): string[] {
    return [...this.backdrop.paintedLayers, ...(this.ceiling ? ['ceiling'] : [])];
  }

  /** Scrolls by `px`: the floor moves with the hero, the ceiling nearly as fast, the rest slower. */
  scroll(px: number): void {
    // Backdrop.scroll moves its ground 0.3 design px per unit.
    this.backdrop.scroll(px / 0.3);
    if (this.ceiling) this.ceiling.tilePositionX += (px * 0.8) / this.ceilingScale;
  }

  /** Lights the treasure chamber. */
  lightChamber(): void {
    this.scene.tweens.add({ targets: this.glow, alpha: 1, duration: 600 });
    this.scene.tweens.add({ targets: this.warmth, fillAlpha: 0.12, duration: 600 });
  }
}
