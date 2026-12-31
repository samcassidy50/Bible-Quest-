import Phaser from 'phaser';
import { FONT_UI } from '../util';

const STEEL = 0xaab4c2;

/** Labelled health bar that animates between values, with a steel stretch on its end for armor. */
export class HpBar extends Phaser.GameObjects.Container {
  private readonly bar: Phaser.GameObjects.Graphics;
  private readonly valueText: Phaser.GameObjects.Text;
  readonly nameText: Phaser.GameObjects.Text;
  private shown: number;
  private target: number;
  /** Armor left, and what it started at (0 = this foe has none). */
  private armor = 0;
  private maxArmor = 0;
  /** The animation toward `target`; a new value, a reset or destroying the bar stops it. */
  private tween?: Phaser.Tweens.Tween;
  private armorTween?: Phaser.Tweens.Tween;

  constructor(
    scene: Phaser.Scene,
    x: number,
    y: number,
    readonly widthPx: number,
    private readonly color: number,
    name: string,
    private max: number,
    maxArmor = 0,
  ) {
    super(scene, x, y);
    this.shown = max;
    this.target = max;
    this.armor = this.maxArmor = maxArmor;
    this.nameText = scene.add
      .text(-widthPx / 2, -14, name, {
        fontFamily: FONT_UI,
        fontSize: '20px',
        fontStyle: 'bold',
        color: '#ffffff',
      })
      .setOrigin(0, 1)
      .setShadow(2, 2, '#000000', 2);
    this.valueText = scene.add
      .text(widthPx / 2, -14, '', { fontFamily: FONT_UI, fontSize: '18px', color: '#ffffff' })
      .setOrigin(1, 1)
      .setShadow(2, 2, '#000000', 2);
    this.bar = scene.add.graphics();
    this.add([this.bar, this.nameText, this.valueText]);
    this.draw();
    this.once(Phaser.GameObjects.Events.DESTROY, () => {
      this.tween?.stop();
      this.armorTween?.stop();
    });
    scene.add.existing(this);
  }

  reset(name: string, max: number, maxArmor = 0): void {
    this.tween?.stop();
    this.max = max;
    this.shown = max;
    this.target = max;
    this.armorTween?.stop();
    this.armor = this.maxArmor = maxArmor;
    this.nameText.setText(name);
    this.draw();
  }

  /** The value the bar is showing, or animating toward. */
  get value(): number {
    return this.target;
  }

  setValue(value: number, animate = true): void {
    this.target = value;
    this.tween?.stop();
    if (!animate) {
      this.shown = value;
      this.draw();
      return;
    }
    this.tween = this.scene.tweens.addCounter({
      from: this.shown,
      to: value,
      duration: 350,
      onUpdate: (t) => {
        this.shown = t.getValue() ?? value;
        this.draw();
      },
    });
  }

  /** Wears the armor stretch down to `value`. */
  setArmor(value: number): void {
    if (this.maxArmor === 0) return;
    this.armorTween?.stop();
    this.armorTween = this.scene.tweens.addCounter({
      from: this.armor,
      to: value,
      duration: 350,
      onUpdate: (t) => {
        this.armor = t.getValue() ?? value;
        this.draw();
      },
    });
  }

  private draw(): void {
    const w = this.widthPx;
    const h = 18;
    // Health and armor share the bar, so a point of either is just as long.
    const all = this.max + this.maxArmor;
    const pct = Phaser.Math.Clamp(this.shown / all, 0, 1);
    this.bar.clear();
    this.bar.fillStyle(0x000000, 0.6).fillRoundedRect(-w / 2 - 3, -3, w + 6, h + 6, 8);
    this.bar.fillStyle(0x3a3150).fillRoundedRect(-w / 2, 0, w, h, 6);
    if (pct > 0)
      this.bar.fillStyle(this.color).fillRoundedRect(-w / 2, 0, Math.max(12, w * pct), h, 6);
    const armor = Math.round(this.armor);
    if (armor > 0) {
      const from = -w / 2 + w * pct;
      const len = Math.max(6, (w * this.armor) / all);
      this.bar.fillStyle(STEEL).fillRoundedRect(from, 0, len, h, 6);
      this.bar.fillStyle(0xffffff, 0.45).fillRect(from + 4, 3, Math.max(0, len - 8), 3);
      this.bar.fillStyle(0x4a5362).fillRect(from, 0, 2, h);
    }
    const hp = Math.round(this.shown);
    this.valueText.setText(armor > 0 ? `${hp} +${armor}` : `${hp} / ${this.max}`);
    // The longest names of armored foes would run into the numbers.
    const room = w - this.valueText.width - 10;
    this.nameText.setScale(this.maxArmor > 0 ? Math.min(1, room / this.nameText.width) : 1);
  }
}
