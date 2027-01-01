import Phaser from 'phaser';
import { createRng, type Rng } from '../../core/rng';
import { tweenAsync } from '../util';
import { addGlow, LIGHT_RGB, orbTexture } from './light';

/**
 * The light, wind and water around a foe's heavy attack (scenes/battle/Fighter.ts). Pictures only:
 * the scatter comes from its own seeded generators, so it never touches the fight's random numbers.
 */
export interface Point {
  x: number;
  y: number;
}

/** The colour of a foe's power: `glow` as `r,g,b` for soft light, `line` for drawn shapes. */
export interface Tint {
  glow: string;
  line: number;
}

const rgbOf = (color: number) => `${color >> 16},${(color >> 8) & 255},${color & 255}`;

/** Layers of a bolt, outside in: width in px, colour and opacity. */
const LAYERS = [
  [46, 0xffa81e, 0.16],
  [28, 0xffbe32, 0.34],
  [15, 0xffdc5a, 0.95],
  [7, 0xfffdf0, 1],
] as const;

/** Behind the fighters, in front of the backdrop. */
const BEHIND = -1;

/** A jagged path between two points: straight at both ends, wandering most in the middle. */
function zigzag(rng: Rng, from: Point, to: Point, sway: number, steps: number): Point[] {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const len = Math.hypot(dx, dy) || 1;
  return Array.from({ length: steps + 1 }, (_, i) => {
    const u = i / steps;
    const off = (rng.next() * 2 - 1) * sway * Math.sin(Math.PI * u);
    return { x: from.x + dx * u - (dy / len) * off, y: from.y + dy * u + (dx / len) * off };
  });
}

function stroke(g: Phaser.GameObjects.Graphics, path: Point[], width: number): void {
  for (const [size, color, alpha] of LAYERS) {
    g.lineStyle(size * width, color, alpha);
    g.beginPath().moveTo(path[0]!.x, path[0]!.y);
    for (const p of path.slice(1)) g.lineTo(p.x, p.y);
    g.strokePath();
  }
}

/** One great forked bolt, drawn `reach` (0..1) of the way to its target. */
function drawBolt(
  g: Phaser.GameObjects.Graphics,
  rng: Rng,
  from: Point,
  to: Point,
  reach: number,
  width: number,
): void {
  g.clear();
  if (width <= 0) return;
  const main = zigzag(rng, from, to, 46, 9);
  const shown = main.slice(0, Math.max(2, Math.ceil(main.length * reach)));
  for (const at of [2, 4, 6]) {
    const start = shown[at];
    if (!start) continue;
    const side = rng.next() < 0.5 ? -1 : 1;
    const tip = { x: start.x + side * (60 + rng.next() * 90), y: start.y + 50 + rng.next() * 90 };
    stroke(g, zigzag(rng, start, tip, 20, 4), width * 0.4);
  }
  stroke(g, shown, width);
}

/** Sparks of light drawn in to a point over `ms`, as a foe gathers its strength. */
export function gatherSparks(
  scene: Phaser.Scene,
  x: number,
  y: number,
  ms: number,
  tint: Tint,
): void {
  const rng = createRng(7);
  const count = 26;
  for (let i = 0; i < count; i++) {
    const angle = rng.next() * Math.PI * 2;
    const far = 170 + rng.next() * 130;
    const spark = addGlow(
      scene,
      x + Math.cos(angle) * far,
      y + Math.sin(angle) * far * 0.8,
      44,
      0,
      {
        rgb: i % 3 ? tint.glow : LIGHT_RGB,
      },
    );
    const delay = (i / count) * ms * 0.65;
    const duration = ms * 0.35;
    scene.tweens.add({ targets: spark, alpha: 1, delay, duration: duration * 0.4 });
    scene.tweens.add({
      targets: spark,
      x,
      y,
      displayWidth: 16,
      displayHeight: 16,
      delay,
      duration,
      ease: 'Quad.in',
      onComplete: () => spark.destroy(),
    });
  }
}

/** Darkens the scene behind the fighters by `depth` (0..1). Returns how to bring the light back. */
export function darkenSky(scene: Phaser.Scene, ms: number, depth = 0.62): () => void {
  const { width, height } = scene.scale.gameSize;
  const shade = scene.add
    .rectangle(width / 2, height / 2, width * 1.2, height * 1.2, 0x070a1c)
    .setAlpha(0)
    .setDepth(BEHIND);
  scene.tweens.add({ targets: shade, alpha: depth, duration: ms });
  return () =>
    void scene.tweens.add({
      targets: shade,
      alpha: 0,
      duration: 450,
      onComplete: () => shade.destroy(),
    });
}

/** The blow lands: a burst of light, rings racing out along the ground and sparks thrown up. */
export function groundBlast(
  scene: Phaser.Scene,
  x: number,
  y: number,
  groundY: number,
  tint: Tint,
): void {
  // One soft burst that only fades: nothing on screen blinks.
  const burst = addGlow(scene, x, y, 620, 0.95, { rgb: LIGHT_RGB });
  scene.tweens.add({
    targets: burst,
    alpha: 0,
    scale: burst.scale * 1.5,
    duration: 520,
    ease: 'Quad.out',
    onComplete: () => burst.destroy(),
  });
  for (const [size, delay] of [
    [430, 0],
    [290, 110],
  ] as const) {
    const ring = scene.add
      .ellipse(x, groundY, size, size / 4)
      .setStrokeStyle(8, tint.line, 0.95)
      .setScale(0.12)
      .setDepth(BEHIND);
    scene.tweens.add({
      targets: ring,
      scale: 1,
      alpha: 0,
      delay,
      duration: 520,
      ease: 'Cubic.out',
      onComplete: () => ring.destroy(),
    });
  }
  const rng = createRng(19);
  for (let i = 0; i < 18; i++) {
    const spark = addGlow(scene, x, groundY - 14, 26 + rng.next() * 26, 1, { rgb: tint.glow });
    const dx = (rng.next() * 2 - 1) * 250;
    const up = 60 + rng.next() * 190;
    const duration = 420 + rng.next() * 320;
    scene.tweens.add({ targets: spark, x: x + dx, duration });
    scene.tweens.add({
      targets: spark,
      y: groundY - up,
      duration: duration / 2,
      yoyo: true,
      ease: 'Quad.out',
      onComplete: () => spark.destroy(),
    });
    scene.tweens.add({
      targets: spark,
      alpha: 0,
      delay: duration * 0.55,
      duration: duration * 0.45,
    });
  }
}

/** How long each shot from a distance takes to land once it starts. */
export const SHOT_MS = { bolt: 110, gale: 260, blast: 920 } as const;

/**
 * A giant bolt from `from` to `to`, calling `onImpact` as it arrives. It crackles there for a
 * moment, then thins away.
 */
export async function lightningStrike(
  scene: Phaser.Scene,
  from: Point,
  to: Point,
  groundY: number,
  tint: Tint,
  onImpact: () => void,
): Promise<void> {
  const rng = createRng(41);
  const g = scene.add.graphics();
  const muzzle = addGlow(scene, from.x, from.y, 260, 0.9, { rgb: tint.glow });
  const state = { reach: 0, width: 1.1, beat: 0 };
  let beat = -1;
  // The bolt takes a new path a few times a second rather than every frame, at a steady brightness.
  const draw = () => {
    const now = Math.floor(state.beat);
    if (now === beat && state.reach >= 1 && state.width >= 1) return;
    beat = now;
    drawBolt(g, rng, from, to, state.reach, state.width);
  };
  const run = (props: Partial<typeof state>, duration: number) =>
    tweenAsync(scene, { targets: state, ...props, duration, onUpdate: draw });
  await run({ reach: 1 }, SHOT_MS.bolt);
  drawBolt(g, rng, from, to, 1, state.width);
  groundBlast(scene, to.x, to.y, groundY, tint);
  onImpact();
  await run({ beat: 5 }, 450);
  scene.tweens.add({ targets: muzzle, alpha: 0, duration: 180 });
  await run({ width: 0 }, 180);
  g.destroy();
  muzzle.destroy();
}

/**
 * A ball of power swells at `from`, then flies to `to` and bursts there. `onRelease` is called as it
 * leaves the foe, `onImpact` as it lands.
 */
export async function powerBlast(
  scene: Phaser.Scene,
  from: Point,
  to: Point,
  groundY: number,
  tint: Tint,
  onRelease: () => void,
  onImpact: () => void,
): Promise<void> {
  const key = orbTexture(scene.textures, {
    heart: '255,255,255',
    body: tint.glow,
    rim: rgbOf(tint.line),
  });
  const halo = addGlow(scene, from.x, from.y, 60, 0.8, { rgb: tint.glow });
  const orb = scene.add.image(from.x, from.y, key).setDisplaySize(16, 16);
  scene.tweens.add({ targets: halo, displayWidth: 420, displayHeight: 420, duration: 620 });
  await tweenAsync(scene, {
    targets: orb,
    displayWidth: 170,
    displayHeight: 170,
    duration: 620,
    ease: 'Back.out',
  });
  onRelease();
  const ms = SHOT_MS.blast - 620;
  // Embers dropped along its path.
  for (let i = 1; i < 9; i++) {
    const u = (i / 9) ** 2;
    const ember = addGlow(
      scene,
      from.x + (to.x - from.x) * u,
      from.y + (to.y - from.y) * u,
      130 - i * 5,
      0,
      { rgb: tint.glow },
    );
    scene.tweens.add({
      targets: ember,
      alpha: { from: 0.85, to: 0 },
      delay: (i / 9) * ms,
      duration: 380,
      onComplete: () => ember.destroy(),
    });
  }
  await tweenAsync(scene, {
    targets: [orb, halo],
    x: to.x,
    y: to.y,
    duration: ms,
    ease: 'Quad.in',
  });
  groundBlast(scene, to.x, to.y, groundY, tint);
  onImpact();
  scene.tweens.add({ targets: halo, alpha: 0, duration: 260, onComplete: () => halo.destroy() });
  await tweenAsync(scene, {
    targets: orb,
    displayWidth: 330,
    displayHeight: 330,
    alpha: 0,
    duration: 260,
    ease: 'Quad.out',
  });
  orb.destroy();
}

/** Steps along each streak of wind. */
const RIBBON = 12;

/** One streak of a gale: how far across the blast it runs, when, and how it curls. */
interface Streak {
  lane: number;
  start: number;
  length: number;
  width: number;
  wave: number;
}

/** A howling gale from a foe's mouth, widening until it swallows `to`. */
export async function gale(
  scene: Phaser.Scene,
  from: Point,
  to: Point,
  groundY: number,
  tint: Tint,
  onImpact: () => void,
): Promise<void> {
  const rng = createRng(23);
  const streaks: Streak[] = Array.from({ length: 46 }, (_, i) => ({
    lane: rng.next() * 2 - 1,
    start: rng.next(),
    length: 0.22 + rng.next() * 0.24,
    width: i % 3 ? 6 + rng.next() * 8 : 20 + rng.next() * 12,
    wave: rng.next() * Math.PI * 2,
  }));
  const g = scene.add.graphics();
  const far = { x: to.x - 190, y: to.y + 10 };
  const state = { time: 0, power: 0 };
  const at = (s: Streak, u: number): Point => ({
    x: from.x + (far.x - from.x) * u,
    y:
      from.y +
      (far.y - from.y) * u +
      s.lane * (12 + 112 * u) +
      Math.sin(u * 9 + s.wave - state.time * 5) * 13 * u,
  });
  const draw = () => {
    g.clear();
    for (const [grow, color, alpha] of [
      [12, tint.line, 0.35],
      [0, 0xffffff, 0.8],
    ] as const)
      for (const s of streaks) {
        const head = ((s.start + state.time * 1.7) % 1) * 1.3;
        const tail = Math.max(0, head - s.length);
        const tip = Math.min(1, head, state.power * 1.2);
        if (tip - tail < 0.03) continue;
        // A smooth ribbon, thin at both ends and thickest in the middle.
        const top: Point[] = [];
        const under: Point[] = [];
        for (let i = 0; i <= RIBBON; i++) {
          const u = tail + ((tip - tail) * i) / RIBBON;
          const p = at(s, u);
          const half = ((s.width + grow) / 2) * Math.sin((Math.PI * i) / RIBBON) * (0.5 + u * 0.9);
          top.push({ x: p.x, y: p.y - half });
          under.unshift({ x: p.x, y: p.y + half });
        }
        g.fillStyle(color, alpha * Math.min(1, state.power) * Math.min(1, (1.3 - head) * 4));
        g.fillPoints([...top, ...under], true);
      }
  };
  const run = (props: Partial<typeof state>, duration: number) =>
    tweenAsync(scene, { targets: state, ...props, duration, onUpdate: draw });
  await run({ time: 0.35, power: 1 }, SHOT_MS.gale);
  groundBlast(scene, to.x, to.y, groundY, tint);
  onImpact();
  await run({ time: 1.3 }, 720);
  await run({ time: 1.6, power: 0 }, 220);
  g.destroy();
}

/** Speed lines and puffs of `dust` (its colour) left behind a foe rushing from `fromX` to `toX`. */
export function rushTrail(
  scene: Phaser.Scene,
  fromX: number,
  toX: number,
  groundY: number,
  height: number,
  ms: number,
  tint: Tint,
  dust = 0xd9c7a4,
): void {
  const rng = createRng(31);
  const count = 16;
  for (let i = 0; i < count; i++) {
    const u = i / count;
    const x = fromX + (toX - fromX) * u;
    const line = scene.add
      .rectangle(
        x + 60,
        groundY - 20 - rng.next() * height * 0.9,
        90 + rng.next() * 130,
        3 + rng.next() * 5,
        tint.line,
        1,
      )
      .setAlpha(0);
    const puff = scene.add
      .circle(x + 40, groundY - 6, 12 + rng.next() * 16, dust, 1)
      .setAlpha(0)
      .setDepth(BEHIND);
    // The rush speeds up, so its marks come quicker toward the end.
    const delay = Math.sqrt(u) * ms;
    scene.tweens.add({
      targets: line,
      alpha: { from: 0.75, to: 0 },
      x: line.x + 70,
      delay,
      duration: 260,
      onComplete: () => line.destroy(),
    });
    scene.tweens.add({
      targets: puff,
      alpha: { from: 0.8, to: 0 },
      scale: 2.1,
      y: puff.y - 26,
      delay,
      duration: 520,
      onComplete: () => puff.destroy(),
    });
  }
}

/** A wave breaks at `x`: a curtain of water is thrown up and falls back as drops. */
export function splash(scene: Phaser.Scene, x: number, groundY: number, tint: Tint): void {
  const rng = createRng(37);
  for (let i = 0; i < 46; i++) {
    const big = i < 16;
    const drop = scene.add.circle(
      x + (rng.next() * 2 - 1) * 70,
      groundY - 8,
      big ? 15 + rng.next() * 17 : 5 + rng.next() * 8,
      [tint.line, 0xffffff, 0x2f8fd8][i % 3]!,
      0.92,
    );
    const duration = 520 + rng.next() * 380;
    const up = (big ? 90 : 150) + rng.next() * 210;
    scene.tweens.add({ targets: drop, x: drop.x + (rng.next() * 2 - 1) * 260, duration });
    scene.tweens.add({
      targets: drop,
      y: groundY - up,
      duration: duration * 0.45,
      yoyo: true,
      ease: 'Quad.out',
    });
    scene.tweens.add({
      targets: drop,
      scale: 0.3,
      alpha: 0,
      delay: duration * 0.5,
      duration: duration * 0.45,
      onComplete: () => drop.destroy(),
    });
  }
}
