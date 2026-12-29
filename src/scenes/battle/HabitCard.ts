import Phaser from 'phaser';
import { FONT_PIXEL, FONT_READ, tweenAsync } from '../util';
import { iconSprite } from '../icons';
import { Button } from '../ui/Button';
import { pixelBox, UI } from '../ui/pixelUi';
import type { MoveCard } from './moveInfo';

const INK = '#4a2c12';
const W = 720;
const H = 500;

/**
 * Explains what a foe does and how to beat it: shown once when a habit is first met, and again
 * whenever the player taps the foe's next-move badge. The fight waits until it is closed.
 */
export class HabitCard extends Phaser.GameObjects.Container {
  readonly button: Button;

  constructor(scene: Phaser.Scene, info: MoveCard, onClose: () => void) {
    const { width, height } = scene.scale.gameSize;
    super(scene, width / 2, height / 2);
    const text = (y: number, s: string, size: number, x = 0, wrap = W - 110) =>
      scene.add
        .text(x, y, s, {
          fontFamily: FONT_READ,
          fontSize: `${size}px`,
          fontStyle: 'bold',
          color: INK,
          align: 'center',
          wordWrap: { width: wrap },
        })
        .setOrigin(0.5);

    const dim = scene.add.rectangle(0, 0, width * 2, height * 2, 0x05030d, 0.55).setInteractive();
    const panel = pixelBox(scene, UI.panel, 0, 0, W, H);
    const title = scene.add
      .text(0, -H / 2 + 56, info.title, {
        fontFamily: FONT_PIXEL,
        fontSize: '56px',
        fontStyle: 'bold',
        color: '#f4c95d',
        stroke: INK,
        strokeThickness: 9,
      })
      .setOrigin(0.5);

    const step = 190;
    const left = (-(info.icons.length - 1) * step) / 2;
    const pictures = info.icons.flatMap((id, i) => {
      const x = left + i * step;
      const icon = iconSprite(scene, id, 100).setPosition(x, -98);
      return i === 0 ? [icon] : [text(-98, '→', 56, x - step / 2), icon];
    });
    const what = text(8, info.what, 28);
    const answer = text(100, info.answer, 28, 36, W - 210);
    const answerIcon = iconSprite(scene, info.answerIcon, 64).setPosition(
      36 - answer.width / 2 - 46,
      100,
    );
    this.button = new Button(scene, 0, H / 2 - 62, {
      width: 220,
      height: 68,
      label: 'Got it!',
      fontSize: 28,
      fill: 0x27ae60,
      onTap: onClose,
    });
    this.add([dim, panel, title, ...pictures, what, answerIcon, answer, this.button]);
    this.setDepth(210).setAlpha(0);
    scene.add.existing(this);
  }

  appear(): Promise<void> {
    return tweenAsync(this.scene, { targets: this, alpha: 1, duration: 220 });
  }

  async disappear(): Promise<void> {
    await tweenAsync(this.scene, { targets: this, alpha: 0, duration: 160 });
    this.destroy();
  }
}
