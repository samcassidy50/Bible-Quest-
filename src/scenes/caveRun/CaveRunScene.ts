import Phaser from 'phaser';
import { getTrial } from '../../content';
import {
  CaveRun,
  CLEAR_MOVE,
  SLOW_HOLD,
  type CaveQuestion,
  type RunEvent,
} from '../../core/caveRun/caveRun';
import type { Trial } from '../../core/caveRun/trial';
import type { DebugParams } from '../../core/debugParams';
import { READING_SPEEDS, recordTrialWin } from '../../core/progress/progress';
import { createNarration, type Narration } from '../../services/narration';
import { progress } from '../../services/progress';
import { readSafeAreaInsets, toGameInsets, type Insets } from '../../services/safeArea';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import { COLOR } from '../battle/actionInfo';
import { HERO_SCALE, HeroSprite } from '../hero/HeroSprite';
import { Button } from '../ui/Button';
import { pixelBox, PIXEL_INK, UI } from '../ui/pixelUi';
import { FONT_READ, FONT_TITLE, tweenAsync, wait } from '../util';
import { CaveBackdrop } from './CaveBackdrop';
import { CaveCard } from './CaveCard';
import { Obstacle } from './Obstacle';

/** How fast the floor scrolls between obstacles (px per ms of play). */
const RUN_SPEED = 0.38;

/**
 * The Cave Run (docs/DESIGN.md §2.7). Renders the run that core/caveRun decides: the hero runs,
 * each obstacle brings a question and comes closer while it is up, and the hero clears it (slash,
 * jump or roll) or stumbles and loses a heart. The run ends in the treasure chamber or out of
 * hearts. All rules live in CaveRun; this scene draws and forwards taps.
 */
export class CaveRunScene extends Phaser.Scene {
  private debug!: DebugParams;
  private trial!: Trial;
  private run!: CaveRun;
  private insets: Insets = { top: 0, right: 0, bottom: 0, left: 0 };
  private backdrop!: CaveBackdrop;
  private hero!: HeroSprite;
  private heroX = 0;
  private floorY = 0;
  private obstacle?: Obstacle;
  private card?: CaveCard;
  private hearts: Phaser.GameObjects.Text[] = [];
  private gems!: Phaser.GameObjects.Text;
  /** The time bar along the bottom: drains while a question is up. */
  private timeBar!: Phaser.GameObjects.Graphics;
  private timeLabel!: Phaser.GameObjects.Text;
  private quit?: Button;
  private endButtons = new Map<string, Button>();
  private voice?: Narration;
  private timeScale = 1;
  private attempt = 0;
  /** After a win: the reward found (first win only), and whether it was the first. */
  private reward: string | null = null;
  private firstWin: boolean | null = null;

  constructor() {
    super('caverun');
  }

  init(data: { attempt?: number }): void {
    this.attempt = data.attempt ?? 0;
  }

  create(): void {
    this.debug = this.registry.get('debug') as DebugParams;
    this.timeScale = (this.registry.get('timeScale') as number | undefined) ?? 1;
    this.tweens.timeScale = this.timeScale;
    this.time.timeScale = this.timeScale;
    this.obstacle = undefined;
    this.card = undefined;
    this.hearts = [];
    this.endButtons = new Map();
    this.reward = null;
    this.firstWin = null;

    this.trial = getTrial(
      (this.registry.get('trialId') as string | undefined) ?? this.debug.encounter,
    );
    const settings = progress.save.settings;
    const seed = ((this.registry.get('seed') as number) + this.attempt * 7919) >>> 0;
    this.run = new CaveRun({
      questions: this.trial.questions,
      seed,
      slowMode: settings.caveSlow,
    });

    const { width: W, height: H } = this.scale.gameSize;
    this.insets = toGameInsets(readSafeAreaInsets(), W, this.scale.displaySize.width);
    this.floorY = Math.round(H * 0.82);
    this.heroX = Math.round(this.insets.left + Math.max(170, W * 0.2));
    this.backdrop = new CaveBackdrop(this, this.floorY);
    this.hero = new HeroSprite(this, this.heroX, this.floorY).setDepth(10);
    this.hero.frozen = this.debug.freeze;
    this.hero.loop('run');

    if (settings.readQuestions) {
      const narration = createNarration({
        enabled: !this.debug.narrationOff && !this.debug.fast,
        wait: (ms) => wait(this, ms),
        rate: READING_SPEEDS[settings.readingSpeed],
      });
      this.voice = narration;
      this.events.once('shutdown', () => narration.stop());
    } else this.voice = undefined;

    this.buildHud(W);
    this.cameras.main.fadeIn(250, 10, 6, 16);
    updateTestState({ ready: true, scene: 'caverun', battle: null, scripture: null });
    this.sync();
  }

  update(_t: number, delta: number): void {
    if (this.run.done) return;
    const ms = delta * this.timeScale;
    const before = this.run.phase;
    const events = this.run.tick(ms);
    // The floor moves while the hero runs; it stops while a slow-mode obstacle waits.
    const waiting = before === 'question' && this.run.phase === 'question' && this.holding();
    if (!this.debug.freeze && !waiting) {
      const speed = before === 'question' ? this.approachSpeed() : RUN_SPEED;
      this.backdrop.scroll(ms * speed);
    }
    this.placeObstacle();
    this.drawTimeBar();
    for (const e of events) this.onEvent(e);
    if (before === 'question' || events.length > 0) this.sync();
  }

  // ── Run events ─────────────────────────────────────────────────────────────

  private onEvent(e: RunEvent): void {
    switch (e.type) {
      case 'question':
        this.showQuestion(e.question);
        break;
      case 'correct':
        void this.clear(e.question);
        break;
      case 'wrong':
        void this.stumble(e.chosen);
        break;
      case 'timeout':
        void this.stumble(null);
        break;
      case 'running':
        this.hero.loop('run');
        break;
      case 'won':
        void this.treasure();
        break;
      case 'lost':
        void this.outOfHearts();
        break;
    }
  }

  private showQuestion(q: CaveQuestion): void {
    const { width: W } = this.scale.gameSize;
    this.obstacle = new Obstacle(this, W + 100, this.floorY, q.obstacle);
    this.card = new CaveCard(this, this.insets.top + 76, q, (i) => this.answer(i));
    void this.card.slideIn().then(() => this.sync());
    this.voice?.stop();
    void this.voice?.speak(q.prompt);
    if (this.debug.autoAnswer) {
      const pick =
        this.debug.autoAnswer === 'correct'
          ? q.answerIndex
          : (q.answerIndex + 1) % q.choices.length;
      this.time.delayedCall(700, () => this.card?.choose(pick));
    }
  }

  private answer(index: number): void {
    this.voice?.stop();
    for (const e of this.run.answer(index)) this.onEvent(e);
    this.sync();
  }

  /** A right answer: the hero slashes the rock, jumps the pit or rolls under the beam. */
  private async clear(q: CaveQuestion): Promise<void> {
    sfx.play('poweredUp');
    this.hero.loop('run');
    this.card?.reveal(q.answerIndex);
    void this.dismissCard(250);
    const obstacle = this.obstacle;
    this.obstacle = undefined;
    const move = CLEAR_MOVE[q.obstacle];
    if (move === 'slash') {
      await this.hero.act('slash', (ev) => {
        if (ev === 'swing') sfx.play('swing');
        if (ev === 'impact') {
          sfx.play('slam');
          void obstacle?.vanish(true);
        }
      });
      this.hero.loop('run');
      return;
    }
    // Jump and roll have no art yet: the run frames, moved by tweens.
    sfx.play('swingLight');
    const pass = this.passBy(obstacle);
    if (move === 'jump') {
      await tweenAsync(this, {
        targets: this.hero,
        y: this.floorY - 150,
        duration: 320,
        ease: 'Sine.out',
        yoyo: true,
      });
    } else {
      this.hero.setTint(0xd8c8ff);
      await tweenAsync(this, {
        targets: this.hero,
        scaleY: HERO_SCALE * 0.45,
        duration: 180,
        ease: 'Quad.out',
        hold: 320,
        yoyo: true,
      });
      this.hero.clearTint();
    }
    this.hero.setY(this.floorY);
    await pass;
  }

  /** A wrong answer or time ran out: the right answer shows, and the hero stumbles (gently). */
  private async stumble(chosen: number | null): Promise<void> {
    sfx.play('wrong');
    this.card?.reveal(chosen);
    this.popHeart(this.run.hearts);
    if (!this.debug.freeze) this.cameras.main.shake(160, 0.004);
    void this.dismissCard(this.run.tuning.hitMs * 0.75);
    const obstacle = this.obstacle;
    this.obstacle = undefined;
    await this.hero.act('hurt');
    if (!this.run.done) this.hero.loop('run');
    await this.passBy(obstacle);
  }

  /** The obstacle slides past the hero and fades out. */
  private async passBy(obstacle?: Obstacle): Promise<void> {
    if (!obstacle) return;
    const fade = obstacle.vanish(false);
    await tweenAsync(this, {
      targets: obstacle,
      x: this.heroX - 220,
      duration: 500,
      ease: 'Linear',
    });
    await fade;
  }

  private async dismissCard(afterMs: number): Promise<void> {
    const card = this.card;
    if (!card) return;
    await wait(this, afterMs);
    if (this.card === card) this.card = undefined;
    await card.slideOut();
    this.sync();
  }

  // ── Endings ────────────────────────────────────────────────────────────────

  /** Five right answers: the hero runs into the treasure chamber and opens the chest. */
  private async treasure(): Promise<void> {
    const r = recordTrialWin(progress.save, this.trial.id);
    progress.update(() => r.save);
    this.firstWin = r.firstWin;
    this.reward = r.firstWin ? this.trial.reward.id : null;
    this.quit?.destroy();
    this.quit = undefined;
    this.sync();

    const { width: W } = this.scale.gameSize;
    this.backdrop.lightChamber();
    const chestX = Math.round(W * 0.64);
    const chest = this.drawChest(chestX);
    this.hero.loop('run');
    await tweenAsync(this, {
      targets: this.hero,
      x: chestX - 110,
      duration: 900,
      ease: 'Sine.out',
    });
    this.hero.loop('idle');
    sfx.play('victory');
    await tweenAsync(this, { targets: chest.lid, y: chest.lid.y - 26, angle: -18, duration: 300 });
    const gem = this.add
      .text(chestX, this.floorY - 60, this.trial.reward.icon, { fontSize: '56px' })
      .setOrigin(0.5)
      .setDepth(9);
    await tweenAsync(this, { targets: gem, y: this.floorY - 170, duration: 500, ease: 'Back.out' });
    void this.hero.act('victory');

    const name = this.trial.reward.name;
    this.endPanel(
      'Treasure found!',
      r.firstWin
        ? `You found the ${name}! It is yours to keep.`
        : `You already have the ${name}. Well run!`,
      [
        { key: 'map', label: 'Back to map', fill: COLOR.correct, onTap: () => this.toMap() },
        { key: 'retry', label: 'Run again', fill: 0x8e6bd8, onTap: () => this.again() },
      ],
    );
  }

  /** No hearts left: a gentle end and a free retry. */
  private async outOfHearts(): Promise<void> {
    this.quit?.destroy();
    this.quit = undefined;
    sfx.play('calm');
    this.hero.loop('idle');
    this.sync();
    await wait(this, 300);
    this.endPanel('Out of hearts', 'The cave will wait for you. Try again any time!', [
      { key: 'retry', label: 'Try again', fill: COLOR.correct, onTap: () => this.again() },
      { key: 'map', label: 'Back to map', fill: 0x8e6bd8, onTap: () => this.toMap() },
    ]);
  }

  /** A plain chest for now (a mimic comes later): a box, gold bands and a lid that opens. */
  private drawChest(x: number): { lid: Phaser.GameObjects.Graphics } {
    const y = this.floorY;
    const box = this.add.graphics().setDepth(8);
    box.fillStyle(0x000000, 0.3).fillEllipse(x, y + 2, 150, 18);
    box.fillStyle(0x7a4a1e, 1).fillRect(x - 70, y - 70, 140, 70);
    box
      .fillStyle(0xe6b84a, 1)
      .fillRect(x - 70, y - 70, 140, 8)
      .fillRect(x - 8, y - 70, 16, 70);
    box.fillStyle(0x3a2410, 1).fillRect(x - 6, y - 50, 12, 14);
    const lid = this.add.graphics({ x: x - 70, y: y - 70 }).setDepth(10);
    lid.fillStyle(0x8b5a24, 1).fillRoundedRect(0, -40, 140, 40, { tl: 20, tr: 20, bl: 0, br: 0 });
    lid.fillStyle(0xe6b84a, 1).fillRect(62, -40, 16, 40);
    return { lid };
  }

  private endPanel(
    title: string,
    body: string,
    buttons: { key: string; label: string; fill: number; onTap: () => void }[],
  ): void {
    const { width: W } = this.scale.gameSize;
    const pw = Math.min(W - 48, 640);
    const ph = 230;
    const cy = this.insets.top + 40 + ph / 2;
    const c = this.add.container(W / 2, cy).setDepth(120);
    c.add(pixelBox(this, UI.panel, 0, 0, pw, ph));
    c.add(
      this.add
        .text(0, -ph / 2 + 26, title, {
          fontFamily: FONT_TITLE,
          fontSize: '38px',
          fontStyle: 'bold',
          color: PIXEL_INK,
        })
        .setOrigin(0.5, 0),
    );
    c.add(
      this.add
        .text(0, -14, body, {
          fontFamily: FONT_READ,
          fontSize: '24px',
          color: PIXEL_INK,
          align: 'center',
          wordWrap: { width: pw - 60 },
        })
        .setOrigin(0.5, 0),
    );
    buttons.forEach((b, i) => {
      const btn = new Button(this, (i - (buttons.length - 1) / 2) * 250, ph / 2 - 52, {
        width: 230,
        height: 70,
        radius: 35,
        label: b.label,
        fontSize: 24,
        fill: b.fill,
        onTap: b.onTap,
      });
      c.add(btn);
      this.endButtons.set(b.key, btn);
    });
    this.sync();
  }

  private toMap(): void {
    this.registry.set('mapId', 'genesis');
    this.scene.start('map');
  }

  private again(): void {
    this.scene.restart({ attempt: this.attempt + 1 });
  }

  // ── HUD ──────────────────────────────────────────────────────────────────

  private buildHud(W: number): void {
    this.timeBar = this.add.graphics().setDepth(110);
    this.timeLabel = this.add
      .text(0, 0, '', {
        fontFamily: FONT_READ,
        fontSize: '20px',
        fontStyle: 'bold',
        color: '#fdf6e3',
        stroke: '#1d1838',
        strokeThickness: 4,
      })
      .setOrigin(0, 0.5)
      .setDepth(111);
    this.drawTimeBar();
    const top = this.insets.top + 34;
    for (let i = 0; i < this.run.tuning.hearts; i++) {
      this.hearts.push(
        this.add
          .text(this.insets.left + 40 + i * 52, top, '❤️', { fontSize: '38px' })
          .setOrigin(0.5)
          .setDepth(110),
      );
    }
    this.gems = this.add
      .text(W - this.insets.right - 190, top, '', {
        fontFamily: FONT_READ,
        fontSize: '28px',
        fontStyle: 'bold',
        color: '#f4c95d',
        stroke: '#1d1838',
        strokeThickness: 5,
      })
      .setOrigin(1, 0.5)
      .setDepth(110);
    this.quit = new Button(this, W - this.insets.right - 24 - 70, top, {
      width: 140,
      height: 56,
      radius: 28,
      label: '‹ Leave',
      fontSize: 22,
      fill: 0x2a2350,
      onTap: () => this.toMap(),
    }).setDepth(110);
  }

  /** A heart empties (index = hearts left). */
  private popHeart(index: number): void {
    const h = this.hearts[index];
    if (!h) return;
    h.setText('🤍').setAlpha(0.6);
    this.tweens.add({ targets: h, scale: 1.4, duration: 140, yoyo: true });
  }

  /** Time left on the current question, 1 (full) to 0; null with none up or in slow mode. */
  private timeFraction(): number | null {
    const left = this.run.timeLeftMs;
    return left === null ? null : left / this.run.tuning.questionMs;
  }

  /**
   * The time bar along the bottom of the screen: full when an obstacle appears, empty as it
   * reaches the hero, and red for the last quarter. In slow mode it stays full and says so.
   */
  private drawTimeBar(): void {
    const { width: W, height: H } = this.scale.gameSize;
    const g = this.timeBar.clear();
    const asking = this.run.phase === 'question';
    this.timeLabel.setVisible(asking);
    if (!asking) return;
    const left = this.insets.left + 24;
    const right = W - this.insets.right - 24;
    const h = 18;
    const y = H - this.insets.bottom - 18 - h;
    const k = this.timeFraction();
    const fill = k === null ? 1 : k;
    g.fillStyle(0x0b0712, 0.75).fillRoundedRect(left - 4, y - 4, right - left + 8, h + 8, 10);
    const color = k === null ? 0x8e6bd8 : k > 0.25 ? COLOR.gold : COLOR.wrong;
    if (fill > 0) g.fillStyle(color, 1).fillRoundedRect(left, y, (right - left) * fill, h, 7);
    this.timeLabel
      .setPosition(left + 10, y - 20)
      .setText(k === null ? 'Slow mode: take your time' : '⏳');
  }

  // ── Obstacle position ──────────────────────────────────────────────────────

  /** Where an obstacle starts (off the right edge) and where it meets the hero. */
  private track(): { from: number; to: number } {
    const { width: W } = this.scale.gameSize;
    return { from: W + 100, to: this.heroX + 90 };
  }

  /** px per ms the obstacle approaches; the floor scrolls with it, so it sits on the floor. */
  private approachSpeed(): number {
    const { from, to } = this.track();
    return (from - to) / this.run.tuning.questionMs;
  }

  private holding(): boolean {
    return this.run.slowMode && this.run.timeLeftMs === null && this.run.obstacleProgress > 0;
  }

  private placeObstacle(): void {
    if (!this.obstacle || this.run.phase !== 'question') return;
    const { from, to } = this.track();
    this.obstacle.x = from + (to - from) * this.run.obstacleProgress;
    if (this.holding() && this.run.obstacleProgress >= SLOW_HOLD - 1e-6) this.hero.loop('idle');
  }

  // ── Test hooks ─────────────────────────────────────────────────────────────

  private sync(): void {
    const { width, height } = this.scale.gameSize;
    const run = this.run;
    this.gems?.setText(`💎 ${run.correct} / ${run.tuning.correctToWin}`);
    const targets: Record<string, { x: number; y: number }> = {};
    const card = this.card;
    if (
      card &&
      run.phase === 'question' &&
      Math.abs(card.y - (this.insets.top + 76 + card.cardH / 2)) < 2
    )
      card.buttons.forEach((b, i) => {
        targets[`answer:${i}`] = { x: Math.round(card.x + b.x), y: Math.round(card.y + b.y) };
      });
    if (this.quit) targets['quit'] = { x: Math.round(this.quit.x), y: Math.round(this.quit.y) };
    for (const [k, b] of this.endButtons) {
      const c = b.parentContainer;
      targets[k] = { x: Math.round((c?.x ?? 0) + b.x), y: Math.round((c?.y ?? 0) + b.y) };
    }
    const q = run.phase === 'question' ? run.current : null;
    updateTestState({
      gameWidth: width,
      gameHeight: height,
      targets,
      busy: run.phase !== 'question' && !run.done,
      caveRun: {
        trial: this.trial.id,
        phase: run.phase,
        hearts: run.hearts,
        maxHearts: run.tuning.hearts,
        correctCount: run.correct,
        toWin: run.tuning.correctToWin,
        streak: run.streak,
        asked: [...run.asked],
        question: q
          ? { id: q.id, prompt: q.prompt, answerIndex: q.answerIndex, choices: q.choices.length }
          : null,
        obstacle: run.current?.obstacle ?? null,
        obstacleProgress: run.obstacleProgress,
        timeLeft: this.timeFraction(),
        slowMode: run.slowMode,
        reward: this.reward,
        firstWin: this.firstWin,
        ended: this.endButtons.size > 0,
      },
    });
  }
}
