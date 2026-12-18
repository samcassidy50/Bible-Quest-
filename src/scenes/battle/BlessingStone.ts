import Phaser from 'phaser';
import { ITEMS, RUNES, type RuneId } from '../../core/battle/runes';
import { runeIcon } from '../runeIcon';
import { addGlow } from '../fx/light';
import { tweenAsync } from '../util';

/** How long the stone waits for a tap before an arrow bounces over it. */
export const STONE_HINT_MS = 3000;
const GEM = 72;
/** Where the gem's centre rests: a little below the ground line, so it sits in the ground. */
const REST_Y = -GEM / 2 + 16;

/** The warm gold a treasure stone glows with. */
const TREASURE_GLOW = 0xf4c95d;

/** What a stone holds: a blessing (shown as its gem) or a trial's treasure (shown as its icon). */
export type StoneContent =
  { kind: 'blessing'; rune: RuneId } | { kind: 'treasure'; id: string; icon: string };

/** `0xrrggbb` as the `r,g,b` string the soft-light painter wants. */
const rgbOf = (c: number) => `${(c >> 16) & 0xff},${(c >> 8) & 0xff},${c & 0xff}`;

/**
 * The blessing a first win awards, left on the ground where the last foe fell (or lying on the
 * treasure chamber's floor after a Cave Run): a small glowing stone that pulses until the player
 * taps it. Tapping it lifts the gem to the middle of the screen, where its card opens.
 */
export class BlessingStone extends Phaser.GameObjects.Container {
  readonly content: StoneContent;
  /** The blessing it holds, or null for a treasure. */
  readonly rune: RuneId | null;
  /** The blessing kind or treasure id (test hooks and tap targets). */
  readonly key: string;
  /** The tappable area, larger than the gem so small fingers find it. */
  readonly hit: Phaser.GameObjects.Zone;
  private readonly gem: Phaser.GameObjects.Container;
  private readonly glow: Phaser.GameObjects.Image;
  private arrow?: Phaser.GameObjects.Triangle;
  private sparkleTimer?: Phaser.Time.TimerEvent;
  private picked = false;
  /** The glow's resting brightness (softer for a treasure). */
  private readonly glowAlpha: number;
  private sparkles = 0;
  private hintTimer?: Phaser.Time.TimerEvent;
  private resolveWait?: () => void;

  constructor(
    scene: Phaser.Scene,
    x: number,
    groundY: number,
    content: RuneId | StoneContent,
    /** False under ?freeze: no looping pulse, sparkles or arrow bounce. */
    private readonly animate: boolean,
  ) {
    super(scene, x, groundY);
    this.content = typeof content === 'string' ? { kind: 'blessing', rune: content } : content;
    const c = this.content;
    this.rune = c.kind === 'blessing' ? c.rune : null;
    this.key = c.kind === 'blessing' ? c.rune : c.id;
    this.glowAlpha = c.kind === 'blessing' ? 1 : 0.7;
    // A blessing glows in its item's colour; a treasure has a smaller, softer gold glow.
    this.glow =
      c.kind === 'blessing'
        ? addGlow(scene, 0, REST_Y, GEM * 3.2, 1, { rgb: rgbOf(ITEMS[RUNES[c.rune].item].color) })
        : addGlow(scene, 0, REST_Y, GEM * 1.8, this.glowAlpha, { rgb: rgbOf(TREASURE_GLOW) });
    this.gem =
      c.kind === 'blessing'
        ? runeIcon(scene, 0, REST_Y, GEM, RUNES[c.rune].item, c.rune, false)
        : scene.add.container(0, REST_Y, [
            scene.add.text(0, 0, c.icon, { fontSize: `${GEM * 0.8}px` }).setOrigin(0.5),
          ]);
    this.hit = scene.add.zone(0, REST_Y, GEM * 2.4, GEM * 2.4).setInteractive();
    // Taps count from the moment it appears, even while it is still falling.
    this.hit.once('pointerdown', () => this.take());
    this.add([this.glow, this.gem, this.hit]);
    this.setDepth(40);
    scene.add.existing(this);
  }

  /** Falls from where the foe stood and bounces to rest, then starts to pulse. */
  async drop(): Promise<void> {
    this.gem.y = this.glow.y = REST_Y - 160;
    this.glow.setAlpha(0);
    await tweenAsync(this.scene, {
      targets: [this.gem, this.glow],
      y: REST_Y,
      duration: 650,
      ease: 'Bounce.out',
    });
    this.glow.setAlpha(this.glowAlpha);
    if (!this.animate) return;
    this.scene.tweens.add({
      targets: this.glow,
      scale: this.glow.scale * 1.3,
      alpha: this.glowAlpha * 0.45,
      duration: 650,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
    this.sparkleTimer = this.scene.time.addEvent({
      delay: 260,
      loop: true,
      callback: () => this.sparkle(),
    });
  }

  /**
   * Resolves once the stone is tapped (at once if it already was), or after `autoMs` when given
   * (autoplay in tests). Emits `hint` when the arrow appears.
   */
  waitForTap(autoMs?: number): Promise<void> {
    if (this.picked) return Promise.resolve();
    return new Promise((resolve) => {
      this.resolveWait = resolve;
      this.hintTimer?.remove();
      this.hintTimer = this.scene.time.delayedCall(STONE_HINT_MS, () => this.showArrow());
      if (autoMs !== undefined) this.scene.time.delayedCall(autoMs, () => this.take());
    });
  }

  private take(): void {
    if (this.picked) return;
    this.picked = true;
    this.hintTimer?.remove();
    this.resolveWait?.();
  }

  get hintShown(): boolean {
    return !!this.arrow;
  }

  /** The gem rises to the middle of the screen and grows, where the blessing card takes over. */
  async pickUp(): Promise<void> {
    this.sparkleTimer?.remove();
    this.scene.tweens.killTweensOf([this.glow, this.gem]);
    this.arrow?.destroy();
    this.hit.disableInteractive();
    const { width: W, height: H } = this.scene.scale.gameSize;
    await tweenAsync(this.scene, {
      targets: this,
      x: W / 2,
      y: H / 2 - REST_Y,
      duration: 450,
      ease: 'Quad.inOut',
    });
    await tweenAsync(this.scene, {
      targets: this,
      scale: 2,
      alpha: 0,
      duration: 200,
      ease: 'Quad.in',
    });
    this.destroy();
  }

  private showArrow(): void {
    if (this.picked || this.arrow) return;
    const top = REST_Y - GEM / 2 - 34;
    this.arrow = this.scene.add
      .triangle(0, top, 0, 0, 36, 0, 18, 26, 0xffe08a)
      .setStrokeStyle(4, 0x4a2c12);
    this.add(this.arrow);
    if (this.animate) {
      this.scene.tweens.add({
        targets: this.arrow,
        y: top - 16,
        duration: 380,
        yoyo: true,
        repeat: -1,
        ease: 'Sine.inOut',
      });
    }
    this.emit('hint');
  }

  private sparkle(): void {
    // Golden-angle steps spread the sparkles round the gem without randomness.
    const a = this.sparkles++ * 2.39996;
    const r = GEM * 0.45;
    const s = this.scene.add
      .star(Math.cos(a) * r, REST_Y + Math.sin(a) * r, 4, 2, 6, 0xffffff)
      .setAlpha(0.9);
    this.addAt(s, 2);
    void tweenAsync(this.scene, {
      targets: s,
      y: s.y - 28,
      alpha: 0,
      angle: 90,
      duration: 700,
      ease: 'Quad.out',
    }).then(() => s.destroy());
  }
}
