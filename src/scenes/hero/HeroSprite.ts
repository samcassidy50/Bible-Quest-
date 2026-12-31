import Phaser from 'phaser';
import { BLADE_GLOW, bladeTip, glowPulse, sparkInterval } from '../../core/anim/bladeGlow';
import { eventsBetween, frameAt, localTime, type Clip } from '../../core/anim/clip';
import { BOY_BLADE_TIPS, GIRL_BLADE_TIPS, type BladeTips } from '../../core/anim/heroBlade';
import { HERO_CLIPS, type HeroClipName } from '../../core/anim/heroClips';
import { HERO_FRAMES, HERO_SHEET, type HeroFrame } from '../../core/anim/heroSheet';
import { HERO_GIRL_SHEET } from '../../core/anim/heroGirlSheet';
import { releaseHand, WHIRL_LIFT, whirlHand } from '../../core/anim/slingHands';
import type { DebugParams } from '../../core/debugParams';
import type { HeroKind } from '../../core/progress/progress';
import { createRng, type Rng } from '../../core/rng';
import { progress } from '../../services/progress';
import { updateTestState } from '../../services/testHooks';
import { GOLD_RGB, glowTexture } from '../fx/light';
import heroSheetUrl from '../../assets/hero/hero-smooth.png';
import heroGirlSheetUrl from '../../assets/hero/hero-girl-smooth.png';
import heroBladeUrl from '../../assets/hero/hero-blade.png';
import heroGirlBladeUrl from '../../assets/hero/hero-girl-blade.png';

export const HERO_TEXTURE = 'hero';
export const HERO_GIRL_TEXTURE = 'hero-girl';

/**
 * Each hero's sheet: same frames in the same order (HERO_FRAMES), own cell size and origin.
 * The layouts are in native pixels (the pixel sheet, heroSheet.ts); the sheets the game draws
 * are SMOOTH_DENSITY× larger (process_hero.py), and the glow sheets stay native size.
 */
interface SheetLayout {
  frameWidth: number;
  frameHeight: number;
  originX: number;
  originY: number;
}
/**
 * Each hero's glow sheet (scripts/art/paint_blade_glow.py) has the hero sheet's exact cells: the
 * same frame of it, drawn on top with an additive blend, lights up only the sword.
 */
interface BladeSheet {
  texture: string;
  url: string;
  tips: BladeTips;
}
const SHEETS: Record<
  HeroKind,
  { texture: string; url: string; layout: SheetLayout; blade: BladeSheet }
> = {
  boy: {
    texture: HERO_TEXTURE,
    url: heroSheetUrl,
    layout: HERO_SHEET,
    blade: { texture: 'hero-blade', url: heroBladeUrl, tips: BOY_BLADE_TIPS },
  },
  girl: {
    texture: HERO_GIRL_TEXTURE,
    url: heroGirlSheetUrl,
    layout: HERO_GIRL_SHEET,
    blade: { texture: 'hero-girl-blade', url: heroGirlBladeUrl, tips: GIRL_BLADE_TIPS },
  },
};

/** Smooth sheet pixels per native hero pixel: the sprite draws its texture this much smaller. */
const SMOOTH_DENSITY = 3;
/** The old pixel-art sheets, read from the dev server only (`?heroArt=pixel`; not bundled). */
const PIXEL_URLS: Record<HeroKind, string> = {
  boy: `${import.meta.env.BASE_URL}src/assets/hero/hero.png`,
  girl: `${import.meta.env.BASE_URL}src/assets/hero/hero-girl.png`,
};

/** Whether this run draws the old pixel-art heroes (dev server only, for comparison). */
export function pixelHeroArt(debug: DebugParams | undefined): boolean {
  return import.meta.env.DEV && debug?.heroArt === 'pixel';
}
/** Clips that swing the sword: the glow leaves a trail of sparks while they play. */
const SWINGS = new Set<string>(['slash', 'slashPowered', 'jab']);
const SPARK_COLORS = [0xfff1b8, 0xffd36b, 0xffc04a] as const;

/** The hero to draw: `?hero=` (dev), else the player's choice, else the boy. */
export function currentHero(scene: Phaser.Scene): HeroKind {
  const debug = scene.registry.get('debug') as DebugParams | undefined;
  return debug?.hero ?? progress.save.settings.hero ?? 'boy';
}
/** Native pixels → design pixels. The standing hero is 64 px tall natively, 192 on screen. */
export const HERO_SCALE = 3;

/** Queues the hero sheets on a loader (call from a scene's preload); `pixel`: pixelHeroArt. */
export function loadHeroSheet(load: Phaser.Loader.LoaderPlugin, pixel = false): void {
  for (const [kind, { texture, url, layout, blade }] of Object.entries(SHEETS) as [
    HeroKind,
    (typeof SHEETS)[HeroKind],
  ][]) {
    const native = { frameWidth: layout.frameWidth, frameHeight: layout.frameHeight };
    const k = pixel ? 1 : SMOOTH_DENSITY;
    const cell = { frameWidth: native.frameWidth * k, frameHeight: native.frameHeight * k };
    load.spritesheet(texture, pixel ? PIXEL_URLS[kind] : url, cell);
    load.spritesheet(blade.texture, blade.url, native);
  }
}

/**
 * The smooth heroes are filtered smoothly (the default). The old pixel sheets (`?heroArt=pixel`)
 * stay crisp when scaled up (call once the sheets have loaded).
 */
export function useNearestFilter(textures: Phaser.Textures.TextureManager, pixel = false): void {
  if (!pixel) return;
  for (const { texture, blade } of Object.values(SHEETS)) {
    textures.get(texture).setFilter(Phaser.Textures.FilterMode.NEAREST);
    textures.get(blade.texture).setFilter(Phaser.Textures.FilterMode.NEAREST);
  }
}

/**
 * The hero: an original shepherd drawn from AI-drafted strips (art/hero-raw/), shown smooth (the
 * strips' own shading at 3× native size) and played frame by frame from core/anim clips. Origin
 * is at the feet; faces right.
 */
export class HeroSprite extends Phaser.GameObjects.Sprite {
  private clip: Clip<HeroFrame> = HERO_CLIPS.idle;
  private time = 0;
  private base: HeroClipName = 'idle';
  private finish?: () => void;
  private onEvent?: (name: string) => void;
  /** Soft halo behind the hero during the powered attack (a plain game object, no FX pipeline). */
  private halo?: Phaser.GameObjects.Image;
  /**
   * The sword glow after a right answer: the same frame from the glow sheet, laid over the hero
   * (the hero's own art never changes). `bladeLevel` fades it in and out (0-1).
   */
  private blade?: Phaser.GameObjects.Sprite;
  private bladeOn = false;
  private bladeLevel = 0;
  private bladeFade?: Phaser.Tweens.Tween;
  private glowClock = 0;
  private sparkClock = 0;
  private sparks = 0;
  private afterimages = 0;
  private readonly sparkRng: Rng = createRng(0x5eed);
  private frameName: HeroFrame = 'idle_0';
  /** Loops stay on their first frame (?freeze=1 screenshots); one-shots still play. */
  frozen = false;
  /** Every clip started, oldest first (exposed to tests). */
  readonly history: string[] = [];

  /** Which hero this sprite draws. */
  readonly kind: HeroKind;
  /** Texture pixels per native hero pixel: SMOOTH_DENSITY, or 1 with `?heroArt=pixel`. */
  private readonly density: number;

  constructor(scene: Phaser.Scene, x: number, y: number, kind: HeroKind = currentHero(scene)) {
    const { texture, layout } = SHEETS[kind];
    super(scene, x, y, texture, HERO_FRAMES.idle_0);
    this.kind = kind;
    const pixel = pixelHeroArt(scene.registry.get('debug') as DebugParams | undefined);
    this.density = pixel ? 1 : SMOOTH_DENSITY;
    this.setOrigin(layout.originX / layout.frameWidth, (layout.originY + 1) / layout.frameHeight);
    updateTestState({ heroSkin: kind });
    this.setScale(HERO_SCALE);
    scene.events.on(Phaser.Scenes.Events.UPDATE, this.onUpdate, this);
    this.once(Phaser.GameObjects.Events.DESTROY, () => {
      scene.events.off(Phaser.Scenes.Events.UPDATE, this.onUpdate, this);
      this.setPowerGlow(false);
      this.bladeFade?.stop();
      this.blade?.destroy();
      this.blade = undefined;
      if (this.bladeOn) updateTestState({ heroBladeGlow: false });
      this.finish?.();
    });
    scene.add.existing(this);
  }

  get currentClip(): string {
    return this.clip.name;
  }

  /**
   * Scale in native hero pixels (HERO_SCALE = the battle size), whatever the texture's density:
   * the smooth sheets are drawn `density`× smaller, so callers never need to know about them.
   */
  override setScale(x: number, y: number = x): this {
    return super.setScale(x / this.density, y / this.density);
  }

  /** The scale in native hero pixels (what setScale was given). */
  private get nativeScaleX(): number {
    return this.scaleX * this.density;
  }

  private get nativeScaleY(): number {
    return this.scaleY * this.density;
  }

  /** Switches the looping base animation (idle or run) and starts it now. */
  loop(name: 'idle' | 'run'): void {
    this.base = name;
    if (this.clip.name !== name) this.start(HERO_CLIPS[name]);
  }

  /**
   * Plays a one-shot clip. `onEvent` receives events such as "impact". Resolves when the clip
   * ends (then returns to the base loop unless the clip holds its last frame).
   * Any events not reached are still delivered if the clip is interrupted, so hits always land.
   */
  act(name: HeroClipName, onEvent?: (name: string) => void): Promise<void> {
    const clip: Clip<HeroFrame> = HERO_CLIPS[name];
    if (clip.loop) {
      this.loop(name as 'idle' | 'run');
      return Promise.resolve();
    }
    return new Promise((resolve) => {
      this.start(clip, onEvent, resolve);
    });
  }

  /** Shows one frame of a clip without ticking (animation viewer contact sheets). */
  showFrame(name: HeroClipName, t: number): void {
    this.clip = HERO_CLIPS[name];
    this.time = t;
    this.frozen = true;
    this.scene.events.off(Phaser.Scenes.Events.UPDATE, this.onUpdate, this);
    this.showHeroFrame(frameAt(this.clip, t));
  }

  /** Whether the sword is lit (or still fading in). */
  get bladeGlowing(): boolean {
    return this.bladeOn;
  }

  /**
   * Lights the sword (a right answer) or lets it fade out (after the strike lands). The glow
   * pulses gently and drips sparks from the tip; a swing leaves a trail of them.
   */
  setBladeGlow(on: boolean): void {
    if (on === this.bladeOn) return;
    this.bladeOn = on;
    updateTestState({ heroBladeGlow: on });
    if (on && !this.blade) this.blade = this.makeBlade();
    this.bladeFade?.stop();
    this.bladeFade = this.scene.tweens.add({
      targets: this,
      bladeLevel: on ? 1 : 0,
      duration: on ? BLADE_GLOW.fadeInMs : BLADE_GLOW.fadeOutMs,
      ease: on ? 'Quad.out' : 'Quad.in',
      onComplete: () => {
        if (this.bladeOn) return;
        this.blade?.destroy();
        this.blade = undefined;
      },
    });
  }

  private makeBlade(): Phaser.GameObjects.Sprite {
    const { blade: sheet } = SHEETS[this.kind];
    const blade = this.scene.add
      .sprite(this.x, this.y, sheet.texture, HERO_FRAMES[this.frameName])
      .setOrigin(this.originX, this.originY)
      .setBlendMode(Phaser.BlendModes.ADD)
      .setAlpha(0);
    // Just above the hero, in the fighter's container when it has one.
    const box = this.parentContainer;
    if (box) box.addAt(blade, box.getIndex(this) + 1);
    else this.scene.children.moveAbove(blade, this);
    return blade;
  }

  /** Keeps the glow on the hero's frame and spot, pulses it, and lets sparks fly from the tip. */
  private followBlade(dt: number): void {
    const blade = this.blade;
    if (!blade) return;
    this.glowClock += dt;
    const pulse = this.frozen ? BLADE_GLOW.pulseMax : glowPulse(this.glowClock);
    blade
      .setPosition(this.x, this.y)
      // The glow sheet is native size, under the smooth sheet's density.
      .setScale(this.nativeScaleX, this.nativeScaleY)
      .setFrame(HERO_FRAMES[this.frameName])
      .setVisible(this.visible)
      .setAlpha(this.alpha * this.bladeLevel * pulse);

    if (!this.bladeOn || this.frozen || this.bladeLevel < 0.5) return;
    this.sparkClock += dt;
    const every = sparkInterval(SWINGS.has(this.clip.name));
    while (this.sparkClock >= every) {
      this.sparkClock -= every;
      this.spark();
    }
  }

  /** One gold spark at the sword tip that drifts up and fades. */
  private spark(): void {
    const { blade: sheet } = SHEETS[this.kind];
    const tip = bladeTip(sheet.tips, this.frameName, this.nativeScaleX, this.nativeScaleY);
    const rng = this.sparkRng;
    const s = Math.abs(this.nativeScaleY);
    const size = s * (rng.next() < 0.3 ? 2 : 1);
    const x = this.x + tip.x + (rng.next() - 0.5) * 3 * s;
    const y = this.y + tip.y + (rng.next() - 0.5) * 3 * s;
    const color = SPARK_COLORS[rng.int(0, SPARK_COLORS.length - 1)];
    const spark = this.scene.add
      .rectangle(x, y, size, size, color)
      .setBlendMode(Phaser.BlendModes.ADD);
    // Above the glow, in the fighter's container when it has one.
    const box = this.parentContainer;
    if (box) box.addAt(spark, box.getIndex(this.blade ?? this) + 1);
    this.sparks++;
    updateTestState({ heroBladeSparks: this.sparks });
    this.scene.tweens.add({
      targets: spark,
      y: y - BLADE_GLOW.sparkRise * s * (0.5 + rng.next()),
      x: x + (rng.next() - 0.5) * 4 * s,
      alpha: 0,
      scale: 0.4,
      duration: BLADE_GLOW.sparkLifeMs,
      ease: 'Quad.out',
      onComplete: () => spark.destroy(),
    });
  }

  /** Where the sword tip is on screen while the hero shows `frame` (default: the current one). */
  tipAt(frame: HeroFrame = this.frameName): { x: number; y: number } {
    const { tips } = SHEETS[this.kind].blade;
    const tip = bladeTip(tips, frame, this.nativeScaleX, this.nativeScaleY);
    const at = new Phaser.Math.Vector2(this.x + tip.x, this.y + tip.y);
    this.parentContainer?.getWorldTransformMatrix().transformPoint(at.x, at.y, at);
    return { x: at.x, y: at.y };
  }

  /** Leaves a golden afterimage of the hero where they are now, which fades behind them. */
  afterimage(): void {
    const m = this.getWorldTransformMatrix();
    const ghost = this.scene.add
      .sprite(m.tx, m.ty, this.texture.key, HERO_FRAMES[this.frameName])
      .setOrigin(this.originX, this.originY)
      .setScale(m.scaleX, m.scaleY)
      // Painted over, not added: added to a bright sky, gold turns white.
      .setTintFill(0xffc02e)
      .setAlpha(0.6)
      .setDepth(-1);
    this.afterimages++;
    updateTestState({ heroAfterimages: this.afterimages });
    this.scene.tweens.add({
      targets: ghost,
      alpha: 0,
      duration: 300,
      onComplete: () => ghost.destroy(),
    });
  }

  /** Where the throwing hand is now, from the hero's feet, in design pixels. */
  get slingHand(): { x: number; y: number } {
    return this.fromFeet(whirlHand(this.kind, this.frameName));
  }

  /** Where the hand lets the stone go, from the hero's feet, in design pixels. */
  get slingRelease(): { x: number; y: number } {
    return this.fromFeet(releaseHand(this.kind));
  }

  /** How far above the hand the sling circles, in design pixels. */
  get slingLift(): number {
    return WHIRL_LIFT * Math.abs(this.nativeScaleY);
  }

  private fromFeet([x, y]: readonly [number, number]): { x: number; y: number } {
    return { x: x * this.nativeScaleX, y: y * this.nativeScaleY };
  }

  face(dir: 1 | -1): void {
    this.setScale(Math.abs(this.nativeScaleX) * dir, this.nativeScaleY);
  }

  private start(
    clip: Clip<HeroFrame>,
    onEvent?: (name: string) => void,
    finish?: () => void,
  ): void {
    this.flushPrevious();
    this.clip = clip;
    this.time = 0;
    this.onEvent = onEvent;
    this.finish = finish;
    this.setPowerGlow(clip.name === 'slashPowered');
    this.showHeroFrame(frameAt(clip, 0));
    this.history.push(clip.name);
    if (this.history.length > 30) this.history.shift();
  }

  private showHeroFrame(frame: HeroFrame): void {
    this.frameName = frame;
    this.setFrame(HERO_FRAMES[frame]);
  }

  /** Delivers outstanding events and resolves the clip being replaced. */
  private flushPrevious(): void {
    if (!this.clip.loop) {
      for (const e of eventsBetween(this.clip, this.time, this.clip.duration)) this.onEvent?.(e);
    }
    const done = this.finish;
    this.finish = undefined;
    this.onEvent = undefined;
    done?.();
  }

  /** A warm halo while the powered attack plays. Drawn as an additive circle, not a Phaser FX. */
  private setPowerGlow(on: boolean): void {
    if (on && !this.halo) {
      const halo = this.scene.add
        .image(0, 0, glowTexture(this.scene.textures, GOLD_RGB))
        .setBlendMode(Phaser.BlendModes.ADD);
      // The sprite lives inside the fighter's containers; sit just behind it in the same one.
      const box = this.parentContainer;
      if (box) box.addAt(halo, Math.max(0, box.getIndex(this)));
      else this.scene.children.moveBelow(halo, this);
      this.halo = halo;
      this.followHalo();
    }
    if (!on && this.halo) {
      this.halo.destroy();
      this.halo = undefined;
    }
  }

  private followHalo(): void {
    // The glow texture is 256 px; about 1.6 hero heights across, so it fades well clear of the hero.
    this.halo
      ?.setPosition(this.x, this.y - 32 * this.nativeScaleY)
      .setScale((this.nativeScaleY / HERO_SCALE) * 1.15)
      .setAlpha(0.85);
  }

  private onUpdate(_t: number, delta: number): void {
    const dt = delta * this.scene.time.timeScale;
    const clip = this.clip;
    const before = this.time;
    if (!(clip.loop && this.frozen)) this.time += dt;

    if (!clip.loop) {
      for (const e of eventsBetween(clip, before, this.time)) this.onEvent?.(e);
    }
    this.showHeroFrame(frameAt(clip, this.time));
    this.followHalo();
    this.followBlade(dt);

    if (!clip.loop && localTime(clip, this.time) >= clip.duration) {
      const done = this.finish;
      this.finish = undefined;
      this.onEvent = undefined;
      if (!clip.hold) this.start(HERO_CLIPS[this.base]);
      done?.();
    }
  }
}
