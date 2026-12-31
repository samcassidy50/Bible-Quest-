import Phaser from 'phaser';
import { Backdrop } from '../backdrop/Backdrop';
import { loadedLayers } from '../backdrop/sceneArt';
import { CAVE_SCENE, caveKey } from './caveArt';

/**
 * The Cave Run's cave: a smooth painting (scripts/art/paint_cave.py) with the `cave` environment's
 * drips and drifting crystal light, plus a ceiling of stalactites along the top of the screen,
 * all scrolling as the hero runs. The treasure chamber warms a little at the end; the light there
 * comes mostly from the stones' own glows.
 */
export class CaveBackdrop {
  private readonly backdrop: Backdrop;
  private readonly ceiling: Phaser.GameObjects.TileSprite;
  private readonly warmth: Phaser.GameObjects.Rectangle;

  constructor(
    private readonly scene: Phaser.Scene,
    /** Where the hero's feet are. */
    readonly floorY: number,
    freeze = false,
  ) {
    const { width: W, height: H } = scene.scale.gameSize;
    this.backdrop = new Backdrop(scene, 'cave', undefined, freeze, CAVE_SCENE);
    this.backdrop.layout(W, H, floorY);
    const image = scene.textures.getFrame(caveKey('ceiling'));
    const scale = this.backdrop.pictureScale;
    this.ceiling = scene.add
      .tileSprite(0, 0, W, image.height * scale, caveKey('ceiling'))
      .setOrigin(0)
      .setTileScale(scale)
      .setDepth(-22);
    this.ceiling.tilePositionY = 0.5; // see Backdrop.placePicture
    // Warm light in the treasure chamber, off until the run is won.
    this.warmth = scene.add
      .rectangle(0, 0, W, H, 0xffa040, 0)
      .setOrigin(0)
      .setBlendMode(Phaser.BlendModes.ADD)
      .setDepth(-21);
  }

  /** Design px per pixel of the painted floor. */
  get floorScale(): number {
    return this.backdrop.pictureScale;
  }

  /** Painted layers in use (exposed to tests). */
  get paintedLayers(): string[] {
    return [...loadedLayers(this.scene.textures, CAVE_SCENE), 'ceiling'];
  }

  /** Scrolls by `px`: the floor moves with the hero, the ceiling nearly as fast, the rest slower. */
  scroll(px: number): void {
    // Backdrop.scroll moves its ground 0.3 design px per unit.
    this.backdrop.scroll(px / 0.3);
    this.ceiling.tilePositionX += (px * 0.8) / this.ceiling.tileScaleX;
  }

  /** Lights the treasure chamber. */
  lightChamber(): void {
    this.scene.tweens.add({ targets: this.warmth, fillAlpha: 0.04, duration: 600 });
  }
}
