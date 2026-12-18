import Phaser from 'phaser';
import { FONT_PIXEL, FONT_READ, tweenAsync } from '../util';
import { pixelBox, UI, UI_SCALE } from '../ui/pixelUi';
import { ITEMS, RUNES, type RuneId } from '../../core/battle/runes';
import { runeHex, runeIcon } from '../runeIcon';

const INK = '#4a2c12';

/** How long the card stays up before it closes by itself (scene time, so ?fast=1 shortens it). */
export const BLESSING_CARD_MS = 5000;

/** A treasure (a Cave Run keepsake) shown on the card instead of a blessing. */
export interface TreasureCardInfo {
  name: string;
  icon: string;
}

/**
 * The card that opens when the player taps a blessing stone (the one the last foe left, or one
 * on the Cave Run's treasure chamber floor): the blessing as a big gem with its name and what it
 * does, or a treasure with its name. It closes by itself.
 */
export class BlessingCard extends Phaser.GameObjects.Container {
  constructor(scene: Phaser.Scene, content: RuneId | TreasureCardInfo) {
    const { width: W, height: H } = scene.scale.gameSize;
    super(scene, W / 2, H / 2);
    const pw = 230 * UI_SCALE;
    const ph = 156 * UI_SCALE;
    const top = -ph / 2;

    const backdrop = scene.add.rectangle(0, 0, W * 2, H * 2, 0x05030d, 0.5).setInteractive();
    const panel = pixelBox(scene, UI.panel, 0, 0, pw, ph);
    const blessing = typeof content === 'string';
    const title = scene.add
      .text(0, top + 64, blessing ? 'New Blessing!' : 'Treasure!', {
        fontFamily: FONT_PIXEL,
        fontSize: '76px',
        fontStyle: 'bold',
        color: '#f4c95d',
        stroke: INK,
        strokeThickness: 10,
      })
      .setOrigin(0.5);
    const info = typeof content === 'string' ? RUNES[content] : null;
    const treasure = typeof content === 'string' ? null : content;
    const glow = scene.add.circle(0, top + 236, 96, info ? ITEMS[info.item].color : 0xf4c95d, 0.25);
    const gem = info
      ? runeIcon(scene, 0, top + 236, 160, info.item, content as RuneId, false)
      : scene.add.text(0, top + 236, treasure!.icon, { fontSize: '120px' }).setOrigin(0.5);
    const name = scene.add
      .text(0, top + 348, info ? info.name : treasure!.name, {
        fontFamily: FONT_PIXEL,
        fontSize: '44px',
        fontStyle: 'bold',
        color: info ? runeHex(info.item) : '#d89a1c',
        stroke: '#ffffff',
        strokeThickness: 3,
      })
      .setOrigin(0.5);
    const detail = scene.add
      .text(0, top + 400, info ? info.effect : 'A keepsake from the cave', {
        fontFamily: FONT_READ,
        fontSize: '32px',
        fontStyle: 'bold',
        color: INK,
        align: 'center',
      })
      .setOrigin(0.5);
    this.add([backdrop, panel, title, glow, gem, name, detail]);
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
