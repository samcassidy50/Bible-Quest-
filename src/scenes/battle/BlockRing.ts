import Phaser from 'phaser';
import { TUNING } from '../../core/battle/tuning';
import { FONT_TITLE, stopTweensOnDestroy, tweenAsync } from '../util';

const TARGET_R = 92;
const START_R = 250;
const GOLD = 0xffd34d;
const PALE = 0xfff3c4;

/**
 * The tap-to-block ring (rules in core/battle/block.ts): a wide ring closes onto a fixed one around
 * the hero, and turns gold while a tap would be perfect. It runs on one tween, so it follows the
 * scene's time scale and stops while the Leave prompt is open.
 */
export class BlockRing extends Phaser.GameObjects.Container {
  private readonly ring: Phaser.GameObjects.Graphics;
  /** Time until (negative) or since the ring closed. */
  private offsetMs: number;
  private readonly leadMs: number;
  private tapped = false;

  constructor(scene: Phaser.Scene, x: number, y: number, leadMs: number, hint: boolean) {
    super(scene, x, y);
    this.leadMs = leadMs;
    this.offsetMs = -leadMs;
    this.ring = scene.add.graphics();
    this.add(this.ring);
    if (hint) {
      const label = scene.add
        .text(0, -TARGET_R - 44, 'Tap to block!', {
          fontFamily: FONT_TITLE,
          fontSize: '40px',
          fontStyle: 'bold',
          color: '#ffd34d',
          stroke: '#3a1d08',
          strokeThickness: 8,
        })
        .setOrigin(0.5);
      this.add(label);
    }
    this.setDepth(90);
    scene.add.existing(this);
    this.draw();
    stopTweensOnDestroy(this, this);
    scene.tweens.add({
      targets: this,
      offsetMs: TUNING.block.lateMs,
      duration: leadMs + TUNING.block.lateMs,
      onUpdate: () => this.draw(),
    });
  }

  /** Its one tap has not come yet. */
  get waiting(): boolean {
    return !this.tapped;
  }

  /** The first tap's timing (ms from the ring closing); null for any later tap. */
  tap(): number | null {
    if (this.tapped) return null;
    this.tapped = true;
    this.scene.tweens.killTweensOf(this);
    this.draw();
    return this.offsetMs;
  }

  /** Fades out where it stands; a tapped block also bursts outward. */
  async close(burst: boolean): Promise<void> {
    this.scene.tweens.killTweensOf(this);
    await tweenAsync(this.scene, {
      targets: this,
      alpha: 0,
      scale: burst ? 1.5 : 1,
      duration: 220,
      ease: 'Quad.out',
    });
    this.destroy();
  }

  private draw(): void {
    const togo = Phaser.Math.Clamp(-this.offsetMs / this.leadMs, 0, 1);
    const r = TARGET_R + (START_R - TARGET_R) * togo;
    const gold = Math.abs(this.offsetMs) <= TUNING.block.perfectMs;
    this.ring.clear();
    // Dark outlines keep both rings readable over bright backdrops.
    this.ring.lineStyle(14, 0x2a1605, 0.45).strokeCircle(0, 0, TARGET_R);
    this.ring.lineStyle(6, PALE, 0.9).strokeCircle(0, 0, TARGET_R);
    this.ring.lineStyle(gold ? 18 : 14, 0x2a1605, 0.45).strokeCircle(0, 0, r);
    this.ring.lineStyle(gold ? 12 : 8, gold ? GOLD : 0xffffff, 1).strokeCircle(0, 0, r);
  }
}
