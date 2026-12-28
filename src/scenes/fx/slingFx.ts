import Phaser from 'phaser';
import { stopTweensOnDestroy, tweenAsync } from '../util';
import { addGlow, GOLD_RGB } from './light';

/**
 * The Shepherd's Sling, drawn in code: the sling whirling over the hero's hand, the stone in
 * flight, and the stars that circle a stunned foe's head. The hero's frames leave the sling out, so
 * it can whirl smoothly; core/anim/slingHands.ts says where the hand is.
 */

export interface Point {
  x: number;
  y: number;
}

const DEPTH = 100;
const CORD = 0x8a5a34;
const CORD_DARK = 0x3b2414;
const STONE = 0xb5bec6;
const STONE_DARK = 0x555664;

function drawStone(g: Phaser.GameObjects.Graphics, x: number, y: number, r: number): void {
  g.fillStyle(CORD_DARK).fillCircle(x, y, r + 2.5);
  g.fillStyle(STONE_DARK).fillCircle(x, y, r);
  g.fillStyle(STONE).fillCircle(x - r * 0.18, y - r * 0.18, r * 0.78);
  g.fillStyle(0xffffff, 0.8).fillCircle(x - r * 0.35, y - r * 0.4, r * 0.25);
}

/**
 * Whirls a loaded sling `lift` px above the hand, faster and faster, until the returned function
 * is called. `handNow` is asked every frame, so the cord stays in the hand as the hero sways.
 */
export function whirlSling(scene: Phaser.Scene, handNow: () => Point, lift: number): () => void {
  const g = scene.add.graphics().setDepth(DEPTH);
  // A flat ring, as if seen a little from the side.
  const rx = 74;
  const ry = 30;
  const first = handNow();
  const centre = { x: first.x - 8, y: first.y - lift };
  const at = (a: number) => ({
    x: centre.x + Math.cos(a) * rx,
    y: centre.y + Math.sin(a) * ry,
  });
  const state = { turn: 0 };
  const draw = () => {
    const a = state.turn * Math.PI * 2;
    const hand = handNow();
    g.clear();
    // The blur of the stone behind itself.
    for (let i = 8; i > 0; i--) {
      const p = at(a - i * 0.16);
      g.fillStyle(0xfff1b8, 0.06 * (9 - i)).fillCircle(p.x, p.y, 11 - i * 0.7);
    }
    const p = at(a);
    // The cord trails a little behind the stone, so it bows rather than standing stiff.
    const lag = at(a - 0.7);
    const cord = new Phaser.Curves.QuadraticBezier(
      new Phaser.Math.Vector2(hand.x, hand.y),
      new Phaser.Math.Vector2((hand.x + lag.x) / 2, (hand.y + lag.y) / 2 + 10),
      new Phaser.Math.Vector2(p.x, p.y),
    ).getPoints(10);
    g.lineStyle(5, CORD_DARK).strokePoints(cord);
    g.lineStyle(2, CORD).strokePoints(cord);
    drawStone(g, p.x, p.y, 10);
  };
  const spin = scene.tweens.add({
    targets: state,
    turn: 2.6,
    duration: 640,
    ease: 'Quad.in',
    onUpdate: draw,
  });
  draw();
  return () => {
    spin.stop();
    g.destroy();
  };
}

/** The stone flies from the hero's hand to its mark; a right answer's trails light behind it. */
export async function flyStone(
  scene: Phaser.Scene,
  from: Point,
  to: Point,
  lit: boolean,
): Promise<void> {
  const g = scene.add.graphics();
  drawStone(g, 0, 0, 12);
  const stone = scene.add.container(from.x, from.y, [g]).setDepth(DEPTH + 1);
  if (lit) stone.addAt(addGlow(scene, 0, 0, 90, 0.9, { rgb: GOLD_RGB }), 0);
  const trail = scene.add.graphics().setDepth(DEPTH);
  const past: Point[] = [];
  const rise = lit ? 36 : 70; // a wrong answer's stone is lobbed, not hurled
  const state = { t: 0 };
  await tweenAsync(scene, {
    targets: state,
    t: 1,
    duration: lit ? 260 : 420,
    ease: 'Linear',
    onUpdate: () => {
      const { t } = state;
      stone.setPosition(
        from.x + (to.x - from.x) * t,
        from.y + (to.y - from.y) * t - Math.sin(t * Math.PI) * rise,
      );
      if (!lit) return;
      past.push({ x: stone.x, y: stone.y });
      if (past.length > 12) past.shift();
      trail.clear();
      for (let i = 1; i < past.length; i++) {
        const k = i / past.length;
        const [a, b] = [past[i - 1]!, past[i]!];
        trail.lineStyle(20 * k, 0xffd34d, 0.35 * k).lineBetween(a.x, a.y, b.x, b.y);
        trail.lineStyle(8 * k, 0xfff6c2, 0.8 * k).lineBetween(a.x, a.y, b.x, b.y);
      }
    },
  });
  stone.destroy();
  scene.tweens.add({
    targets: trail,
    alpha: 0,
    duration: 180,
    onComplete: () => trail.destroy(),
  });
}

/** Three gold stars going round and round, for over a foe's head. */
export class DizzyStars extends Phaser.GameObjects.Container {
  private readonly stars: Phaser.GameObjects.Text[];

  constructor(scene: Phaser.Scene, x: number, y: number, radius: number, still = false) {
    super(scene, x, y);
    this.stars = [0, 1, 2].map(() =>
      scene.add
        .text(0, 0, '★', { fontSize: '34px', color: '#ffd34d', stroke: '#3a1d08' })
        .setStroke('#3a1d08', 6)
        .setOrigin(0.5),
    );
    this.add(this.stars);
    const state = { a: 0.4 };
    const place = () =>
      this.stars.forEach((s, i) => {
        const a = state.a + (i * Math.PI * 2) / 3;
        const near = Math.sin(a);
        s.setPosition(Math.cos(a) * radius, near * radius * 0.28).setScale(0.85 + near * 0.2);
      });
    place();
    if (still) return;
    const spin = scene.tweens.add({
      targets: state,
      a: state.a + Math.PI * 2,
      duration: 1500,
      repeat: -1,
      onUpdate: place,
    });
    this.once(Phaser.GameObjects.Events.DESTROY, () => spin.stop());
    stopTweensOnDestroy(this, this);
  }
}
