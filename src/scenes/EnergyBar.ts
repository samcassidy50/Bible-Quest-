import Phaser from 'phaser';
import { TUNING } from '../core/battle/tuning';
import { drawGoldBar } from './ui/goldFrame';

const BOLT = [-4, -12, 8, -12, 1, -2, 9, -2, -7, 13, -2, 2, -9, 2];

/**
 * Energy as a bolt and a row of segments in the battle HUD's gold frame, one segment per point
 * out of the maximum (lit gold, the rest dark). Origin is the centre of the segment track; the bolt sits over its left end, `boltInset` px in.
 */
export class EnergyBar extends Phaser.GameObjects.Container {
  private readonly g: Phaser.GameObjects.Graphics;
  private value = 0;

  constructor(
    scene: Phaser.Scene,
    x: number,
    y: number,
    private readonly trackW: number,
    private readonly trackH: number,
    private readonly boltInset = 0,
    private readonly boltScale = 1,
  ) {
    super(scene, x, y);
    this.g = scene.add.graphics();
    this.add(this.g);
    this.draw();
    scene.add.existing(this);
  }

  setValue(n: number): this {
    this.value = n;
    this.draw();
    return this;
  }

  private draw(): void {
    const g = this.g.clear();
    const { trackW: w, trackH: h } = this;
    const max = TUNING.energy.max;
    const n = Phaser.Math.Clamp(Math.round(this.value), 0, max);
    const left = -w / 2;
    const s = this.boltScale;
    const bx = left + this.boltInset;
    const lead = this.boltInset + 9 * s + 3; // track covered by the bolt
    // Track and segments.
    drawGoldBar(g, left, -h / 2, w, h, 8, 6);
    const gap = 4;
    const sw = (w - lead - 4 - gap * (max - 1)) / max;
    for (let i = 0; i < max; i++) {
      const sx = left + lead + i * (sw + gap);
      const on = i < n;
      if (on) {
        g.fillStyle(0xd9831a).fillRoundedRect(sx, -h / 2 + 4, sw, h - 8, 3);
        g.fillStyle(0xffd83a).fillRoundedRect(sx, -h / 2 + 4, sw, (h - 8) * 0.62, {
          tl: 3,
          tr: 3,
          bl: 0,
          br: 0,
        });
        g.fillStyle(0xffffff, 0.45).fillRect(sx + 2, -h / 2 + 6, sw - 4, 2);
      } else {
        g.fillStyle(0x3a2c22).fillRoundedRect(sx, -h / 2 + 4, sw, h - 8, 3);
      }
    }
    // Bolt, over the start of the track.
    const pts: { x: number; y: number }[] = [];
    for (let i = 0; i < BOLT.length; i += 2)
      pts.push({ x: bx + BOLT[i]! * s, y: BOLT[i + 1]! * s });
    g.fillStyle(0x000000, 0.35).fillPoints(
      pts.map((p) => ({ x: p.x + 1, y: p.y + 2 })),
      true,
    );
    g.fillStyle(n > 0 ? 0xffd83a : 0x8a7a6a).fillPoints(pts, true);
    g.lineStyle(2.5, 0x6b3608, 1).strokePoints(pts, true);
  }
}
