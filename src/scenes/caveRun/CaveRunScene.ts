import Phaser from 'phaser';
import { getTrial, RUNE_SOURCES } from '../../content';
import { CaveRun, CLEAR_MOVE, type CaveQuestion, type RunEvent } from '../../core/caveRun/caveRun';
import type { Trial } from '../../core/caveRun/trial';
import type { DebugParams } from '../../core/debugParams';
import { READING_SPEEDS, recordTrialWin } from '../../core/progress/progress';
import { autoSetOnTrialWin } from '../../core/progress/runes';
import { hapticTap } from '../../services/haptics';
import { createNarration, lineClip, type Narration } from '../../services/narration';
import { progress } from '../../services/progress';
import { readSafeAreaInsets, toGameInsets, type Insets } from '../../services/safeArea';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import { COLOR } from '../battle/actionInfo';
import { BLESSING_CARD_MS, BlessingCard } from '../battle/BlessingCard';
import { BlessingStone, STONE_HINT_MS, type StoneContent } from '../battle/BlessingStone';
import { HeroSprite } from '../hero/HeroSprite';
import { heroNameLine } from '../hero/heroName';
import { BACK_FILL } from '../menus/menuFrame';
import { Button } from '../ui/Button';
import { PANEL_INK, panelBox } from '../ui/pixelUi';
import { FONT_READ, FONT_TITLE, tweenAsync, wait } from '../util';
import { CaveBackdrop } from './CaveBackdrop';
import { CaveCard } from './CaveCard';
import { CaveProgress } from './CaveProgress';
import { loadCaveArt } from './caveArt';
import { Obstacle } from './Obstacle';

/** How fast the hero runs past an obstacle once it is cleared (px per ms of play). */
const CLEAR_SPEED = 0.6;
/** The run pauses with the obstacle this far ahead of the hero while its question is up. */
const STOP_AHEAD = 380;
/** Where (ahead of the hero) the obstacle is when the hero clears it, or runs into it. */
const CLEAR_AT: Record<CaveQuestion['obstacle'], number> = { rock: 90, pit: 170, spikes: 175 };
const BUMP_AT: Record<CaveQuestion['obstacle'], number> = { rock: 70, pit: 0, spikes: 125 };

/**
 * The Cave Run (docs/DESIGN.md §2.7). Renders the run that core/caveRun decides: the hero runs,
 * and each obstacle stops in front of them while its question is up (the run pauses; a time bar
 * under the answers counts down). A right answer clears it (slash or jump); a wrong one ends
 * the run on a screen with the right answer. Five right answers reach the treasure chamber, where
 * on the first win the trial's treasure and blessings lie on the floor as stones to tap. All
 * rules live in CaveRun; this scene draws and forwards taps.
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
  /** The hero running into the obstacle after a miss (the end screen waits for it). */
  private bump: Promise<void> = Promise.resolve();
  /** The floor scrolls while this is true (the hero is running). */
  private scrolling = true;
  private card?: CaveCard;
  /** Right answers so far out of those needed. */
  private progressBar!: CaveProgress;
  private quit?: Button;
  private endButtons = new Map<string, Button>();
  private voice?: Narration;
  private timeScale = 1;
  private attempt = 0;
  /** After a win: the reward found (first win only), and whether it was the first. */
  private reward: string | null = null;
  private firstWin: boolean | null = null;
  /** Stones on the treasure chamber floor still waiting for a tap. */
  private stones: BlessingStone[] = [];
  /** Stones tapped so far (their keys), and the one whose card is open. */
  private collected: string[] = [];
  private foundCard?: { key: string; card: BlessingCard; shown: boolean };

  constructor() {
    super('caverun');
  }

  init(data: { attempt?: number }): void {
    this.attempt = data.attempt ?? 0;
  }

  preload(): void {
    loadCaveArt(this);
  }

  create(): void {
    this.debug = this.registry.get('debug') as DebugParams;
    this.timeScale = (this.registry.get('timeScale') as number | undefined) ?? 1;
    this.tweens.timeScale = this.timeScale;
    this.time.timeScale = this.timeScale;
    this.obstacle = undefined;
    this.card = undefined;
    this.scrolling = true;
    this.bump = Promise.resolve();
    this.endButtons = new Map();
    this.reward = null;
    this.firstWin = null;
    this.stones = [];
    this.collected = [];
    this.foundCard = undefined;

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
    this.backdrop = new CaveBackdrop(this, this.floorY, this.debug.freeze);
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
    this.obstacle = new Obstacle(
      this,
      this.track().from,
      this.floorY,
      this.run.current!.obstacle,
      this.backdrop.floorScale,
    );
    this.cameras.main.fadeIn(250, 10, 6, 16);
    updateTestState({ ready: true, scene: 'caverun', battle: null, scripture: null });
    this.sync();
  }

  update(_t: number, delta: number): void {
    if (this.run.done) return;
    const ms = delta * this.timeScale;
    const before = this.run.phase;
    const events = this.run.tick(ms);
    // The floor scrolls while the hero runs up to an obstacle and past it; it stands still while
    // a question is up (the run pauses) and after a miss.
    if (!this.debug.freeze && this.scrolling) {
      const speed = before === 'running' ? this.approachSpeed() : CLEAR_SPEED;
      this.backdrop.scroll(ms * speed);
    }
    this.placeObstacle();
    this.drawTimeBar();
    for (const e of events) this.onEvent(e);
    this.sync();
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
        this.stumble(e.chosen);
        break;
      case 'timeout':
        this.stumble(null);
        break;
      case 'approach':
        this.obstacle = new Obstacle(
          this,
          this.track().from,
          this.floorY,
          e.question.obstacle,
          this.backdrop.floorScale,
        );
        this.scrolling = true;
        this.hero.loop('run');
        break;
      case 'won':
        void this.treasure();
        break;
      case 'lost':
        void this.wrongAnswer();
        break;
    }
  }

  private showQuestion(q: CaveQuestion): void {
    // The run pauses mid-stride, a little way from the obstacle, while the question is up.
    this.scrolling = false;
    this.hero.frozen = true;
    this.card = new CaveCard(this, this.insets.top + 76, q, (i) => this.answer(i));
    void this.card.slideIn().then(() => this.sync());
    this.voice?.stop();
    void this.voice?.speak(q.spoken, lineClip(q.spoken));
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

  /** The hero runs again after the pause (frozen only for ?freeze=1 screenshots). */
  private resume(): void {
    this.hero.frozen = this.debug.freeze;
    this.hero.loop('run');
    this.scrolling = true;
  }

  /** The hero runs on until the obstacle is `ahead` px in front of them (the floor scrolls with it). */
  private async runUpTo(obstacle: Obstacle | undefined, ahead: number): Promise<void> {
    if (!obstacle) return;
    const to = this.heroX + ahead;
    await tweenAsync(this, {
      targets: obstacle,
      x: to,
      duration: Math.max(0, obstacle.x - to) / CLEAR_SPEED,
    });
  }

  /** A right answer: the hero runs on and slashes the rock, or jumps the pit or the spikes. */
  private async clear(q: CaveQuestion): Promise<void> {
    sfx.play('poweredUp');
    this.card?.reveal(q.answerIndex);
    void this.dismissCard(250);
    const obstacle = this.obstacle;
    this.obstacle = undefined;
    this.resume();
    await this.runUpTo(obstacle, CLEAR_AT[q.obstacle]);
    const move = CLEAR_MOVE[q.obstacle];
    if (move === 'slash') {
      this.scrolling = false;
      await this.hero.act('slash', (ev) => {
        if (ev === 'swing') sfx.play('swing');
        if (ev === 'impact') {
          sfx.play('slam');
          void obstacle?.vanish(true);
        }
      });
      this.resume();
      return;
    }
    // The jump has no art yet: the run frames, lifted by a tween, high and long enough to clear
    // the spikes and the whole width of the pit.
    sfx.play('swingLight');
    const pass = this.passBy(obstacle);
    await tweenAsync(this, {
      targets: this.hero,
      y: this.floorY - 170,
      duration: 340,
      ease: 'Sine.out',
      yoyo: true,
    });
    this.hero.setY(this.floorY);
    await pass;
  }

  /**
   * A wrong answer or time ran out: the right answer lights up, and the hero runs on into the
   * obstacle (bumps the rock or the spikes, or drops into the pit). The end screen waits for it.
   */
  private stumble(chosen: number | null): void {
    sfx.play('wrong');
    this.card?.reveal(chosen);
    this.bump = this.runInto(this.run.missed!.question.obstacle);
  }

  private async runInto(kind: CaveQuestion['obstacle']): Promise<void> {
    const obstacle = this.obstacle;
    this.resume();
    await this.runUpTo(obstacle, BUMP_AT[kind]);
    this.scrolling = false;
    if (!this.debug.freeze) this.cameras.main.shake(160, 0.004);
    if (kind === 'pit') {
      await tweenAsync(this, {
        targets: this.hero,
        y: this.floorY + 80,
        alpha: 0,
        duration: 420,
        ease: 'Quad.in',
      });
      return;
    }
    sfx.play('slam');
    await this.hero.act('hurt');
    this.hero.loop('run');
    this.hero.frozen = true;
  }

  /** The obstacle slides past the hero (as fast as the floor) and fades out. */
  private async passBy(obstacle?: Obstacle): Promise<void> {
    if (!obstacle) return;
    const to = this.heroX - 220;
    await tweenAsync(this, {
      targets: obstacle,
      x: to,
      duration: (obstacle.x - to) / CLEAR_SPEED,
      ease: 'Linear',
    });
    await obstacle.vanish(false);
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

  /**
   * Five right answers: the hero runs into the treasure chamber. On the first win the trial's
   * treasure and blessings lie on the floor as glowing stones; the player taps each one to see
   * its card, and the end panel follows once all are collected.
   */
  private async treasure(): Promise<void> {
    const r = recordTrialWin(progress.save, this.trial.id);
    progress.update(() => r.save);
    // The blessings go straight into free slots, like a passage's, even if the player leaves now.
    if (r.firstWin) progress.update((s) => autoSetOnTrialWin(s, RUNE_SOURCES, this.trial.id));
    this.firstWin = r.firstWin;
    this.reward = r.firstWin ? this.trial.reward.id : null;
    this.quit?.destroy();
    this.quit = undefined;
    this.sync();

    const { width: W } = this.scale.gameSize;
    this.backdrop.lightChamber();
    const stones = r.firstWin ? this.layStones(W) : [];
    const dropped = Promise.all(
      stones.map((st, i) => wait(this, 250 + i * 200).then(() => st.drop())),
    );
    this.hero.loop('run');
    await tweenAsync(this, {
      targets: this.hero,
      x: Math.round(Math.max(this.heroX + 60, W * 0.36)),
      duration: 900,
      ease: 'Sine.out',
    });
    this.hero.loop('idle');
    sfx.play('victory');
    void this.hero.act('victory');
    await dropped;
    if (stones.length > 0) sfx.play('orbSpawn');
    await this.collectStones(stones);

    const name = this.trial.reward.name;
    const n = this.trial.blessings.length;
    this.endPanel(
      'Treasure found!',
      `${heroNameLine(this, 'victory', 'caveRun')}\n` +
        (r.firstWin
          ? `You found the ${name}, ${n === 1 ? 'a blessing' : `${n} blessings`}${this.trial.recipe ? ' and a recipe' : ''}!`
          : `You already found the treasure here. Well run!`),
      [
        { key: 'map', label: 'Back to map', fill: COLOR.correct, onTap: () => this.toMap() },
        { key: 'retry', label: 'Run again', fill: 0x8e6bd8, onTap: () => this.again() },
      ],
    );
  }

  /**
   * The first win's stones, spread over the chamber floor ahead of the hero: the blessings with
   * the treasure in the middle. They fall from the ceiling (`drop`).
   */
  private layStones(W: number): BlessingStone[] {
    const reward = this.trial.reward;
    const contents: StoneContent[] = this.trial.blessings.map((rune) => ({
      kind: 'blessing',
      rune,
    }));
    if (this.trial.recipe) contents.push({ kind: 'recipe', recipe: this.trial.recipe });
    contents.splice(Math.floor(contents.length / 2), 0, {
      kind: 'treasure',
      id: reward.id,
      icon: reward.icon,
    });
    const from = W * 0.54;
    const to = Math.min(W * 0.86, W - this.insets.right - 110);
    return contents.map((c, i) => {
      const x =
        contents.length === 1 ? (from + to) / 2 : from + ((to - from) * i) / (contents.length - 1);
      const stone = new BlessingStone(this, Math.round(x), this.floorY, c, !this.debug.freeze);
      stone.on('hint', () => this.sync());
      return stone;
    });
  }

  /**
   * Waits for the player to tap each stone, in any order (under ?autoAnswer each takes itself
   * 2.5 s after its hint arrow). Each tap lifts the stone and opens its card for a few seconds.
   */
  private async collectStones(stones: BlessingStone[]): Promise<void> {
    this.stones = [...stones];
    this.sync();
    const auto = this.debug.autoAnswer ? STONE_HINT_MS + 2500 : undefined;
    while (this.stones.length > 0) {
      const tapped = await Promise.race(
        this.stones.map((st) => st.waitForTap(auto).then(() => st)),
      );
      void hapticTap();
      sfx.play('orbCollect');
      this.stones = this.stones.filter((st) => st !== tapped);
      this.collected.push(tapped.key);
      this.sync();
      await tapped.pickUp();
      sfx.play('poweredUp');
      const c = tapped.content;
      const card = new BlessingCard(
        this,
        c.kind === 'blessing'
          ? c.rune
          : c.kind === 'recipe'
            ? { recipe: c.recipe }
            : this.trial.reward,
      );
      this.foundCard = { key: tapped.key, card, shown: false };
      this.sync();
      await card.appear();
      this.foundCard.shown = true;
      this.sync();
      await wait(this, BLESSING_CARD_MS);
      // The other stones take taps again only once the card has gone (it swallows taps).
      this.foundCard.shown = false;
      this.sync();
      await card.disappear();
      this.foundCard = undefined;
      this.sync();
    }
  }

  /**
   * A miss ends the run: a gentle screen with the right answer and the words of the verse it
   * comes from, and a free retry.
   */
  private async wrongAnswer(): Promise<void> {
    this.quit?.destroy();
    this.quit = undefined;
    await this.bump;
    await this.dismissCard(0);
    const missed = this.run.missed!;
    const q = missed.question;
    const opening = missed.chosen === null ? 'Time ran out.' : 'Not this time.';
    this.endPanel(
      'Not quite!',
      `${heroNameLine(this, 'defeat', 'caveRun')}\n` +
        `${opening} The answer was “${q.choices[q.answerIndex]}”.\n📖 ${q.highlight}`,
      [
        { key: 'retry', label: 'Try again', fill: COLOR.correct, onTap: () => this.again() },
        { key: 'map', label: 'Back to map', fill: 0x8e6bd8, onTap: () => this.toMap() },
      ],
    );
  }

  private endPanel(
    title: string,
    body: string,
    buttons: { key: string; label: string; fill: number; onTap: () => void }[],
  ): void {
    const { width: W } = this.scale.gameSize;
    const pw = Math.min(W - 48, 640);
    const ph = 296;
    const cy = this.insets.top + 86 + ph / 2; // below the progress bar
    const c = this.add.container(W / 2, cy).setDepth(120);
    c.add(panelBox(this, 0, 0, pw, ph));
    c.add(
      this.add
        .text(0, -ph / 2 + 26, title, {
          fontFamily: FONT_TITLE,
          fontSize: '38px',
          fontStyle: 'bold',
          color: PANEL_INK,
        })
        .setOrigin(0.5, 0),
    );
    c.add(
      this.add
        .text(0, -ph / 2 + 84, body, {
          fontFamily: FONT_READ,
          fontSize: '24px',
          color: PANEL_INK,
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
    const top = this.insets.top + 34;
    // Gold progress bar, centred, kept clear of the Leave button on the right.
    const barW = Phaser.Math.Clamp(W - 2 * (this.insets.right + 200), 220, 380);
    this.progressBar = new CaveProgress(
      this,
      W / 2,
      top + 6,
      barW,
      this.run.tuning.correctToWin,
    ).setDepth(110);
    this.quit = new Button(this, W - this.insets.right - 24 - 70, top, {
      width: 140,
      height: 56,
      radius: 28,
      label: '‹ Leave',
      fontSize: 22,
      fill: BACK_FILL,
      onTap: () => this.toMap(),
    }).setDepth(110);
  }

  /** Time left on the current question, 1 (full) to 0; null with none up or in slow mode. */
  private timeFraction(): number | null {
    const left = this.run.timeLeftMs;
    return left === null ? null : left / this.run.tuning.questionMs;
  }

  /** The card's time bar follows the obstacle (stays full in slow mode). */
  private drawTimeBar(): void {
    if (this.run.phase === 'question') this.card?.setTime(this.timeFraction());
  }

  // ── Obstacle position ──────────────────────────────────────────────────────

  /** Where an obstacle starts (off the right edge) and where it stops in front of the hero. */
  private track(): { from: number; to: number } {
    const { width: W } = this.scale.gameSize;
    return { from: W + 100, to: this.heroX + STOP_AHEAD };
  }

  /** px per ms while running up to an obstacle; the floor scrolls with it, so it sits on the floor. */
  private approachSpeed(): number {
    const { from, to } = this.track();
    return (from - to) / this.run.tuning.approachMs;
  }

  private placeObstacle(): void {
    if (!this.obstacle || this.run.phase !== 'running') return;
    const { from, to } = this.track();
    this.obstacle.x = from + (to - from) * this.run.obstacleProgress;
  }

  // ── Test hooks ─────────────────────────────────────────────────────────────

  private sync(): void {
    const { width, height } = this.scale.gameSize;
    const run = this.run;
    this.progressBar?.setProgress(run.correct, run.phase === 'won', !this.debug.freeze);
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
    if (!this.foundCard)
      for (const st of this.stones) {
        const b = st.hit.getBounds();
        targets[`stone:${st.key}`] = { x: Math.round(b.centerX), y: Math.round(b.centerY) };
      }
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
        correctCount: run.correct,
        toWin: run.tuning.correctToWin,
        asked: [...run.asked],
        question: q
          ? { id: q.id, prompt: q.prompt, answerIndex: q.answerIndex, choices: q.choices.length }
          : null,
        obstacle: run.current?.obstacle ?? null,
        missed: run.missed
          ? {
              id: run.missed.question.id,
              chosen: run.missed.chosen,
              answer: run.missed.question.choices[run.missed.question.answerIndex]!,
            }
          : null,
        obstacleProgress: run.obstacleProgress,
        timeLeft: this.timeFraction(),
        slowMode: run.slowMode,
        painted: this.backdrop.paintedLayers,
        reward: this.reward,
        firstWin: this.firstWin,
        stones: this.stones.map((st) => ({ key: st.key, hint: st.hintShown })),
        collected: [...this.collected],
        card: this.foundCard?.shown ? this.foundCard.key : null,
        ended: this.endButtons.size > 0,
      },
    });
  }
}
