import Phaser from 'phaser';
import { FONT_UI } from '../util';
import { EnergyBar } from '../EnergyBar';
import { iconSprite } from '../icons';
import { drawGlossyFill, drawGoldBar } from '../ui/goldFrame';

export const HUD_W = 372;
export const HUD_H = 104;
const BAR_X = 40;
const BAR_W = 310;
const LEAD = 22; // the part of the track the icon covers
const BAR_Y = 12;
const BAR_H = 32;
const EN_Y = 66;
const EN_H = 26;
/** Thickness of the gold frame around each bar. */
const FRAME = 8;

const mix = (a: number, b: number, t: number): number => {
  const ar = (a >> 16) & 255;
  const ag = (a >> 8) & 255;
  const ab = a & 255;
  const r = Math.round(ar + (((b >> 16) & 255) - ar) * t);
  const g = Math.round(ag + (((b >> 8) & 255) - ag) * t);
  const bl = Math.round(ab + ((b & 255) - ab) * t);
  return (r << 16) | (g << 8) | bl;
};

/**
 * The hero's status: a heart and a glossy striped health bar (with a pale trail that drains after a
 * hit, and a warning pulse when low), then a bolt and one segment per point of energy. Both bars
 * wear the gold frame of the battle HUD (ui/goldFrame.ts). Origin is the panel's top-left corner.
 */
export class HeroHud extends Phaser.GameObjects.Container {
  private readonly frame: Phaser.GameObjects.Graphics;
  private readonly hp: Phaser.GameObjects.Graphics;
  private readonly hpText: Phaser.GameObjects.Text;
  private readonly energy: EnergyBar;
  /** A flame and the turns it has left, past the end of the health bar while the hero burns. */
  private readonly burnIcon: Phaser.GameObjects.Sprite;
  private readonly burnText: Phaser.GameObjects.Text;

  private shown: number;
  private ghost: number;
  private pulse = 0;
  private hpTween?: Phaser.Tweens.Tween;
  private ghostTween?: Phaser.Tweens.Tween;

  constructor(
    scene: Phaser.Scene,
    private readonly maxHp: number,
    still = false,
  ) {
    super(scene, 0, 0);
    this.shown = maxHp;
    this.ghost = maxHp;

    this.frame = scene.add.graphics();
    this.hp = scene.add.graphics();
    this.hpText = scene.add
      .text(BAR_X + LEAD + (BAR_W - LEAD) / 2, BAR_Y + BAR_H / 2, '', {
        fontFamily: FONT_UI,
        fontSize: '19px',
        fontStyle: 'bold',
        color: '#ffffff',
      })
      .setOrigin(0.5)
      .setShadow(2, 2, '#000', 3);
    this.energy = new EnergyBar(scene, BAR_X + BAR_W / 2, EN_Y + EN_H / 2, BAR_W, EN_H, 0, 1.7);
    const burnX = BAR_X + BAR_W + 40;
    this.burnIcon = iconSprite(scene, 'move-burn', 40).setPosition(burnX, BAR_Y + BAR_H / 2 - 2);
    this.burnText = scene.add
      .text(burnX + 24, BAR_Y + BAR_H / 2, '', {
        fontFamily: FONT_UI,
        fontSize: '24px',
        fontStyle: 'bold',
        color: '#ffd34d',
      })
      .setOrigin(0, 0.5)
      .setShadow(2, 2, '#000', 3);
    this.add([this.frame, this.hp, this.energy, this.hpText, this.burnIcon, this.burnText]);
    this.setBurn(0);
    this.drawFrame();
    this.drawHp();
    scene.add.existing(this);

    // One slow breath drives the low-health warning.
    if (!still) {
      const t = scene.tweens.addCounter({
        from: 0,
        to: 1,
        duration: 650,
        yoyo: true,
        repeat: -1,
        onUpdate: (c) => {
          if (!this.active) return;
          this.pulse = c.getValue() ?? 0;
          if (this.low) this.drawHp();
        },
      });
      this.once(Phaser.GameObjects.Events.DESTROY, () => t.remove());
    }
  }

  private get low(): boolean {
    return this.shown / this.maxHp <= 0.3 && this.shown > 0;
  }

  /** Moves the health bar to a value; after a hit the pale trail follows a moment later. */
  setHp(value: number, animate = true): void {
    this.hpTween?.remove();
    this.ghostTween?.remove();
    if (!animate) {
      this.shown = value;
      this.ghost = value;
      this.drawHp();
      return;
    }
    const heal = value >= this.shown;
    this.hpTween = this.scene.tweens.addCounter({
      from: this.shown,
      to: value,
      duration: heal ? 400 : 260,
      onUpdate: (t) => {
        this.shown = t.getValue() ?? value;
        if (heal) this.ghost = this.shown;
        this.drawHp();
      },
    });
    if (!heal) this.ghostTo(value, 380);
  }

  private ghostTo(value: number, delay: number): void {
    this.ghostTween = this.scene.tweens.addCounter({
      from: this.ghost,
      to: value,
      delay,
      duration: 520,
      onUpdate: (t) => {
        this.ghost = t.getValue() ?? value;
        this.drawHp();
      },
    });
  }

  /** Turns of burning left (0 hides the flame). */
  setBurn(turns: number): void {
    this.burnIcon.setVisible(turns > 0);
    this.burnText.setVisible(turns > 0).setText(`×${turns}`);
  }

  setEnergy(n: number): void {
    this.energy.setValue(n);
  }

  /** The gold frame around the health bar (EnergyBar draws its own). */
  private drawFrame(): void {
    drawGoldBar(this.frame, BAR_X, BAR_Y, BAR_W, BAR_H, FRAME, 7);
  }

  /** The glowing heart at the left of the health bar; it pales and throbs when health is low. */
  private drawHeart(g: Phaser.GameObjects.Graphics, lit: number): void {
    const cx = BAR_X + 2;
    const cy = BAR_Y + BAR_H / 2 + 1;
    const col = mix(0xff3b5c, 0xffd0d8, lit);
    g.fillStyle(0x000000, 0.35)
      .fillCircle(cx - 8, cy - 4, 10)
      .fillCircle(cx + 8, cy - 4, 10)
      .fillTriangle(cx - 17, cy, cx + 17, cy, cx, cy + 19);
    g.fillStyle(0x7a1420)
      .fillCircle(cx - 8, cy - 6, 12)
      .fillCircle(cx + 8, cy - 6, 12)
      .fillTriangle(cx - 20, cy - 3, cx + 20, cy - 3, cx, cy + 19.5);
    g.fillStyle(col)
      .fillCircle(cx - 8, cy - 6, 10)
      .fillCircle(cx + 8, cy - 6, 10)
      .fillTriangle(cx - 17.5, cy - 3, cx + 17.5, cy - 3, cx, cy + 16);
    g.fillStyle(0xffffff, 0.6).fillCircle(cx - 11, cy - 10, 3.2);
  }

  private drawHp(): void {
    const g = this.hp.clear();
    const pct = Phaser.Math.Clamp(this.shown / this.maxHp, 0, 1);
    const gpct = Phaser.Math.Clamp(this.ghost / this.maxHp, 0, 1);
    const low = this.low;
    const base = low ? mix(0xe0303a, 0xff9a9a, this.pulse) : 0xff4350;
    // Trail: the part of the bar that was just lost.
    const x = BAR_X + LEAD;
    const fullW = BAR_W - LEAD - 3;
    if (gpct > pct)
      g.fillStyle(0xfff0c0, 0.85).fillRoundedRect(
        x,
        BAR_Y + 3,
        Math.max(8, fullW * gpct),
        BAR_H - 6,
        5,
      );
    if (pct > 0)
      drawGlossyFill(
        g,
        x,
        BAR_Y + 3,
        Math.max(10, fullW * pct),
        BAR_H - 6,
        {
          base: mix(base, 0x000000, 0.35),
          main: base,
          stripe: mix(base, 0xffffff, 0.35),
        },
        6,
      );
    this.drawHeart(g, low ? this.pulse : 0);
    this.hpText.setText(`${Math.round(this.shown)} / ${this.maxHp}`);
  }
}
