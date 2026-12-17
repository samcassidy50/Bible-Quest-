import Phaser from 'phaser';
import type { CaveQuestion } from '../../core/caveRun/caveRun';
import { COLOR } from '../battle/actionInfo';
import { Button } from '../ui/Button';
import { pixelBox, UI } from '../ui/pixelUi';
import { FONT_READ, tweenAsync } from '../util';

const ANSWER_FILL = 0x3c3366;
/** The time bar under the buttons: its height and the gap above and below it. */
const BAR_H = 16;
const BAR_GAP = 16;

/**
 * The Cave Run question: one line and 2–3 big answer buttons in a row, across the top of the
 * screen so the hero and the oncoming obstacle stay in view below it. One tap answers.
 */
export class CaveCard extends Phaser.GameObjects.Container {
  readonly buttons: Button[] = [];
  readonly cardH: number;
  private answered = false;
  private readonly bar: Phaser.GameObjects.Graphics;
  private readonly barLabel: Phaser.GameObjects.Text;
  private readonly barLeft: number;
  private readonly barW: number;
  private readonly barY: number;

  constructor(
    scene: Phaser.Scene,
    top: number,
    readonly question: CaveQuestion,
    private readonly onAnswer: (index: number) => void,
  ) {
    const { width: W } = scene.scale.gameSize;
    const cw = Math.min(W - 48, 1060);
    const pad = 28;
    const prompt = scene.add
      .text(0, 0, question.prompt, {
        fontFamily: FONT_READ,
        fontSize: '36px',
        fontStyle: 'bold',
        color: COLOR.ink,
        align: 'center',
        wordWrap: { width: cw - pad * 2, useAdvancedWrap: true },
      })
      .setOrigin(0.5, 0);
    const btnH = 92;
    const gap = 20;
    const n = question.choices.length;
    const btnW = Math.min(320, (cw - pad * 2 - gap * (n - 1)) / n);
    const cardH = pad + prompt.height + 20 + btnH + BAR_GAP + BAR_H + pad;
    super(scene, W / 2, top + cardH / 2);
    this.cardH = cardH;
    prompt.setY(-cardH / 2 + pad);
    this.add([pixelBox(scene, UI.panel, 0, 0, cw, cardH), prompt]);
    const rowW = n * btnW + (n - 1) * gap;
    const y = -cardH / 2 + pad + prompt.height + 20 + btnH / 2;
    question.choices.forEach((choice, i) => {
      const b = new Button(scene, -rowW / 2 + btnW / 2 + i * (btnW + gap), y, {
        width: btnW,
        height: btnH,
        label: choice,
        fontSize: 30,
        fontFamily: FONT_READ,
        fill: ANSWER_FILL,
        onTap: () => this.choose(i),
      });
      this.buttons.push(b);
      this.add(b);
    });
    // The time bar, just under the answers and as wide as their row.
    this.barLeft = -rowW / 2;
    this.barW = rowW;
    this.barY = y + btnH / 2 + BAR_GAP;
    this.bar = scene.add.graphics();
    this.barLabel = scene.add
      .text(0, this.barY + BAR_H / 2, '', {
        fontFamily: FONT_READ,
        fontSize: '15px',
        fontStyle: 'bold',
        color: '#fdf6e3',
      })
      .setOrigin(0.5);
    this.add([this.bar, this.barLabel]);
    this.setTime(1);
    this.setDepth(100);
    scene.add.existing(this);
  }

  /**
   * Shows the time left, 1 (full) to 0: gold, then red for the last quarter. `null` is slow
   * mode: the bar stays full and says there is no hurry.
   */
  setTime(k: number | null): void {
    const fill = k === null ? 1 : Math.max(0, Math.min(1, k));
    const color = k === null ? 0x8e6bd8 : fill > 0.25 ? COLOR.gold : COLOR.wrong;
    this.bar
      .clear()
      .fillStyle(0x1d1838, 0.85)
      .fillRoundedRect(this.barLeft - 3, this.barY - 3, this.barW + 6, BAR_H + 6, 9);
    if (fill > 0)
      this.bar
        .fillStyle(color, 1)
        .fillRoundedRect(this.barLeft, this.barY, this.barW * fill, BAR_H, 7);
    this.barLabel.setText(k === null ? 'Slow mode: take your time' : '');
  }

  /** Answers once (a tap or ?autoAnswer); later taps are ignored. */
  choose(index: number): void {
    if (this.answered) return;
    this.lock();
    this.onAnswer(index);
  }

  /** Shows how it went: the right answer turns green, a wrong pick red. */
  reveal(chosen: number | null): void {
    this.lock();
    this.buttons.forEach((b, i) => {
      if (i === this.question.answerIndex) b.setFill(COLOR.correct).setAlpha(1);
      else if (i === chosen) b.setFill(COLOR.wrong).setAlpha(1);
      else b.setAlpha(0.5);
    });
  }

  async slideIn(): Promise<void> {
    const y = this.y;
    this.setY(-this.cardH);
    await tweenAsync(this.scene, { targets: this, y, duration: 260, ease: 'Back.out' });
  }

  async slideOut(): Promise<void> {
    await tweenAsync(this.scene, {
      targets: this,
      y: -this.cardH,
      duration: 220,
      ease: 'Quad.in',
    });
    this.destroy();
  }

  private lock(): void {
    this.answered = true;
    for (const b of this.buttons) b.setEnabled(false);
  }
}
