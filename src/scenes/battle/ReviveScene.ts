import Phaser from 'phaser';
import { ANGEL_LINES } from '../../core/angel/angelLines';
import { REVIVE_PRAYER, prayerTap } from '../../core/content/prayer';
import type { DebugParams } from '../../core/debugParams';
import { READING_SPEEDS } from '../../core/progress/progress';
import { angelClip, createNarration, type Narration } from '../../services/narration';
import { progress } from '../../services/progress';
import { updateTestState, type RevivePhraseRead } from '../../services/testHooks';
import { sfx } from '../../services/sfx';
import { FONT_TITLE, FONT_VERSE, tweenAsync, wait } from '../util';

/** Where the fallen hero stands on screen once the battle camera has zoomed in. */
export interface ReviveData {
  heroX: number;
  /** Screen y of the standing hero's head and feet. */
  heroTop: number;
  heroFeet: number;
  /** The hero rises to full life (the battle scene plays it). */
  onPrayed: () => Promise<void>;
  /** Prays each phrase without a tap (debug `?autoAnswer`). */
  autoPray: boolean;
  /**
   * Called once the hero has risen, in place of fading to the map (the intro prays with the
   * player and carries on). The prayer scene stops itself first.
   */
  onFinished?: () => void;
  /** Shows "Full of life again!" over the hero once risen (default true; the intro leaves it out). */
  cheer?: boolean;
  /**
   * The guardian angel's voice-over (the battle sets it, the intro has its own lines): she comforts
   * the hero, then reads each line of the prayer as it is prayed. `enabled` is false when
   * narration is off.
   */
  angel?: { enabled: boolean; rate: number };
  /** The angel's word of comfort before the prayer (default true; the intro has its own lines). */
  comfort?: boolean;
}

const DARK_KEY = 'revive-dark';
const GLOW_KEY = 'revive-glow';
const PRAYED = '#fff3c4';
const WAITING = '#b9ae95';

/**
 * Runs over the battle after the hero falls (docs/DESIGN.md §2.2): the screen goes black but for a
 * soft beam of light from the sky onto the hero, the player taps through the start of the Lord's
 * Prayer one phrase at a time, the hero rises at full life, and the game returns to the map.
 */
export class ReviveScene extends Phaser.Scene {
  private data_!: ReviveData;
  private lines: Phaser.GameObjects.Text[] = [];
  private prayed = 0;
  private ready = false;
  private revived = false;
  /** "Full of life again!" has been shown. */
  private cheered = false;
  private pulse?: Phaser.Tweens.Tween;
  private hint?: Phaser.GameObjects.Text;
  private voice?: Narration;
  private read: RevivePhraseRead[] = [];
  /** Opened by `?scene=revive` on its own, not over a battle or the intro. */
  private standalone = false;

  constructor() {
    super('revive');
  }

  create(data?: ReviveData): void {
    this.standalone = !data?.onPrayed;
    this.data_ = data?.onPrayed ? data : this.preview();
    data = this.data_;
    this.lines = [];
    this.read = [];
    this.prayed = 0;
    this.ready = false;
    this.revived = false;
    this.cheered = false;
    const timeScale = (this.registry.get('timeScale') as number | undefined) ?? 1;
    this.tweens.timeScale = timeScale;
    this.time.timeScale = timeScale;

    const { width: W, height: H } = this.scale.gameSize;
    this.paintLight(W, H);
    const dark = this.add.image(0, 0, DARK_KEY).setOrigin(0).setAlpha(0);
    const glow = this.add
      .image(0, 0, GLOW_KEY)
      .setOrigin(0)
      .setAlpha(0)
      .setBlendMode(Phaser.BlendModes.ADD);
    // A tap on a phrase already prayed reads it again; any other tap prays the next phrase.
    this.add
      .zone(0, 0, W, H)
      .setOrigin(0)
      .setInteractive()
      .on('pointerdown', (p: Phaser.Input.Pointer) => this.tap(p.x, p.y, glow));

    // The prayer sits in the dark to the right of the hero, one phrase per line.
    const colX = (data.heroX + W) / 2 + 20;
    const step = 58;
    const top = H / 2 - ((REVIVE_PRAYER.phrases.length - 1) * step) / 2;
    const heading = this.add
      .text(colX, top - 86, '🙏 Pray', {
        fontFamily: FONT_TITLE,
        fontSize: '30px',
        color: '#f4c95d',
      })
      .setOrigin(0.5)
      .setAlpha(0);
    REVIVE_PRAYER.phrases.forEach((phrase, i) => {
      const t = this.add
        .text(colX, top + i * step, phrase, {
          fontFamily: FONT_VERSE,
          fontSize: '36px',
          color: WAITING,
        })
        .setOrigin(0.5)
        .setAlpha(0);
      this.lines.push(t);
    });
    const ref = this.add
      .text(colX, top + REVIVE_PRAYER.phrases.length * step + 10, REVIVE_PRAYER.reference, {
        fontFamily: FONT_TITLE,
        fontSize: '20px',
        color: '#8f8570',
      })
      .setOrigin(0.5)
      .setAlpha(0);
    this.hint = this.add
      .text(colX, H - 48, 'Tap to pray each line', {
        fontFamily: FONT_TITLE,
        fontSize: '22px',
        color: '#8f8570',
      })
      .setOrigin(0.5)
      .setAlpha(0);

    this.voice = data.angel
      ? createNarration({
          enabled: data.angel.enabled,
          wait: (ms) => wait(this, ms),
          rate: data.angel.rate,
        })
      : undefined;
    this.events.once('shutdown', () => {
      this.voice?.stop();
      updateTestState({ revive: null });
    });
    this.sync();
    void this.begin(dark, glow, [heading, ref, this.hint, ...this.lines]);
  }

  private async begin(
    dark: Phaser.GameObjects.Image,
    glow: Phaser.GameObjects.Image,
    words: Phaser.GameObjects.Text[],
  ): Promise<void> {
    // Darkness falls everywhere but the beam; then the prayer fades in.
    await Promise.all([
      tweenAsync(this, { targets: dark, alpha: 1, duration: 900 }),
      tweenAsync(this, { targets: glow, alpha: 0.25, duration: 1400, delay: 300 }),
    ]);
    await tweenAsync(this, { targets: words, alpha: 1, duration: 500 });
    for (const l of this.lines) l.setAlpha(0.45);
    await this.comfort();
    this.ready = true;
    this.pulseNext();
    this.sync();
    if (this.data_.autoPray) this.autoPray(glow);
  }

  /**
   * `?scene=revive` on its own (dev and e2e): the prayer over an empty stage, voiced as in battle,
   * then on to the map.
   */
  private preview(): ReviveData {
    const { width: W, height: H } = this.scale.gameSize;
    const debug = this.registry.get('debug') as DebugParams;
    const settings = progress.save.settings;
    return {
      heroX: W * 0.28,
      heroTop: H * 0.32,
      heroFeet: H * 0.78,
      autoPray: debug.autoAnswer !== undefined,
      angel: {
        enabled: settings.narration && !debug.narrationOff && !debug.fast,
        rate: READING_SPEEDS[settings.readingSpeed],
      },
      onPrayed: () => wait(this, 300),
    };
  }

  /** The angel's word of comfort, shown as a caption while it is spoken (silent when narration is off). */
  private async comfort(): Promise<void> {
    const text = ANGEL_LINES.comfort;
    if (!this.voice || !text || this.data_.comfort === false) return;
    const { width: W } = this.scale.gameSize;
    const caption = this.add
      .text(this.hint?.x ?? W / 2, 56, `“${text}”`, {
        fontFamily: FONT_VERSE,
        fontSize: '26px',
        fontStyle: 'italic',
        color: '#fff3c4',
        align: 'center',
        wordWrap: { width: Math.min(W - 80, 620), useAdvancedWrap: true },
      })
      .setOrigin(0.5, 0)
      .setAlpha(0);
    await tweenAsync(this, { targets: caption, alpha: 1, duration: 300 });
    if (this.data_.angel?.enabled) await this.voice.speak(text, angelClip(text));
    void tweenAsync(this, { targets: caption, alpha: 0, duration: 500 });
  }

  /** The angel reads one line of the prayer aloud (just that line: any line still playing stops). */
  private readAloud(index: number): void {
    const text = REVIVE_PRAYER.phrases[index];
    if (!text) return;
    const voiced = !!this.voice && !!this.data_.angel?.enabled;
    const clip = voiced ? angelClip(text) : undefined;
    this.read = [...this.read, { line: index, clip: clip?.url ?? null }];
    this.sync();
    if (!voiced) return;
    this.voice!.stop();
    void this.voice!.speak(text, clip);
  }

  /** Routes a tap: the phrase under the finger is read again if prayed, otherwise the next is prayed. */
  private tap(x: number, y: number, glow: Phaser.GameObjects.Image): void {
    if (this.revived) return;
    const hit = this.lines.findIndex((l) => l.getBounds().contains(x, y));
    const action = prayerTap(this.prayed, hit < 0 ? null : hit, this.lines.length);
    if (action?.kind === 'replay') this.readAloud(action.line);
    else if (action?.kind === 'pray') void this.pray(glow);
  }

  private autoPray(glow: Phaser.GameObjects.Image): void {
    this.time.delayedCall(500, () => {
      void this.pray(glow);
      if (this.prayed < this.lines.length) this.autoPray(glow);
    });
  }

  /** The next phrase lights up, the angel reads it, and the beam grows a little brighter. */
  private async pray(glow: Phaser.GameObjects.Image): Promise<void> {
    if (!this.ready || this.prayed >= this.lines.length) return;
    const line = this.lines[this.prayed]!;
    this.prayed++;
    this.pulse?.stop();
    this.hint?.setVisible(false);
    line.setColor(PRAYED).setAlpha(1).setScale(1);
    sfx.play('calm');
    this.readAloud(this.prayed - 1);
    const last = this.prayed === this.lines.length;
    void tweenAsync(this, {
      targets: glow,
      alpha: 0.25 + 0.12 * this.prayed,
      duration: 400,
    });
    this.sync();
    if (!last) {
      this.pulseNext();
      return;
    }
    this.ready = false;
    await wait(this, 500);
    await this.rise(glow);
  }

  private pulseNext(): void {
    const next = this.lines[this.prayed];
    if (!next) return;
    next.setAlpha(0.9);
    this.pulse = this.tweens.add({
      targets: next,
      alpha: 0.55,
      scale: 1.04,
      duration: 700,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
  }

  /** The light pours down, the hero gets up at full life, then the screen fades to the map. */
  private async rise(glow: Phaser.GameObjects.Image): Promise<void> {
    void tweenAsync(this, { targets: glow, alpha: 1, duration: 600 });
    await this.data_.onPrayed();
    this.revived = true;
    this.sync();
    if (this.data_.cheer === false) await wait(this, 600);
    else await this.cheer();
    const finished = this.data_.onFinished;
    if (finished) {
      await tweenAsync(this, { targets: this.children.list, alpha: 0, duration: 600 });
      this.scene.stop();
      finished();
      return;
    }
    this.cameras.main.fadeOut(700, 0, 0, 0);
    await wait(this, 800);
    this.scene.stop('battle');
    this.scene.start('map');
  }

  /** "Full of life again!" rises over the hero and stays a moment. */
  private async cheer(): Promise<void> {
    const { width: W } = this.scale.gameSize;
    const words = this.add
      .text(this.data_.heroX, this.data_.heroTop - 40, 'Full of life again!', {
        fontFamily: FONT_TITLE,
        fontSize: '40px',
        color: '#f4c95d',
        stroke: '#3a1d08',
        strokeThickness: 6,
      })
      .setOrigin(0.5)
      .setAlpha(0);
    // Keep it on screen however near the edge the hero stands.
    words.setX(Phaser.Math.Clamp(words.x, words.width / 2 + 20, W - words.width / 2 - 20));
    this.cheered = true;
    this.sync();
    await tweenAsync(this, { targets: words, alpha: 1, y: words.y - 16, duration: 400 });
    await wait(this, 1400);
  }

  /**
   * Paints the darkness with a soft beam cut out of it, and the warm glow drawn on top of the beam.
   * Edges are softened by stacking faint layers (canvas blur filters don't work on iOS Safari).
   */
  private paintLight(W: number, H: number): void {
    const { heroX, heroTop, heroFeet } = this.data_;
    const figure = heroFeet - heroTop;
    const topHalf = Math.max(24, W * 0.03);
    const footHalf = figure * 0.45;
    const beam = (ctx: CanvasRenderingContext2D, k: number) => {
      ctx.beginPath();
      ctx.moveTo(heroX - topHalf * k, 0);
      ctx.lineTo(heroX + topHalf * k, 0);
      ctx.lineTo(heroX + footHalf * k, heroFeet + 8);
      ctx.lineTo(heroX - footHalf * k, heroFeet + 8);
      ctx.closePath();
      ctx.fill();
    };
    const pool = (ctx: CanvasRenderingContext2D, rgb: string, a: number) => {
      const rx = footHalf * 1.6;
      const ry = Math.max(14, figure * 0.09);
      ctx.save();
      ctx.translate(heroX, heroFeet + 4);
      ctx.scale(1, ry / rx);
      const g = ctx.createRadialGradient(0, 0, 0, 0, 0, rx);
      g.addColorStop(0, `rgba(${rgb},${a})`);
      g.addColorStop(1, `rgba(${rgb},0)`);
      ctx.fillStyle = g;
      ctx.fillRect(-rx, -rx, rx * 2, rx * 2);
      ctx.restore();
    };
    const LAYERS = 14;

    for (const key of [DARK_KEY, GLOW_KEY]) {
      if (this.textures.exists(key)) this.textures.remove(key);
    }
    const dark = this.textures.createCanvas(DARK_KEY, W, H)!;
    const d = dark.getContext();
    d.fillStyle = '#000';
    d.fillRect(0, 0, W, H);
    d.globalCompositeOperation = 'destination-out';
    d.fillStyle = 'rgba(0,0,0,0.07)';
    for (let i = 0; i < LAYERS; i++) beam(d, 1.6 - (i / LAYERS) * 1.0);
    pool(d, '0,0,0', 0.55);
    dark.refresh();

    const glow = this.textures.createCanvas(GLOW_KEY, W, H)!;
    const g = glow.getContext();
    g.fillStyle = 'rgba(255,230,160,0.035)';
    for (let i = 0; i < LAYERS; i++) beam(g, 1.4 - (i / LAYERS) * 0.9);
    pool(g, '255,230,160', 0.35);
    glow.refresh();
  }

  private sync(): void {
    const targets: Record<string, { x: number; y: number }> = {};
    const next = this.lines[this.prayed];
    if (this.ready && next) targets['pray'] = { x: Math.round(next.x), y: Math.round(next.y) };
    if (!this.revived)
      this.lines.slice(0, this.prayed).forEach((l, i) => {
        targets[`line:${i}`] = { x: Math.round(l.x), y: Math.round(l.y) };
      });
    // On its own the scene also reports itself (over a battle or the intro, they do).
    const { width, height } = this.scale.gameSize;
    const own = this.standalone
      ? { ready: true, scene: 'revive', gameWidth: width, gameHeight: height }
      : {};
    updateTestState({
      ...own,
      targets,
      revive: {
        prayed: this.prayed,
        phrases: this.lines.length,
        ready: this.ready,
        revived: this.revived,
        cheered: this.cheered,
        read: this.read,
      },
    });
  }
}
