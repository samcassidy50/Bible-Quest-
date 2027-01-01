import Phaser from 'phaser';
import type { HeroClipName } from '../../core/anim/heroClips';
import { HERO_SCALE, HeroSprite } from '../hero/HeroSprite';
import { HERO_SHEET } from '../../core/anim/heroSheet';
import { stopTweensOnDestroy, tweenAsync } from '../util';
import { addGlow, GOLD_RGB } from '../fx/light';
import {
  darkenSky,
  gale,
  gatherSparks,
  groundBlast,
  lightningStrike,
  powerBlast,
  SHOT_MS,
  rushTrail,
  splash,
  type Point,
} from '../fx/heavyFx';
import { DizzyStars } from '../fx/slingFx';
import type { FoeSpriteId } from '../../core/content/schema';
import { FOE_FAMILY } from '../../core/content/foeFamilies';
import { FoeSprite, type FoeAnim } from './FoeSprite';

/** Layers of the beam, outside in: width in px and colour. */
const BEAM_LAYERS = [
  [44, 0x7a1c0c],
  [36, 0xe8500c],
  [24, 0xfcb414],
  [11, 0xfff6c0],
] as const;

/** A flickering fire beam from `from` toward `to`, drawn `reach` (0..1) of the way there. */
function drawBeam(
  g: Phaser.GameObjects.Graphics,
  from: { x: number; y: number },
  to: { x: number; y: number },
  reach: number,
  width: number,
  time: number,
): void {
  g.clear();
  if (width <= 0 || reach <= 0) return;
  const dx = (to.x - from.x) * reach;
  const dy = (to.y - from.y) * reach;
  const length = Math.hypot(dx, dy) || 1;
  const nx = -dy / length;
  const ny = dx / length;
  const steps = 14;
  for (const [size, colour] of BEAM_LAYERS) {
    const edge = (side: 1 | -1) =>
      Array.from({ length: steps + 1 }, (_, i) => {
        const u = i / steps;
        const flicker = 1 + 0.22 * Math.sin(u * 17 - time * 9 + side * 1.7);
        const half = (size / 2) * width * flicker * (0.55 + 0.45 * u);
        return new Phaser.Math.Vector2(
          from.x + dx * u + nx * half * side,
          from.y + dy * u + ny * half * side,
        );
      });
    g.fillStyle(colour, 1);
    g.fillPoints([...edge(1), ...edge(-1).reverse()], true);
    g.fillCircle(from.x, from.y, size * 0.6 * width);
    g.fillCircle(from.x + dx, from.y + dy, size * 0.6 * width);
  }
}

/** How long a placeholder foe lunges before its blow lands. */
const PLACEHOLDER_STRIKE_MS = 180;

/**
 * Called once in an attack, when its blow is exactly `blowMs` away; the attack waits for it. The
 * battle shows the tap-to-block ring with it, and holds a quick attack back until it can be seen.
 */
export type Aim = (blowMs: number) => Promise<void>;
const noAim: Aim = () => Promise.resolve();

/**
 * A combatant on the field. The hero is the sprite (scenes/hero/HeroSprite.ts);
 * foes with a `sprite` use FoeSprite, the rest are placeholder shapes until their sprites land.
 * Origin is at the fighter's feet so both stand on the same ground line.
 */
export class Fighter extends Phaser.GameObjects.Container {
  readonly figure: Phaser.GameObjects.Container;
  readonly rig?: HeroSprite;
  readonly foeSprite?: FoeSprite;
  private shieldBubble?: Phaser.GameObjects.Arc;
  /** The light a foe gathers while it charges, until it strikes. */
  private aura?: Phaser.GameObjects.Image;
  private stars?: DizzyStars;
  /** The figure's own height scale: a placeholder's idle pulse always breathes from here. */
  private baseScaleY = 1;
  /** A placeholder foe's idle pulse, replaced (not stacked) each time it goes back to idle. */
  private pulse?: Phaser.Tweens.Tween;

  constructor(
    scene: Phaser.Scene,
    x: number,
    y: number,
    readonly kind: 'hero' | 'foe',
    color = 0x3b6fd8,
    size = 1,
    readonly spriteId?: FoeSpriteId,
  ) {
    super(scene, x, y);
    const sprite = spriteId;
    this.figure = scene.add.container(0, 0);
    this.add(this.figure);
    if (kind === 'hero') {
      this.rig = new HeroSprite(scene, 0, 0);
      this.figure.add(this.rig);
      this.figure.setScale(size);
      this.baseScaleY = size;
    } else if (sprite) {
      // Sprite foes pick their own scale from `size`.
      this.foeSprite = new FoeSprite(scene, sprite, size);
      this.figure.add(this.foeSprite);
    } else {
      this.drawFoe(color);
      this.figure.setScale(size);
      this.baseScaleY = size;
    }
    stopTweensOnDestroy(this, this.figure);
    scene.add.existing(this);
  }

  /** Height of the drawn figure, for placing HP bars and effects above it. */
  get figureHeight(): number {
    if (this.foeSprite) return this.foeSprite.bodyHeight;
    const h = this.rig ? HERO_SHEET.standingHeight * HERO_SCALE : 190;
    return h * this.baseScaleY;
  }

  private drawFoe(color: number): void {
    const g = this.scene.add.graphics();
    g.fillStyle(0x000000, 0.3).fillEllipse(0, 0, 140, 26);
    g.fillStyle(color, 0.55).fillCircle(0, -95, 92);
    g.fillStyle(color, 0.85).fillCircle(-18, -85, 70).fillCircle(26, -100, 62);
    g.fillStyle(color).fillCircle(0, -95, 58);
    // Dark outline and rim light so foes read clearly against any backdrop.
    g.lineStyle(5, 0x0b0816, 0.85).strokeCircle(0, -95, 92);
    g.lineStyle(3, 0xffffff, 0.35)
      .beginPath()
      .arc(0, -95, 86, Math.PI * 1.15, Math.PI * 1.6)
      .strokePath();
    g.fillStyle(0xff4d6d).fillEllipse(-22, -110, 22, 14).fillEllipse(14, -110, 22, 14); // eyes (facing left)
    g.fillStyle(0x0b0816).fillEllipse(-4, -72, 46, 14); // mouth
    this.figure.add(g);
  }

  /** Idle loop: the hero's breathing clip, or a gentle pulse for foes. */
  idle(): void {
    if (this.rig) {
      this.rig.loop('idle');
      return;
    }
    if (this.foeSprite) {
      this.foeSprite.idle();
      return;
    }
    // Moves and strikes cut the pulse off mid-breath, so restart it from the figure's own scale
    // (from the current one, the foe would grow a little with every attack).
    this.pulse?.stop();
    this.figure.scaleY = this.baseScaleY;
    this.pulse = this.scene.tweens.add({
      targets: this.figure,
      scaleY: this.baseScaleY * 1.04,
      duration: 1300,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
  }

  run(): void {
    this.rig?.loop('run');
  }

  stopRun(): void {
    this.rig?.loop('idle');
  }

  /** Plays a hero animation (no-op for foes). Resolves when it ends. */
  act(name: HeroClipName, onEvent?: (event: string) => void): Promise<void> {
    if (!this.rig) {
      onEvent?.('impact');
      return Promise.resolve();
    }
    return this.rig.act(name, onEvent);
  }

  /** How close the hero should stand to strike this foe without running into it. */
  get strikeDistance(): number {
    return Math.max(150, (this.foeSprite?.frontReach ?? 0) + 90);
  }

  /** How far from the hero this foe stops to attack, so its blow lands on the hero. */
  get attackDistance(): number {
    const sprite = this.foeSprite;
    return Math.max(150, sprite?.attackReach ?? (sprite?.frontReach ?? 0) + 70);
  }

  /** Stands a defeated sprite foe back up in its idle loop. */
  foeRevive(): void {
    this.foeSprite?.revive();
  }

  /** Plays a sprite foe's attack, hurt or death frames (no-op for placeholder foes). */
  foeAct(anim: Exclude<FoeAnim, 'idle'>, ms?: number): Promise<void> {
    // A hit makes a charged foe's light gutter for a moment.
    if (anim === 'hurt' && this.aura)
      this.scene.tweens.add({
        targets: this.aura,
        alpha: { from: this.aura.alpha, to: 0.2 },
        duration: 160,
        yoyo: true,
        hold: 160,
      });
    return this.foeSprite ? this.foeSprite.play(anim, ms) : Promise.resolve();
  }

  /** It sees the blow coming and puts up its guard (nothing for a foe without one). */
  foeGuard(): void {
    this.foeSprite?.guardUp();
  }

  /** The blow lands: on its guard, if that is up, or it is hurt. */
  foeStruck(): Promise<void> {
    return this.foeSprite?.guarded ? this.foeSprite.guardDown() : this.foeAct('hurt');
  }

  /**
   * Starts a foe walking across the field (-1 toward the hero, 1 back to its spot). Placeholder
   * foes just bob. Call `foeStop()` when it arrives.
   */
  foeMove(dir: 1 | -1): void {
    if (this.foeSprite) {
      this.foeSprite.move(dir);
      return;
    }
    this.scene.tweens.killTweensOf(this.figure);
    this.figure.y = 0;
    this.scene.tweens.add({ targets: this.figure, y: -14, duration: 150, yoyo: true, repeat: -1 });
  }

  foeStop(): void {
    if (this.foeSprite) {
      this.foeSprite.stop();
      return;
    }
    this.scene.tweens.killTweensOf(this.figure);
    this.figure.y = 0;
    this.idle();
  }

  /** How long after `foeStrike` starts its blow lands. */
  strikeMs(blow: 'attack' | 'trick' = 'attack'): number {
    return this.foeSprite?.impactMs(blow) ?? PLACEHOLDER_STRIKE_MS;
  }

  /**
   * Plays a foe's attack and calls `onImpact` on the frame where the blow lands (once, and at
   * the latest when the attack ends). `trick` is its second attack, if it has one. Placeholder foes
   * lunge a little and land halfway.
   */
  async foeStrike(onImpact: () => void, blow: 'attack' | 'trick' = 'attack'): Promise<void> {
    let landed = false;
    const land = () => {
      if (landed) return;
      landed = true;
      onImpact();
    };
    if (blow === 'trick' && this.foeSprite?.has('trick')) {
      await this.foeSprite.trick(land);
    } else if (this.foeSprite) {
      const impact = this.foeSprite.impactFrame;
      await this.foeSprite.play('attack', undefined, (k) => {
        if (k >= impact) land();
      });
    } else {
      await new Promise<void>((resolve) =>
        this.scene.tweens.add({
          targets: this.figure,
          x: -40,
          duration: PLACEHOLDER_STRIKE_MS,
          yoyo: true,
          ease: 'Quad.in',
          onYoyo: land,
          onComplete: () => resolve(),
        }),
      );
    }
    land();
  }

  /**
   * A charging foe's attack: it lowers its head where it stands, runs to `toX` and strikes
   * (calling `onImpact`), then tosses its horn. The caller walks it back.
   */
  async foeCharge(toX: number, onImpact: () => void, aim: Aim = noAim): Promise<void> {
    const foe = this.foeSprite;
    if (!foe) return;
    const hold = (frame: number, ms: number) => {
      foe.attackFrame(frame);
      return new Promise<void>((resolve) =>
        this.scene.tweens.addCounter({ duration: ms, onComplete: () => resolve() }),
      );
    };
    const runMs = Math.max(360, Math.abs(this.x - toX) * 0.8);
    foe.beginAttack();
    foe.attackFrame(1);
    await aim(130 + 380 + runMs);
    await hold(1, 130);
    await hold(2, 380);
    foe.gallop();
    await tweenAsync(this.scene, {
      targets: this,
      x: toX,
      duration: runMs,
      ease: 'Quad.in',
    });
    foe.attackFrame(5);
    onImpact();
    await hold(5, 180);
    await hold(6, 240);
    foe.stop();
  }

  /**
   * A beam foe's whole turn: it crouches, floats up, fires a beam at `target` (calling `onImpact`
   * when the beam reaches it) and floats back down. Its shadow stays on the ground underneath.
   */
  async foeBeam(target: Point, onImpact: () => void, aim: Aim = noAim): Promise<void> {
    const foe = this.foeSprite;
    const offset = foe?.beamOffset;
    if (!foe || !offset) return;
    const height = 190;
    const lift = (to: number, duration: number) =>
      tweenAsync(this.scene, { targets: foe.art, y: -to, duration, ease: 'Sine.inOut' });
    foe.pose(0);
    await lift(0, 300);
    foe.pose(1);
    await aim(450 + 250 + 180);
    await lift(height, 450);
    foe.pose(2);
    await lift(height + 8, 250);

    const from = { x: this.x + offset.x, y: this.y - height - 8 + offset.y };
    const beam = this.scene.add.graphics();
    const state = { reach: 0, width: 1, time: 0 };
    const draw = () => drawBeam(beam, from, target, state.reach, state.width, state.time);
    const run = (props: Partial<typeof state>, duration: number) =>
      tweenAsync(this.scene, { targets: state, ...props, duration, onUpdate: draw });
    await run({ reach: 1, time: 1 }, 180);
    onImpact();
    await run({ time: 4 }, 450);
    await run({ width: 0, time: 5 }, 180);
    beam.destroy();

    foe.idle();
    await lift(0, 500);
  }

  /**
   * A charged foe's heavy attack: it crouches as the sky darkens, lets go in its own style (calling
   * `onImpact` as the blow lands on `target`), then goes back to its spot.
   */
  async foeHeavy(target: Point, onImpact: () => void, aim: Aim = noAim): Promise<void> {
    const foe = this.foeSprite;
    const style = foe?.heavyStyle;
    if (!foe || !style) return;
    foe.beginHeavy();
    foe.heavyFrames([0]);
    const lightBack = darkenSky(this.scene, 500);
    await this.pause(200);
    if (style === 'ram' || style === 'leap' || style === 'crash')
      await this.heavyRush(foe, target, style, onImpact, lightBack, aim);
    else await this.heavyShot(foe, target, style, onImpact, lightBack, aim);
    foe.stop();
  }

  private pause(ms: number): Promise<void> {
    return new Promise((resolve) =>
      this.scene.tweens.addCounter({ duration: ms, onComplete: () => resolve() }),
    );
  }

  /** Moves the drawn body (and its light) to `x`, `up` px off the ground; its shadow stays below. */
  private async fly(x: number, up: number, duration: number, ease = 'Sine.inOut'): Promise<void> {
    const moves = [
      tweenAsync(this.scene, { targets: this, x, duration, ease }),
      tweenAsync(this.scene, { targets: this.foeSprite!.art, y: -up, duration, ease }),
    ];
    if (this.aura)
      moves.push(
        tweenAsync(this.scene, { targets: this.aura, y: this.auraY - up, duration, ease }),
      );
    await Promise.all(moves);
  }

  /** The heavy attack from a distance: it rises, then looses a bolt, a gale or a ball of power. */
  private async heavyShot(
    foe: FoeSprite,
    target: Point,
    style: 'bolt' | 'gale' | 'blast',
    onImpact: () => void,
    lightBack: () => void,
    aim: Aim,
  ): Promise<void> {
    const home = this.x;
    foe.heavyFrames([1]);
    // As high as fits under the fight's progress bar: it must stay in full view.
    const most = style === 'bolt' ? 150 : 40;
    const height = foe.floats
      ? Phaser.Math.Clamp(this.y - this.figureHeight * 1.12 - 70, 20, most)
      : 0;
    await aim(480 + (style === 'blast' ? 0 : 220) + SHOT_MS[style]);
    await this.fly(Math.min(home, target.x + 330 + foe.frontReach * 0.5), height, 480);
    const mouth = foe.heavyOffset;
    const from = { x: this.x + mouth.x, y: this.y - height + mouth.y };
    const roar = () => foe.heavyFrames([2, 3, 4], 80);
    if (style === 'blast') {
      await powerBlast(this.scene, from, target, this.y, foe.tint, roar, onImpact);
    } else {
      await this.pause(220); // hangs there for a moment before it lets go
      roar();
      const shoot = style === 'bolt' ? lightningStrike : gale;
      await shoot(this.scene, from, target, this.y, foe.tint, onImpact);
    }
    foe.heavyFrames([5]);
    lightBack();
    await this.pause(140);
    foe.heavyFrames([6]);
    await this.pause(160);
    foe.heavyFrames([7]);
    await this.fly(home, 0, 560);
  }

  /** The heavy attack at close quarters: a ram, a leap onto the hero, or a wave breaking over them. */
  private async heavyRush(
    foe: FoeSprite,
    target: Point,
    style: 'ram' | 'leap' | 'crash',
    onImpact: () => void,
    lightBack: () => void,
    aim: Aim,
  ): Promise<void> {
    const home = this.x;
    const toX = Math.min(home, target.x + this.attackDistance * (style === 'crash' ? 0.8 : 0.9));
    const ms = Math.max(260, Math.abs(home + 46 - toX) * (foe.charges ? 0.8 : 0.6));
    foe.heavyFrames([1]);
    await aim(380 + 160 + ms);
    await this.fly(home + 46, 0, 380); // draws back
    await this.pause(160);
    if (foe.charges) foe.gallop(true);
    else foe.heavyFrames([2, 3], 70);
    const fiery = this.spriteId && FOE_FAMILY[this.spriteId] === 'fire';
    const trail = style === 'crash' ? 0xd8f4ff : fiery ? foe.tint.line : undefined;
    rushTrail(this.scene, this.x, toX, this.y, this.figureHeight, ms, foe.tint, trail);
    if (style === 'leap') {
      const mid = (this.x + toX) / 2;
      await this.fly(mid, 90, ms * 0.55, 'Sine.out');
      await this.fly(toX, 0, ms * 0.45, 'Quad.in');
    } else {
      // A wave swells as it comes.
      if (style === 'crash')
        this.scene.tweens.add({ targets: this.figure, scale: 1.55, duration: ms, ease: 'Quad.in' });
      await this.fly(toX, 0, ms, 'Quad.in');
    }
    foe.heavyFrames([4]);
    if (style === 'crash') splash(this.scene, target.x + 30, this.y, foe.tint);
    groundBlast(this.scene, target.x + 20, target.y, this.y, foe.tint);
    onImpact();
    await this.pause(260);
    foe.heavyFrames([5]);
    lightBack();
    if (style === 'crash')
      this.scene.tweens.add({ targets: this.figure, scale: 1, duration: 420, ease: 'Sine.out' });
    await this.pause(260);
    foe.heavyFrames([6]);
    await this.pause(160);
    foe.heavyFrames([7]);
    this.foeMove(1);
    await tweenAsync(this.scene, {
      targets: this,
      x: home,
      duration: Math.max(300, Math.abs(home - toX) * 0.85),
      ease: 'Sine.inOut',
    });
  }

  get foeAnimHistory(): string[] {
    return this.foeSprite ? [...this.foeSprite.history] : [];
  }

  face(dir: 1 | -1): void {
    this.rig?.face(dir);
  }

  /** Keeps loops on their first frame for stable screenshots (?freeze=1). */
  setFrozen(frozen: boolean): void {
    if (this.rig) this.rig.frozen = frozen;
  }

  get animHistory(): string[] {
    return this.rig ? [...this.rig.history] : [];
  }

  setShield(blocks: number): void {
    if (blocks > 0 && !this.shieldBubble) {
      this.shieldBubble = this.scene.add
        .circle(0, -100, 120, 0x5dade2, 0.18)
        .setStrokeStyle(4, 0x85c1e9, 0.8);
      this.addAt(this.shieldBubble, 0);
    }
    this.shieldBubble?.setVisible(blocks > 0);
  }

  /**
   * A foe gathers its strength while a golden light grows around it, and holds it until its next
   * turn: in its own charging art, or trembling if it has none.
   */
  async foePowerUp(): Promise<void> {
    this.setCharged(true);
    if (this.aura) {
      const alpha = this.aura.alpha;
      this.aura.setAlpha(0);
      this.scene.tweens.add({ targets: this.aura, alpha, duration: 600 });
    }
    if (this.foeSprite?.hasHeavy) {
      gatherSparks(this.scene, this.x, this.y + this.auraY, 900, this.foeSprite.tint);
      await this.foeSprite.powerUp();
      return;
    }
    await tweenAsync(this.scene, {
      targets: this.figure,
      x: 7,
      duration: 45,
      yoyo: true,
      repeat: 7,
    });
    this.figure.x = 0;
  }

  /** The middle of the drawn body, higher up for a foe that floats. */
  private get auraY(): number {
    return -this.figureHeight * (this.foeSprite?.floats ? 0.62 : 0.5);
  }

  /** Shows or drops the light around a foe that is ready to strike. */
  setCharged(charged: boolean): void {
    this.aura?.destroy();
    this.aura = undefined;
    if (!charged) return;
    const size = Math.max(260, this.figureHeight * 2);
    this.aura = addGlow(this.scene, 0, this.auraY, size, 0.75, {
      rgb: this.foeSprite?.hasHeavy ? this.foeSprite.tint.glow : GOLD_RGB,
    });
    this.addAt(this.aura, 0);
  }

  /** Stars circle the head of a foe the Sling has stunned (or a boss it has weakened). */
  setDizzy(dizzy: boolean, still = false): void {
    if (dizzy === Boolean(this.stars)) return;
    this.stars?.destroy();
    this.stars = undefined;
    if (!dizzy) return;
    const radius = Phaser.Math.Clamp(this.figureHeight * 0.3, 50, 90);
    this.stars = new DizzyStars(this.scene, 0, -this.figureHeight, radius, still);
    this.add(this.stars);
  }

  /** The Sling's stone breaks a charge: the light goes out and the foe drops to its plain look. */
  breakCharge(): void {
    this.setCharged(false);
    this.foeSprite?.dropCharge();
  }

  /** A stunned foe's turn: it only sways where it stands. */
  async sway(): Promise<void> {
    await tweenAsync(this.scene, {
      targets: this.figure,
      angle: { from: -5, to: 5 },
      duration: 170,
      yoyo: true,
      repeat: 1,
      ease: 'Sine.inOut',
    });
    this.figure.angle = 0;
  }
}
