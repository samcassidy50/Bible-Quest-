import Phaser from 'phaser';
import { FONT_UI } from '../util';
import { EnergyBar } from '../EnergyBar';

export const HUD_W = 372;
export const HUD_H = 104;
const BAR_X = 40;
const BAR_W = 310;
const LEAD = 22; // the part of the track the icon covers
const BAR_Y = 16;
const BAR_H = 32;
const EN_Y = 62;
const EN_H = 26;
const OUTLINE = 0x3a86c8;
const TRACK = 0x0f1538;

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
 * The hero's status panel, in a neon game-UI style: a glowing heart and a glossy health bar (with
 * a pale trail that drains after a hit, and a warning pulse when low), then a bolt and one segment
 * per point of energy. Origin is the panel's top-left corner.
 */
export class HeroHud extends Phaser.GameObjects.Container {
  private readonly frame: Phaser.GameObjects.Graphics;
  private readonly hp: Phaser.GameObjects.Graphics;
  private readonly hpText: Phaser.GameObjects.Text;
  private readonly energy: EnergyBar;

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
    this.add([this.frame, this.hp, this.energy, this.hpText]);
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

  setEnergy(n: number): void {
    this.energy.setValue(n);
  }

  /** A dark navy glass plate with a thin blue rim. */
  private drawFrame(): void {
    const g = this.frame;
    g.fillStyle(0x000000, 0.35).fillRoundedRect(3, 5, HUD_W, HUD_H, 16);
    g.fillStyle(0x0a0f2e, 0.88).fillRoundedRect(0, 0, HUD_W, HUD_H, 16);
    g.fillStyle(0xffffff, 0.06).fillRoundedRect(3, 3, HUD_W - 6, 22, {
      tl: 13,
      tr: 13,
      bl: 0,
      br: 0,
    });
    g.lineStyle(2, OUTLINE, 0.9).strokeRoundedRect(0, 0, HUD_W, HUD_H, 16);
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
    // Track.
    g.fillStyle(OUTLINE).fillRoundedRect(BAR_X - 3, BAR_Y - 3, BAR_W + 6, BAR_H + 6, 8);
    g.fillStyle(TRACK).fillRoundedRect(BAR_X, BAR_Y, BAR_W, BAR_H, 6);
    // Trail: the part of the bar that was just lost.
    if (gpct > pct)
      g.fillStyle(0xfff0c0, 0.85).fillRoundedRect(
        BAR_X + LEAD,
        BAR_Y + 3,
        Math.max(8, (BAR_W - LEAD - 3) * gpct),
        BAR_H - 6,
        4,
      );
    if (pct > 0) {
      const fw = Math.max(8, (BAR_W - LEAD - 3) * pct);
      const x = BAR_X + LEAD;
      const y = BAR_Y + 3;
      const h = BAR_H - 6;
      g.fillStyle(mix(base, 0x000000, 0.25)).fillRoundedRect(x, y, fw, h, 4);
      g.fillStyle(base).fillRoundedRect(x, y, fw, h * 0.62, {
        tl: 4,
        tr: Math.min(4, fw / 2),
        bl: 0,
        br: 0,
      });
      g.fillStyle(0xffffff, 0.4).fillRoundedRect(x + 4, y + 2, Math.max(0, fw - 8), 3, 1.5);
    }
    this.drawHeart(g, low ? this.pulse : 0);
    this.hpText.setText(`${Math.round(this.shown)} / ${this.maxHp}`);
  }
}
