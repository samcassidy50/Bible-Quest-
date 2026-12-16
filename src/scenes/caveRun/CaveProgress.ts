import Phaser from 'phaser';
import { drawGlossyFill, drawGoldBar } from '../ui/goldFrame';

const BAR_H = 22;

/**
 * The Cave Run's progress: the battle HUD's gold-framed bar, one step per right answer needed,
 * with a treasure chest hanging over its end that opens once the run is won. Origin is the
 * centre of the bar.
 */
export class CaveProgress extends Phaser.GameObjects.Container {
  private readonly g: Phaser.GameObjects.Graphics;
  private shown = 0;
  private target = 0;
  private won = false;
  private tween?: Phaser.Tweens.Tween;

  constructor(
    scene: Phaser.Scene,
    x: number,
    y: number,
    private readonly barW: number,
    private readonly steps: number,
  ) {
    super(scene, x, y);
    this.g = scene.add.graphics();
    this.add(this.g);
    this.draw();
    scene.add.existing(this);
  }

  /** Right answers so far; the fill grows to it. `won` opens the chest. */
  setProgress(correct: number, won: boolean, animate = true): this {
    const to = Phaser.Math.Clamp(correct, 0, this.steps);
    if (to === this.target && won === this.won) return this;
    this.target = to;
    this.won = won;
    this.tween?.remove();
    if (!animate) {
      this.shown = to;
      this.draw();
      return this;
    }
    this.tween = this.scene.tweens.addCounter({
      from: this.shown,
      to,
      duration: 450,
      ease: 'Cubic.easeOut',
      onUpdate: (t) => {
        this.shown = t.getValue() ?? to;
        this.draw();
      },
      onComplete: () => this.draw(),
    });
    this.draw();
    return this;
  }

  private draw(): void {
    const g = this.g.clear();
    const w = this.barW;
    const x = -w / 2;
    const y = -BAR_H / 2;
    drawGoldBar(g, x, y, w, BAR_H, 11, 8);
    // The chest covers the bar's end, so the steps fill the track up to it.
    const reach = w - 26;
    if (this.shown > 0)
      drawGlossyFill(g, x, y, (reach * this.shown) / this.steps, BAR_H, {
        base: 0x3f8f1c,
        main: 0x6cc531,
        stripe: 0xa8ec5c,
      });
    // A small gold stud between steps.
    for (let i = 1; i < this.steps; i++) {
      const sx = x + (reach * i) / this.steps;
      const lit = i <= this.shown;
      g.fillStyle(0x6b3608).fillCircle(sx, 0, 5.5);
      g.fillStyle(lit ? 0xffd34d : 0x8a6a40).fillCircle(sx, 0, 4);
      g.fillStyle(0xffffff, lit ? 0.7 : 0.25).fillCircle(sx - 1.2, -1.4, 1.4);
    }
    this.drawChest(g, w / 2 - 2, 1, 1.6, this.won);
  }

  /** A chunky treasure chest badge centred on x, y: domed lid, gold bands and lock; open shows gold. */
  private drawChest(
    g: Phaser.GameObjects.Graphics,
    x: number,
    y: number,
    k: number,
    open: boolean,
  ): void {
    const R = (rx: number, ry: number, rw: number, rh: number) =>
      [x + rx * k, y + ry * k, rw * k, rh * k] as const;
    const rim = 0x4a2408;
    const wood = 0x9a5c26;
    const woodDark = 0x6e3d16;
    const band = 0xffc43a;
    const bandDark = 0xd9831a;
    if (open) {
      g.fillStyle(0xffd34d, 0.2).fillCircle(x, y - 4 * k, 30 * k);
      g.fillStyle(0xffe27a, 0.3).fillCircle(x, y - 4 * k, 21 * k);
    }
    // Drop shadow and rim.
    g.fillStyle(0x000000, 0.35).fillRoundedRect(...R(-16 + 2, -6 + 3, 32, 22), 4 * k);
    g.fillStyle(rim).fillRoundedRect(...R(-17, -5, 34, 22), 4 * k);
    if (open) {
      // Lid swung back behind the box, then a heap of gold inside.
      g.fillStyle(rim).fillRoundedRect(...R(-17, -22, 34, 15), {
        tl: 8 * k,
        tr: 8 * k,
        bl: 0,
        br: 0,
      });
      g.fillStyle(woodDark).fillRoundedRect(...R(-15, -20, 30, 12), {
        tl: 7 * k,
        tr: 7 * k,
        bl: 0,
        br: 0,
      });
      g.fillStyle(bandDark).fillRect(...R(-3, -20, 6, 12));
      g.fillStyle(0xd9831a).fillEllipse(x, y - 5 * k, 28 * k, 10 * k);
      g.fillStyle(0xffd34d).fillEllipse(x, y - 6.5 * k, 24 * k, 8 * k);
      g.fillStyle(0xfff3b0)
        .fillCircle(x - 6 * k, y - 8 * k, 2.2 * k)
        .fillCircle(x + 4 * k, y - 9 * k, 2 * k)
        .fillCircle(x + 9 * k, y - 6.5 * k, 1.6 * k);
    } else {
      // Domed lid.
      g.fillStyle(rim).fillRoundedRect(...R(-17, -17, 34, 14), {
        tl: 9 * k,
        tr: 9 * k,
        bl: 0,
        br: 0,
      });
      g.fillStyle(wood).fillRoundedRect(...R(-15, -15, 30, 11), {
        tl: 7 * k,
        tr: 7 * k,
        bl: 0,
        br: 0,
      });
      g.fillStyle(0xffffff, 0.18).fillRoundedRect(...R(-12, -13.5, 24, 3), 1.5 * k);
      g.fillStyle(band).fillRect(...R(-3, -15, 6, 11));
    }
    // Box.
    g.fillStyle(woodDark).fillRect(...R(-15, -3, 30, 18));
    g.fillStyle(wood).fillRect(...R(-15, -3, 30, 9));
    g.fillStyle(bandDark).fillRect(...R(-15, -4, 30, 3.5));
    g.fillStyle(band).fillRect(...R(-15, -4, 30, 1.8));
    g.fillStyle(bandDark).fillRect(...R(-3, -3, 6, 18));
    g.fillStyle(band).fillRect(...R(-3, -3, 3, 18));
    // Lock plate.
    g.fillStyle(rim).fillRoundedRect(...R(-4.5, -1, 9, 9), 1.5 * k);
    g.fillStyle(band).fillRoundedRect(...R(-3.5, 0, 7, 7), 1.5 * k);
    g.fillStyle(rim)
      .fillCircle(x, y + 2.8 * k, 1.3 * k)
      .fillRect(...R(-0.6, 3, 1.2, 3));
  }
}
