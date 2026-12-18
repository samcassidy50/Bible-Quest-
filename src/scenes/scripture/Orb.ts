import Phaser from 'phaser';
import { ORB_LIFETIME_MS } from '../../core/scripture/orbs';
import { addGlow, orbTexture, type OrbColors } from '../fx/light';
import { stopTweensOnDestroy } from '../util';

/** A plain orb of light that floats up while the verse is read; tap it for +1 energy (docs/DESIGN.md §2.6). */
export const ENERGY_COLOR = 0xf4b400;
/** The Breastplate's heal orb is red. */
export const HEAL_COLOR = 0xe8443a;

/** Soft light for each kind of orb, as `r,g,b` (see scenes/fx/light.ts). */
const ORB_LIGHT: Record<'energy' | 'heal', OrbColors & { aura: string }> = {
  energy: { heart: '255,253,240', body: '255,226,120', rim: '244,180,0', aura: '255,211,77' },
  heal: { heart: '255,246,244', body: '255,150,140', rim: '232,68,58', aura: '255,110,100' },
};

export class Orb extends Phaser.GameObjects.Container {
  private readonly glow: Phaser.GameObjects.Image;
  private readonly glints: Phaser.GameObjects.Image[];
  private floatTween?: Phaser.Tweens.Tween;
  private fadeTimer?: Phaser.Time.TimerEvent;
  private done = false;

  constructor(
    scene: Phaser.Scene,
    x: number,
    y: number,
    readonly id: string,
    onTap: (orb: Orb) => void,
    private readonly onExpire: (orb: Orb) => void,
    readonly kind: 'energy' | 'heal' = 'energy',
  ) {
    super(scene, x, y);
    const light = ORB_LIGHT[kind];
    // Light only, no icon: a soft aura, a glowing ball with a white-hot heart, and a slowly
    // turning star glint, all with soft edges like the beams and glows in scenes/fx/light.ts.
    this.glow = addGlow(scene, 0, 0, 190, 0.6, { rgb: light.aura });
    const body = scene.add.image(0, 0, orbTexture(scene.textures, light)).setDisplaySize(100, 100);
    this.glints = [0, 90].map((angle) =>
      addGlow(scene, 0, 0, 130, 0.75, { height: 12 }).setAngle(angle + 45),
    );
    const twinkle = addGlow(scene, -5, -6, 44, 0.9);
    // Generous invisible hit area (≥ 64 px on a phone).
    const hit = scene.add.circle(0, 0, 70, 0x000000, 0).setInteractive();
    hit.on('pointerdown', () => onTap(this));
    this.add([this.glow, body, ...this.glints, twinkle, hit]);
    stopTweensOnDestroy(this, [this.glow, ...this.glints]);
    this.setDepth(40).setScale(0);
    scene.add.existing(this);
  }

  /** Pops in, drifts upward for its lifetime, then fades and expires if not tapped. */
  appear(riseBy: number, lifetimeMs = ORB_LIFETIME_MS): void {
    this.scene.tweens.add({ targets: this, scale: 1, duration: 250, ease: 'Back.out' });
    this.scene.tweens.add({
      targets: this.glow,
      scale: this.glow.scaleX * 1.25,
      alpha: 0.3,
      duration: 600,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
    this.scene.tweens.add({ targets: this.glints, angle: '+=90', duration: 4000, repeat: -1 });
    this.scene.tweens.add({
      targets: this.glints,
      alpha: 0.35,
      duration: 900,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
    this.floatTween = this.scene.tweens.add({
      targets: this,
      y: this.y - riseBy,
      duration: lifetimeMs,
      ease: 'Sine.inOut',
    });
    this.fadeTimer = this.scene.time.delayedCall(lifetimeMs * 0.75, () => {
      if (this.done) return;
      this.scene.tweens.add({
        targets: this,
        alpha: 0,
        duration: lifetimeMs * 0.25,
        onComplete: () => {
          if (this.done) return;
          this.done = true;
          this.onExpire(this);
          this.destroy();
        },
      });
    });
  }

  /** Flies to the loadout slot (or the hero, for a heal orb) and disappears. */
  collectTo(x: number, y: number): Promise<void> {
    this.done = true;
    this.floatTween?.stop();
    this.fadeTimer?.remove();
    this.scene.tweens.killTweensOf(this);
    this.setAlpha(1);
    return new Promise((resolve) => {
      this.scene.tweens.add({
        targets: this,
        x,
        y,
        scale: 0.45,
        duration: 450,
        ease: 'Cubic.in',
        onComplete: () => {
          this.destroy();
          resolve();
        },
      });
    });
  }

  /** Removes the orb without expiring it (skip / replay). */
  discard(): void {
    this.done = true;
    this.fadeTimer?.remove();
    this.destroy();
  }
}
