import Phaser from 'phaser';
import { Button } from '../ui/Button';
import { FONT_PIXEL, FONT_READ, tweenAsync } from '../util';
import { COLOR } from './actionInfo';
import { pixelBox, UI, UI_SCALE } from '../ui/pixelUi';
import { ITEMS, RUNES, type RuneId } from '../../core/battle/runes';
import { runeHex, runeIcon } from '../runeIcon';

const INK = '#4a2c12';

/**
 * A card of its own that pops up over the victory card after a first win: the blessing the passage
 * awarded, as a big gem with its name, the item it was set in and what it does.
 */
export class BlessingCard extends Phaser.GameObjects.Container {
  readonly okButton: Button;

  constructor(scene: Phaser.Scene, rune: RuneId, onOk: () => void) {
    const { width: W, height: H } = scene.scale.gameSize;
    super(scene, W / 2, H / 2);
    const info = RUNES[rune];
    const item = ITEMS[info.item];
    const pw = 230 * UI_SCALE;
    const ph = 172 * UI_SCALE;

    const backdrop = scene.add.rectangle(0, 0, W * 2, H * 2, 0x05030d, 0.5).setInteractive();
    const panel = pixelBox(scene, UI.panel, 0, 0, pw, ph);
    const title = scene.add
      .text(0, -ph / 2 + 64, 'New Blessing!', {
        fontFamily: FONT_PIXEL,
        fontSize: '76px',
        fontStyle: 'bold',
        color: '#f4c95d',
        stroke: INK,
        strokeThickness: 10,
      })
      .setOrigin(0.5);
    const glow = scene.add.circle(0, -22, 96, item.color, 0.25);
    const gem = runeIcon(scene, 0, -22, 160, info.item, rune, false);
    const name = scene.add
      .text(0, 90, info.name, {
        fontFamily: FONT_PIXEL,
        fontSize: '44px',
        fontStyle: 'bold',
        color: runeHex(info.item),
        stroke: '#ffffff',
        strokeThickness: 3,
      })
      .setOrigin(0.5);
    const detail = scene.add
      .text(0, 142, info.effect, {
        fontFamily: FONT_READ,
        fontSize: '32px',
        fontStyle: 'bold',
        color: INK,
        align: 'center',
      })
      .setOrigin(0.5);
    this.okButton = new Button(scene, 0, ph / 2 - 52, {
      width: 74 * UI_SCALE,
      height: 24 * UI_SCALE,
      label: 'Nice!',
      fontSize: 28,
      fontFamily: FONT_PIXEL,
      fill: COLOR.correct,
      onTap: onOk,
    });
    this.okButton.label.setStroke('#1f5a36', 6);

    this.add([backdrop, panel, title, glow, gem, name, detail, this.okButton]);
    this.setDepth(210).setScale(0.6).setAlpha(0);
    scene.add.existing(this);
  }

  async appear(): Promise<void> {
    await tweenAsync(this.scene, {
      targets: this,
      scale: 1,
      alpha: 1,
      duration: 300,
      ease: 'Back.out',
    });
  }

  async disappear(): Promise<void> {
    await tweenAsync(this.scene, { targets: this, scale: 0.6, alpha: 0, duration: 200 });
    this.destroy();
  }
}
