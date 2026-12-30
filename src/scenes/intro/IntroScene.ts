import Phaser from 'phaser';
import { HERO_SHEET } from '../../core/anim/heroSheet';
import type { DebugParams } from '../../core/debugParams';
import {
  INTRO_FOES,
  INTRO_STEPS,
  INTRO_VERSE,
  type IntroCue,
  type IntroStep,
} from '../../core/intro/introScript';
import { markIntroSeen, READING_SPEEDS } from '../../core/progress/progress';
import { hapticTap } from '../../services/haptics';
import { createNarration, introClip, type Narration } from '../../services/narration';
import { progress } from '../../services/progress';
import { readSafeAreaInsets, toGameInsets, type Insets } from '../../services/safeArea';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import { Angel } from '../angel/Angel';
import { COLOR } from '../battle/actionInfo';
import { FoeSprite } from '../battle/FoeSprite';
import type { ReviveData } from '../battle/ReviveScene';
import { HERO_SCALE, HeroSprite } from '../hero/HeroSprite';
import { heroNameLine } from '../hero/heroName';
import { hitExplosion } from '../fx/hitExplosion';
import { addBeam, addGlow, GOLD_RGB } from '../fx/light';
import { EnergyCount } from '../icons';
import { Orb } from '../scripture/Orb';
import { Button } from '../ui/Button';
import { pixelBox, UI } from '../ui/pixelUi';
import {
  FONT_READ,
  FONT_TITLE,
  FONT_UI,
  FONT_VERSE,
  stopTweensOnDestroy,
  tweenAsync,
  wait,
} from '../util';

type Waiting = 'tap' | 'orbs' | 'question' | 'prayer' | null;

/** Seconds an intro orb floats before it fades (and the angel sends it back). */
const ORB_LIFETIME_MS = 6000;

/**
 * The guardian angel's intro (docs/intro-script.md), played once after a new player chooses their
 * hero and again from Settings. Plays `INTRO_STEPS` in order: the angel's lines advance on a tap,
 * and the player gathers orbs, falls to a foe and prays the revive prayer (ReviveScene), then
 * answers one question that powers the hero's ultimate strike.
 * Registry `introNext` names the scene to go to afterwards (default: the map).
 */
export class IntroScene extends Phaser.Scene {
  private debug!: DebugParams;
  private frozen = false;
  private next = 'map';
  private W = 0;
  private H = 0;
  private groundY = 0;
  private insets!: Insets;
  private heroX = 0;
  private angelX = 0;
  private angelY = 0;

  private hero!: HeroSprite;
  private angel!: Angel;
  private beam!: Phaser.GameObjects.Image;
  private dark!: Phaser.GameObjects.Rectangle;
  private bubble!: Phaser.GameObjects.Container;
  private bubbleBg?: Phaser.GameObjects.Image;
  private bubbleText!: Phaser.GameObjects.Text;
  private bubbleHint!: Phaser.GameObjects.Text;
  private verse?: Phaser.GameObjects.Container;
  private energyCount?: EnergyCount;
  private foes: FoeSprite[] = [];
  private orb?: Orb;
  private answers: Button[] = [];
  /** Answers the open question as if choice i were tapped. */
  private choose?: (i: number) => void;
  private bubbleName!: Phaser.GameObjects.Text;
  private voice!: Narration;

  private stepIndex = 0;
  private waiting: Waiting = null;
  private line: string | null = null;
  private energy = 0;
  private advance?: () => void;
  private leaving = false;
  private done = false;
  private nextButton!: Button;

  constructor() {
    super('intro');
  }

  create(): void {
    this.debug = this.registry.get('debug') as DebugParams;
    this.frozen = this.debug.freeze;
    this.next = (this.registry.get('introNext') as string | undefined) ?? 'map';
    this.stepIndex = 0;
    this.waiting = null;
    this.line = null;
    this.energy = 0;
    this.advance = undefined;
    this.leaving = false;
    this.done = false;
    this.foes = [];
    this.answers = [];
    this.orb = undefined;
    this.choose = undefined;
    this.verse = undefined;
    this.energyCount = undefined;
    const timeScale = (this.registry.get('timeScale') as number | undefined) ?? 1;
    this.tweens.timeScale = timeScale;
    this.time.timeScale = timeScale;

    const { width: W, height: H } = this.scale.gameSize;
    this.W = W;
    this.H = H;
    this.insets = toGameInsets(readSafeAreaInsets(), W, this.scale.displaySize.width);
    this.groundY = H * 0.8;
    this.heroX = this.insets.left + Math.max(150, W * 0.22);
    this.angelX = Math.min(W - this.insets.right - 170, W * 0.66);
    this.angelY = this.groundY - 40;

    // The whole intro plays against a black sky; the angel's beam is the only light.
    this.cameras.main.setBackgroundColor(0x000000);
    this.dark = this.add.rectangle(0, 0, W, H, 0x000000, 0).setOrigin(0).setDepth(1);
    this.beam = addBeam(this, this.angelX, {
      height: H,
      topHalf: 46,
      footHalf: 190,
      alphaTop: 0.6,
      alphaBottom: 0.1,
    })
      .setDepth(2)
      .setAlpha(0);

    this.hero = new HeroSprite(this, this.heroX, this.groundY).setScale(HERO_SCALE).setDepth(10);
    this.hero.frozen = this.frozen;
    this.hero.loop('idle');
    this.angel = new Angel(this, this.angelX, -320, !this.frozen).setDepth(12);

    // Taps anywhere (outside the buttons and orbs) move the angel's words on.
    this.add
      .zone(0, 0, W, H)
      .setOrigin(0)
      .setDepth(0)
      .setInteractive()
      .on('pointerdown', () => this.onTap());

    this.buildBubble();
    this.nextButton = new Button(this, W - this.insets.right - 90, H - this.insets.bottom - 46, {
      width: 150,
      height: 56,
      radius: 28,
      label: 'Next ›',
      fontSize: 22,
      fill: 0x2a2350,
      onTap: () => this.onTap(),
    }).setDepth(60);
    this.nextButton.setVisible(false);

    const settings = progress.save.settings;
    this.voice = createNarration({
      enabled: settings.narration && !this.debug.narrationOff && !this.debug.fast,
      wait: (ms) => wait(this, ms),
      rate: READING_SPEEDS[settings.readingSpeed],
    });
    this.events.once('shutdown', () => {
      this.voice.stop();
      if (this.scene.isActive('revive')) this.scene.stop('revive');
      updateTestState({ intro: null });
    });

    this.cameras.main.fadeIn(900, 0, 0, 0);
    this.sync();
    void this.run();
  }

  update(): void {
    // A live orb drifts upward, so keep its tap target on it.
    if (this.orb?.active && this.waiting === 'orbs') this.sync();
  }

  // ── The script ─────────────────────────────────────────────────────────────

  private async run(): Promise<void> {
    await this.welcome();
    for (let i = 0; i < INTRO_STEPS.length; i++) {
      if (this.leaving) return;
      this.stepIndex = i;
      this.sync();
      await this.playStep(INTRO_STEPS[i]!);
    }
    await this.leave();
  }

  /**
   * "Welcome, Sam!" in gold on the black sky before the angel arrives. Shown only, not spoken:
   * the angel's lines are recorded clips and can't say a typed name.
   */
  private async welcome(): Promise<void> {
    const text = this.add
      .text(this.W / 2, this.H * 0.4, heroNameLine(this, 'introWelcome', 'intro'), {
        fontFamily: FONT_TITLE,
        fontSize: '64px',
        fontStyle: 'bold',
        color: '#ffd76a',
        stroke: '#3a1d08',
        strokeThickness: 10,
      })
      .setOrigin(0.5)
      .setDepth(70)
      .setAlpha(0);
    if (this.frozen) {
      text.setAlpha(1);
      await wait(this, 1200);
    } else {
      await tweenAsync(this, { targets: text, alpha: 1, duration: 500 });
      await wait(this, 1200);
      await tweenAsync(this, { targets: text, alpha: 0, duration: 400 });
    }
    text.destroy();
  }

  private async playStep(step: IntroStep): Promise<void> {
    switch (step.kind) {
      case 'say':
        if (step.cue) await this.cue(step.cue);
        await this.say(step.text);
        return;
      case 'orbs':
        await this.hideBubble();
        await this.gatherOrbs(step.count);
        return;
      case 'question':
        await this.ask(step);
        return;
      case 'pray':
        await this.hideBubble();
        await this.pray();
        return;
    }
  }

  private async cue(cue: IntroCue): Promise<void> {
    if (this.leaving) return;
    switch (cue) {
      case 'arrive':
        await this.arrive();
        return;
      case 'verse':
        await this.showVerse();
        return;
      case 'energy':
        await this.showEnergy();
        return;
      case 'foes':
        await this.raiseFoes();
        return;
      case 'attack':
        await this.foeAttack();
        return;
      case 'thin':
        await this.thinFoes();
        return;
      case 'clear':
        await this.clearSky();
        return;
    }
  }

  /** Black screen, a beam of light from the sky, and the angel floats down it. */
  private async arrive(): Promise<void> {
    await wait(this, 500);
    sfx.play('calm');
    await tweenAsync(this, { targets: this.beam, alpha: 1, duration: 700 });
    await tweenAsync(this, {
      targets: this.angel,
      y: this.angelY,
      duration: 1600,
      ease: 'Sine.out',
    });
    sfx.play('shield');
    void tweenAsync(this, { targets: this.beam, alpha: 0.35, duration: 800 });
  }

  /** Hebrews 4:12 glows in the sky with drifting sparkles. */
  private async showVerse(): Promise<void> {
    const cx = (this.heroX + this.angelX) / 2;
    const cy = this.H * 0.44;
    const width = Math.min(640, this.angelX - this.heroX - 40);
    const text = this.add
      .text(0, 0, INTRO_VERSE.text, {
        fontFamily: FONT_VERSE,
        fontSize: '32px',
        fontStyle: 'italic',
        color: '#fff3c4',
        align: 'center',
        stroke: '#5a3a08',
        strokeThickness: 5,
        wordWrap: { width, useAdvancedWrap: true },
      })
      .setOrigin(0.5);
    const ref = this.add
      .text(0, text.height / 2 + 22, INTRO_VERSE.reference, {
        fontFamily: FONT_TITLE,
        fontSize: '20px',
        color: '#ffd76a',
        stroke: '#3a1d08',
        strokeThickness: 4,
      })
      .setOrigin(0.5);
    const glow = addGlow(this, 0, 10, width + 320, 0.3, {
      rgb: GOLD_RGB,
      height: text.height + 260,
    });
    this.verse = this.add
      .container(cx, cy, [glow, text, ref])
      .setDepth(20)
      .setAlpha(0)
      .setScale(0.9);
    if (!this.frozen) {
      const sparks: Phaser.GameObjects.Arc[] = [];
      for (let i = 0; i < 10; i++) {
        const s = this.add.circle(
          ((i * 97) % (width + 60)) - (width + 60) / 2,
          ((i * 53) % 120) - 60,
          3 + (i % 3),
          0xfff1b0,
          0.9,
        );
        this.verse.add(s);
        sparks.push(s);
        this.tweens.add({
          targets: s,
          y: s.y - 40,
          alpha: 0,
          duration: 1600 + (i % 4) * 300,
          delay: i * 150,
          repeat: -1,
        });
      }
      stopTweensOnDestroy(this.verse, sparks);
    }
    sfx.play('orbSpawn');
    await tweenAsync(this, { targets: this.verse, alpha: 1, scale: 1, duration: 700 });
  }

  /** The verse fades and the hero's energy counter appears above their head. */
  private async showEnergy(): Promise<void> {
    if (this.verse) {
      const v = this.verse;
      this.verse = undefined;
      void tweenAsync(this, { targets: v, alpha: 0, duration: 500 }).then(() => v.destroy());
    }
    this.energyCount = new EnergyCount(this, this.heroX, this.heroTop() - 40, 30, FONT_UI)
      .setDepth(30)
      .setAlpha(0);
    this.energyCount.setValue(this.energy);
    await tweenAsync(this, { targets: this.energyCount, alpha: 1, duration: 400 });
  }

  /** Orbs float up one at a time; each tapped one flies into the energy counter. */
  private async gatherOrbs(count: number): Promise<void> {
    this.waiting = 'orbs';
    const hint = this.add
      .text(0, 0, '👆 Tap the orb!', {
        fontFamily: FONT_UI,
        fontSize: '28px',
        fontStyle: 'bold',
        color: '#ffffff',
        stroke: '#3a1d08',
        strokeThickness: 6,
      })
      .setOrigin(0.5)
      .setDepth(45);
    for (let k = 0; k < count && !this.leaving; k++) {
      const x = Phaser.Math.Linear(this.heroX + 150, this.angelX - 150, (k + 0.5) / count);
      await this.oneOrb(k, x, k === 0 ? hint : undefined);
    }
    hint.destroy();
    this.waiting = null;
    this.sync();
    await wait(this, 300);
  }

  /** One orb, sent again by the angel if it fades before it is tapped. */
  private oneOrb(k: number, x: number, hint?: Phaser.GameObjects.Text): Promise<void> {
    return new Promise((resolve) => {
      const auto = this.debug.autoCollect || progress.save.settings.autoCollect;
      const spawn = (): void => {
        if (this.leaving) return resolve();
        const y = this.groundY - 110;
        sfx.play('orbSpawn');
        const orb = new Orb(
          this,
          x,
          y,
          `intro-${k}`,
          (o) => void collect(o),
          () => {
            this.orb = undefined;
            this.time.delayedCall(400, spawn);
          },
        );
        this.orb = orb;
        orb.appear(this.H * 0.22, ORB_LIFETIME_MS);
        hint?.setPosition(x, y - 100).setAlpha(1);
        this.sync();
        if (auto) this.time.delayedCall(700, () => void collect(orb));
      };
      const collect = async (o: Orb): Promise<void> => {
        if (this.orb !== o) return;
        this.orb = undefined;
        hint?.setAlpha(0);
        sfx.play('orbCollect');
        void hapticTap();
        const target = this.energyCount ?? { x: this.heroX, y: this.heroTop() };
        await o.collectTo(target.x, target.y);
        this.energy++;
        this.energyCount?.setValue(this.energy);
        if (this.energyCount) {
          void tweenAsync(this, {
            targets: this.energyCount,
            scale: 1.3,
            duration: 140,
            yoyo: true,
          });
        }
        this.sync();
        resolve();
      };
      spawn();
    });
  }

  /**
   * The sky darkens and the foes rise on the horizon. The angel floats over to hover just behind
   * and above the hero, facing the foes: out of the way of the foe that is about to strike, the
   * speech bubble and the answer buttons.
   */
  private async raiseFoes(): Promise<void> {
    void tweenAsync(this, { targets: this.dark, fillAlpha: 0.5, duration: 900 });
    void tweenAsync(this, { targets: this.beam, alpha: 0, duration: 600 });
    void tweenAsync(this, { targets: this.hero, x: this.heroX - 40, duration: 500 });
    await tweenAsync(this, {
      targets: this.angel,
      x: this.heroX - 90,
      y: this.heroTop() - 30,
      duration: 900,
      ease: 'Sine.inOut',
    });
    this.angel.setScale(-1, 1);
    // Smaller than in battle, so all four fit on the horizon beyond the angel.
    const right = this.W - this.insets.right - 120;
    const left = Math.min(this.heroX + 430, right - 300);
    for (const [i, id] of INTRO_FOES.entries()) {
      const foe = new FoeSprite(this, id, 1).setDepth(8 - i);
      this.add.existing(foe);
      const x = Phaser.Math.Linear(left, right, i / (INTRO_FOES.length - 1));
      foe
        .setPosition(x, this.groundY + 50)
        .setAlpha(0)
        .setScale(0.75);
      foe.idle();
      this.foes.push(foe);
      sfx.play('foeAttack');
      await tweenAsync(this, {
        targets: foe,
        y: this.groundY,
        alpha: 1,
        duration: 450,
        ease: 'Back.out',
      });
    }
    this.sync();
  }

  /** The angel asks a question; a right answer powers the hero's ultimate strike. */
  private async ask(step: Extract<IntroStep, { kind: 'question' }>): Promise<void> {
    this.waiting = 'question';
    this.showLine(step.question);
    await new Promise<void>((resolve) => {
      const bw = Math.min(260, (this.W - 120) / step.choices.length - 20);
      const top = this.bubbleBottom() + 60;
      step.choices.forEach((choice, i) => {
        const x = this.W / 2 + (i - (step.choices.length - 1) / 2) * (bw + 24);
        const b = new Button(this, x, top, {
          width: bw,
          height: 76,
          radius: 24,
          label: choice,
          fontSize: 28,
          fontFamily: FONT_READ,
          fill: 0x2a2350,
          onTap: () => this.choose?.(i),
        }).setDepth(55);
        this.answers.push(b);
      });
      this.choose = (i) => {
        if (this.waiting !== 'question') return;
        if (i === step.answerIndex) {
          this.waiting = null;
          this.choose = undefined;
          resolve();
          return;
        }
        sfx.play('wrong');
        const b = this.answers[i]!;
        this.tweens.add({ targets: b, x: b.x + 10, duration: 50, yoyo: true, repeat: 3 });
        this.showLine(step.hint);
        // Auto-answer 'wrong' shows the hint once, then picks the right answer.
        if (this.debug.autoAnswer)
          this.time.delayedCall(600, () => this.choose?.(step.answerIndex));
      };
      this.sync();
      if (this.debug.autoAnswer) {
        const pick =
          this.debug.autoAnswer === 'wrong'
            ? (step.answerIndex + 1) % step.choices.length
            : step.answerIndex;
        this.time.delayedCall(600, () => this.choose?.(pick));
      }
    });
    for (const b of this.answers) b.destroy();
    this.answers = [];
    this.sync();
    await this.ultimate();
  }

  /** The nearest foe glides up and strikes; the hero is hurt and falls, and the foe goes back. */
  private async foeAttack(): Promise<void> {
    const foe = this.foes[0];
    if (!foe) return;
    const home = foe.x;
    foe.move(-1);
    await tweenAsync(this, {
      targets: foe,
      x: this.hero.x + this.strikeDistance(foe),
      duration: 700,
      ease: 'Sine.inOut',
    });
    foe.stop();
    let landed = false;
    const land = (): void => {
      if (landed) return;
      landed = true;
      sfx.play('hurt');
      void hapticTap(true);
      this.cameras.main.shake(220, 0.01);
      this.hero.setAlpha(0.4);
      this.time.delayedCall(90, () => this.hero.setAlpha(1));
    };
    sfx.play('foeAttack');
    await foe.play('attack', undefined, (k) => {
      if (k >= foe.impactFrame) land();
    });
    land();
    void tweenAsync(this, { targets: this.dark, fillAlpha: 0.7, duration: 900 });
    if (this.energyCount)
      void tweenAsync(this, { targets: this.energyCount, alpha: 0, duration: 400 });
    await this.hero.act('hurt');
    await this.hero.act('die');
    foe.move(1);
    await tweenAsync(this, { targets: foe, x: home, duration: 700, ease: 'Sine.inOut' });
    foe.stop();
  }

  /** The hero has risen: every foe but the one that struck vanishes into the light. */
  private async thinFoes(): Promise<void> {
    sfx.play('calm');
    const [first, ...rest] = this.foes;
    await Promise.all(
      rest.map(async (f) => {
        await f.play('death');
        await tweenAsync(this, { targets: f, alpha: 0, duration: 300 });
        f.destroy();
      }),
    );
    this.foes = first ? [first] : [];
    this.sync();
  }

  /**
   * The right answer lights the sword: the hero calls down the ultimate, runs at the last foe and
   * defeats it with one powered slash.
   */
  private async ultimate(): Promise<void> {
    const foe = this.foes[0];
    this.hero.setBladeGlow(true);
    sfx.play('poweredUp');
    this.cameras.main.flash(400, 244, 201, 93);
    sfx.play('ultimate');
    await this.hero.act('cast');
    if (!foe) {
      this.hero.setBladeGlow(false);
      return;
    }
    const startX = this.hero.x;
    this.hero.loop('run');
    await tweenAsync(this, {
      targets: this.hero,
      x: foe.x - this.strikeDistance(foe),
      duration: 260,
      ease: 'Quad.in',
    });
    let landed = false;
    const land = (): void => {
      if (landed) return;
      landed = true;
      this.cameras.main.shake(400, 0.02);
      void hapticTap(true);
      hitExplosion(this, foe.x, this.groundY - foe.bodyHeight / 2, 1.8);
      void tweenAsync(this, { targets: foe, x: foe.x + 24, duration: 70, yoyo: true });
      this.hero.setBladeGlow(false);
    };
    await this.hero.act('slashPowered', (e) => {
      if (e === 'swing') sfx.play('swing', { vary: true });
      if (e === 'impact') {
        sfx.play('slam', { vary: true });
        land();
      }
    });
    land();
    this.hero.face(-1);
    this.hero.loop('run');
    const back = tweenAsync(this, {
      targets: this.hero,
      x: startX,
      duration: 300,
      ease: 'Quad.out',
    });
    sfx.play('foeDefeat');
    await foe.play('death');
    await tweenAsync(this, { targets: foe, alpha: 0, duration: 300 });
    await back;
    this.hero.face(1);
    this.hero.loop('idle');
  }

  /** How far from a foe the hero and that foe stand when one strikes the other (as in battle). */
  private strikeDistance(foe: FoeSprite): number {
    return Math.max(150, foe.frontReach + 90);
  }

  /** The last foe is gone: the sky clears, and the hero and the angel return to their places. */
  private async clearSky(): Promise<void> {
    sfx.play('calm');
    this.angel.setScale(1, 1);
    await Promise.all([
      tweenAsync(this, { targets: this.dark, fillAlpha: 0, duration: 900 }),
      tweenAsync(this, { targets: this.beam, alpha: 0.35, duration: 900 }),
      tweenAsync(this, { targets: this.hero, x: this.heroX, duration: 600 }),
      tweenAsync(this, {
        targets: this.angel,
        x: this.angelX,
        y: this.angelY,
        duration: 900,
        ease: 'Sine.inOut',
      }),
    ]);
    for (const f of this.foes) f.destroy();
    this.foes = [];
  }

  /** The revive prayer runs over the intro, then the hero rises and the sky brightens. */
  private async pray(): Promise<void> {
    this.waiting = 'prayer';
    this.sync();
    const figure = HERO_SHEET.standingHeight * HERO_SCALE;
    await new Promise<void>((resolve) => {
      const data: ReviveData = {
        heroX: this.hero.x,
        heroTop: this.groundY - figure,
        heroFeet: this.groundY,
        autoPray: this.debug.autoAnswer !== undefined,
        // The angel reads each line as it is prayed (her own intro lines lead in, so no comfort).
        angel: {
          enabled: progress.save.settings.narration && !this.debug.narrationOff && !this.debug.fast,
          rate: READING_SPEEDS[progress.save.settings.readingSpeed],
        },
        comfort: false,
        angelFrom: { x: this.angel.x, y: this.angel.y },
        onPrayed: async () => {
          sfx.play('heal');
          await this.hero.act('victory');
        },
        onFinished: resolve,
        cheer: false,
      };
      // The prayer draws the angel itself, above its darkness.
      this.scene.get('revive').events.once('create', () => this.angel.setVisible(false));
      this.scene.launch('revive', data);
    });
    this.angel.setVisible(true);
    this.waiting = null;
    this.hero.loop('idle');
    await Promise.all([
      tweenAsync(this, { targets: this.dark, fillAlpha: 0, duration: 700 }),
      tweenAsync(this, { targets: this.beam, alpha: 0.6, duration: 700 }),
    ]);
  }

  /** Marks the intro seen and moves on once the script ends: the camera rises into the sky first. */
  private async leave(): Promise<void> {
    if (this.leaving) return;
    this.leaving = true;
    this.waiting = null;
    this.voice.stop();
    this.advance?.();
    this.advance = undefined;
    if (this.scene.isActive('revive')) this.scene.stop('revive');
    this.angel.setVisible(true);
    progress.update(markIntroSeen);
    this.done = true;
    this.sync();
    void this.hideBubble();
    sfx.play('wave');
    void tweenAsync(this, {
      targets: this.cameras.main,
      scrollY: -this.H * 0.5,
      duration: 1400,
      ease: 'Sine.in',
    });
    await wait(this, 500);
    this.cameras.main.fadeOut(900, 0, 0, 0);
    this.cameras.main.once('camerafadeoutcomplete', () => {
      this.registry.set('introNext', undefined);
      this.scene.start(this.next);
    });
  }

  // ── The speech bubble ──────────────────────────────────────────────────────

  private buildBubble(): void {
    this.bubbleName = this.add
      .text(0, 0, 'Gabriel, your guardian angel', {
        fontFamily: FONT_UI,
        fontSize: '18px',
        fontStyle: 'bold',
        color: '#8a5a12',
      })
      .setOrigin(0.5, 0);
    this.bubbleText = this.add
      .text(0, 0, '', {
        fontFamily: FONT_READ,
        fontSize: '26px',
        color: COLOR.ink,
        align: 'center',
        lineSpacing: 4,
        wordWrap: { width: this.bubbleWidth() - 90, useAdvancedWrap: true },
      })
      .setOrigin(0.5, 0);
    this.bubbleHint = this.add
      .text(0, 0, 'Tap to continue ▸', {
        fontFamily: FONT_UI,
        fontSize: '16px',
        color: '#8a6a3a',
      })
      .setOrigin(1, 1);
    this.bubble = this.add
      .container(this.W / 2, this.insets.top + 20, [
        this.bubbleName,
        this.bubbleText,
        this.bubbleHint,
      ])
      .setDepth(50)
      .setAlpha(0);
  }

  private bubbleWidth(): number {
    return Math.min(this.W - this.insets.left - this.insets.right - 60, 860);
  }

  private bubbleBottom(): number {
    return this.bubble.y + (this.bubbleBg?.displayHeight ?? 0);
  }

  /** Shows a line in the bubble (resized to fit) and reads it aloud. */
  private showLine(text: string): void {
    this.line = text;
    const bw = this.bubbleWidth();
    this.bubbleText.setText(text);
    const bh = this.bubbleText.height + 84;
    this.bubbleBg?.destroy();
    this.bubbleBg = pixelBox(this, UI.panel, 0, bh / 2, bw, bh);
    this.bubble.addAt(this.bubbleBg, 0);
    this.bubbleName.setPosition(0, 14);
    this.bubbleText.setPosition(0, 44);
    this.bubbleHint.setPosition(bw / 2 - 28, bh - 14).setVisible(this.waiting === 'tap');
    // Answer buttons stay just below the bubble as it grows (the hint is longer than the question).
    for (const b of this.answers) b.setY(this.bubbleBottom() + 60);
    if (this.bubble.alpha < 1)
      void tweenAsync(this, { targets: this.bubble, alpha: 1, duration: 250 });
    this.voice.stop();
    void this.voice.speak(text, introClip(text));
    this.sync();
  }

  private async hideBubble(): Promise<void> {
    this.line = null;
    this.voice.stop();
    if (this.bubble.alpha > 0)
      await tweenAsync(this, { targets: this.bubble, alpha: 0, duration: 200 });
  }

  /** Shows one of the angel's lines and waits for a tap. */
  private async say(text: string): Promise<void> {
    if (this.leaving) return;
    this.waiting = 'tap';
    this.showLine(text);
    await new Promise<void>((resolve) => {
      this.advance = resolve;
      if (this.debug.autoAnswer) this.time.delayedCall(400, () => this.onTap());
    });
    this.waiting = null;
    this.voice.stop();
  }

  private onTap(): void {
    if (this.waiting !== 'tap' || !this.advance) return;
    const go = this.advance;
    this.advance = undefined;
    this.waiting = null;
    sfx.play('uiTap');
    go();
  }

  // ── Helpers ────────────────────────────────────────────────────────────────

  private heroTop(): number {
    return this.groundY - HERO_SHEET.standingHeight * HERO_SCALE;
  }

  private sync(): void {
    const targets: Record<string, { x: number; y: number }> = {};
    this.nextButton.setVisible(this.waiting === 'tap');
    if (this.waiting === 'tap') {
      targets['next'] = { x: Math.round(this.nextButton.x), y: Math.round(this.nextButton.y) };
    }
    if (this.orb?.active) targets['orb'] = { x: Math.round(this.orb.x), y: Math.round(this.orb.y) };
    this.answers.forEach((b, i) => {
      targets[`answer:${i}`] = { x: Math.round(b.x), y: Math.round(b.y) };
    });
    const step = INTRO_STEPS[this.stepIndex];
    updateTestState({
      ready: true,
      scene: 'intro',
      targets,
      gameWidth: this.W,
      gameHeight: this.H,
      intro: {
        step: this.stepIndex,
        steps: INTRO_STEPS.length,
        kind: step?.kind ?? 'say',
        waiting: this.waiting,
        line: this.line,
        energy: this.energy,
        foes: this.foes.length,
        done: this.done,
      },
    });
  }
}
