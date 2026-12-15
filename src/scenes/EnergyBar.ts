import Phaser from 'phaser';
import { TUNING } from '../core/battle/tuning';

const BOLT = [-4, -12, 8, -12, 1, -2, 9, -2, -7, 13, -2, 2, -9, 2];

/**
 * Energy as a neon bolt and a row of segments, one per point out of the maximum (lit green, the
 * rest dim blue). Origin is the centre of the segment track; the bolt sits over its left end, `boltInset` px in.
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
    g.fillStyle(0x3a86c8).fillRoundedRect(left - 3, -h / 2 - 3, w + 6, h + 6, 6);
    g.fillStyle(0x141a3f).fillRoundedRect(left, -h / 2, w, h, 4);
    const gap = 4;
    const sw = (w - lead - 4 - gap * (max - 1)) / max;
    for (let i = 0; i < max; i++) {
      const sx = left + lead + i * (sw + gap);
      const on = i < n;
      g.fillStyle(on ? 0xffd83a : 0x1f3f7a).fillRoundedRect(sx, -h / 2 + 4, sw, h - 8, 2);
      if (on) g.fillStyle(0xffffff, 0.35).fillRect(sx + 1, -h / 2 + 5, sw - 2, 2);
    }
    // Bolt, over the start of the track.
    const pts: { x: number; y: number }[] = [];
    for (let i = 0; i < BOLT.length; i += 2)
      pts.push({ x: bx + BOLT[i]! * s, y: BOLT[i + 1]! * s });
    g.fillStyle(0x000000, 0.35).fillPoints(
      pts.map((p) => ({ x: p.x + 1, y: p.y + 2 })),
      true,
    );
    g.fillStyle(n > 0 ? 0xffd83a : 0x5a6a8a).fillPoints(pts, true);
    g.lineStyle(2, 0x8a5a08, 0.9).strokePoints(pts, true);
  }
}
