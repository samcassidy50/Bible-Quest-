import Phaser from 'phaser';
import { curvePoint } from '../../core/anim/powerUp';
import { createRng } from '../../core/rng';
import { FONT_TITLE, tweenAsync } from '../util';
import type { Point } from './heavyFx';
import { addGlow, LIGHT_RGB } from './light';

/**
 * The light of a right answer (docs/DESIGN.md §2.2): it streams into the hero's sword, the sword
 * catches, and POWER UP! lands over the hero. Pictures only: the scatter comes from its own seeded
 * generators, so it never touches the fight's random numbers.
 */

/** In front of the question card (depth 100) as it drops away. */
const FRONT = 110;
/** Behind the fighters, in front of the backdrop. */
const BEHIND = -1;

/** Deep gold: added onto a bright blue sky, a paler one turns white. */
const SPARK_RGB = '255,176,40';

const STAR_SIZE = 64;

/** A slim four-pointed sparkle, white at the heart and gold at the tips. */
function starTexture(textures: Phaser.Textures.TextureManager): string {
  const key = 'fx-star';
  if (textures.exists(key)) return key;
  const tex = textures.createCanvas(key, STAR_SIZE, STAR_SIZE)!;
  const ctx = tex.getContext();
  const r = STAR_SIZE / 2;
  const light = ctx.createRadialGradient(r, r, 0, r, r, r);
  light.addColorStop(0, '#ffffff');
  light.addColorStop(0.35, '#fff3c4');
  light.addColorStop(1, '#ffc53d');
  ctx.fillStyle = light;
  ctx.beginPath();
  ctx.moveTo(r, 0);
  for (const [x, y] of [
    [STAR_SIZE, r],
    [r, STAR_SIZE],
    [0, r],
    [r, 0],
  ] as const) {
    // Each side curves in close to the middle, which is what makes the points slim.
    ctx.quadraticCurveTo(r + (x - r) * 0.1, r + (y - r) * 0.1, x, y);
  }
  ctx.fill();
  tex.refresh();
  return key;
}

/** Streams `count` sparks from the answer (scattered over `width` px) into the sword at `to`. */
export function streamSparks(
  scene: Phaser.Scene,
  from: Point & { width: number },
  to: Point,
  count: number,
  ms: number,
): void {
  const rng = createRng(41);
  for (let i = 0; i < count; i++) {
    const start = {
      x: from.x + (rng.next() - 0.5) * from.width,
      y: from.y + (rng.next() - 0.5) * 50,
    };
    const bend = {
      x: (start.x + to.x) / 2 + (rng.next() - 0.5) * 260,
      y: Math.min(start.y, to.y) - 30 - rng.next() * 150,
    };
    const spark = addGlow(scene, start.x, start.y, 34 + rng.next() * 36, 0, {
      rgb: i % 3 ? SPARK_RGB : LIGHT_RGB,
    }).setDepth(FRONT);
    const size = spark.scale;
    const flight = { u: 0 };
    scene.tweens.add({
      targets: flight,
      u: 1,
      delay: (i / count) * ms * 0.45,
      duration: ms * 0.55,
      ease: 'Quad.in',
      onUpdate: () => {
        const at = curvePoint(start, bend, to, flight.u);
        spark
          .setPosition(at.x, at.y)
          .setAlpha(Math.min(1, flight.u * 8 + 0.4))
          .setScale(size * (1 - 0.5 * flight.u));
      },
      onComplete: () => spark.destroy(),
    });
  }
}

/** The sword catches light: a soft burst at its tip, a ring along the ground and rising motes. */
export function igniteSword(
  scene: Phaser.Scene,
  tip: Point,
  feet: Point,
  /** The first one of a fight is bigger. */
  big: boolean,
): void {
  // One soft burst that only fades: nothing on screen blinks.
  const burst = addGlow(scene, tip.x, tip.y, big ? 420 : 300, 1, { rgb: LIGHT_RGB });
  scene.tweens.add({
    targets: burst,
    alpha: 0,
    scale: burst.scale * 1.5,
    duration: 420,
    ease: 'Quad.out',
    onComplete: () => burst.destroy(),
  });
  const star = scene.add
    .image(tip.x, tip.y, starTexture(scene.textures))
    .setBlendMode(Phaser.BlendModes.ADD)
    .setScale(0.4);
  scene.tweens.add({
    targets: star,
    scale: big ? 3.2 : 2.4,
    alpha: 0,
    angle: 45,
    duration: 460,
    ease: 'Quad.out',
    onComplete: () => star.destroy(),
  });
  const ring = scene.add
    .ellipse(feet.x, feet.y, big ? 420 : 320, big ? 96 : 74)
    .setStrokeStyle(7, 0xffd34d, 0.95)
    .setScale(0.12)
    .setDepth(BEHIND);
  scene.tweens.add({
    targets: ring,
    scale: 1,
    alpha: 0,
    duration: 520,
    ease: 'Cubic.out',
    onComplete: () => ring.destroy(),
  });

  const rng = createRng(43);
  const texture = starTexture(scene.textures);
  for (let i = 0; i < (big ? 16 : 10); i++) {
    // Every third mote is a sparkle, the rest are soft points of light.
    const x = feet.x + (rng.next() * 2 - 1) * 120;
    const y = feet.y - rng.next() * 30;
    const mote =
      i % 3
        ? addGlow(scene, x, y, 20 + rng.next() * 22, 0, { rgb: SPARK_RGB })
        : scene.add.image(x, y, texture).setScale(0.3 + rng.next() * 0.25);
    const delay = rng.next() * 200;
    const duration = 450 + rng.next() * 350;
    scene.tweens.add({
      targets: mote,
      alpha: { from: 1, to: 0 },
      y: y - 90 - rng.next() * 170,
      delay,
      duration,
      ease: 'Quad.out',
      onComplete: () => mote.destroy(),
    });
    if (i % 3 === 0) mote.setAlpha(0);
  }
  // Dust pushed out along the ground on both sides.
  for (const side of [-1, 1]) {
    for (let i = 0; i < 4; i++) {
      const puff = scene.add
        .circle(feet.x + side * 40, feet.y - 4, 9 + rng.next() * 9, 0xe8d8b4, 0.6)
        .setDepth(BEHIND);
      scene.tweens.add({
        targets: puff,
        x: feet.x + side * (90 + i * 34),
        y: feet.y - 10 - rng.next() * 18,
        scale: 1.8,
        alpha: 0,
        duration: 480,
        ease: 'Quad.out',
        onComplete: () => puff.destroy(),
      });
    }
  }
}

/**
 * POWER UP! slams in centred on `x`, a shine sweeps across it over `ms`, and sparkles twinkle off
 * its corners. It is kept inside the screen edges (`margin` px). Fade and destroy it when done.
 */
export function powerUpText(
  scene: Phaser.Scene,
  x: number,
  y: number,
  ms: number,
  margin: number,
): Phaser.GameObjects.Container {
  const style = { fontFamily: FONT_TITLE, fontSize: '68px', fontStyle: 'bold' };
  const text = scene.add
    .text(0, 0, 'POWER UP!', { ...style, color: '#ffd34d', stroke: '#5a2d00', strokeThickness: 10 })
    .setOrigin(0.5)
    .setShadow(0, 5, '#000000', 6, true, true);
  // The same words in white, seen only through a narrow window that slides across. Its stroke is
  // clear but just as thick, so both texts measure the same and line up.
  const shine = scene.add
    .text(0, 0, 'POWER UP!', {
      ...style,
      color: '#ffffff',
      stroke: 'rgba(0,0,0,0)',
      strokeThickness: 10,
    })
    .setOrigin(0.5)
    .setCrop(0, 0, 0, 0);
  const half = text.width / 2;
  const sparkles = (
    [
      [-half + 6, -30, 0.7],
      [half - 4, -24, 0.9],
      [half * 0.45, 34, 0.55],
      [-half * 0.55, 32, 0.5],
    ] as const
  ).map(([sx, sy, size], i) => {
    const s = scene.add.image(sx, sy, starTexture(scene.textures)).setScale(0);
    scene.tweens.add({
      targets: s,
      scale: size,
      angle: 45,
      delay: 90 + i * 60,
      duration: 170,
      yoyo: true,
      ease: 'Sine.inOut',
    });
    return s;
  });

  const left = half + margin;
  const right = Math.max(left, scene.scale.gameSize.width - left);
  const box = scene.add
    .container(Phaser.Math.Clamp(x, left, right), y, [text, shine, ...sparkles])
    .setDepth(FRONT)
    .setScale(1.9)
    .setAlpha(0);
  void tweenAsync(scene, { targets: box, scale: 1, alpha: 1, duration: 170, ease: 'Back.out' });
  const band = 46;
  const sweep = { x: -band };
  scene.tweens.add({
    targets: sweep,
    x: text.width,
    delay: ms * 0.3,
    duration: ms * 0.7,
    onUpdate: () => {
      const from = Math.max(0, sweep.x);
      shine.setCrop(from, 0, Math.max(0, sweep.x + band - from), text.height);
    },
  });
  return box;
}

/**
 * Holds the whole scene still for `ms` as a blow lands. Counted in game frames, not with the
 * scene's own clock, because that is what stops. Does nothing if it is already holding.
 */
export function hitStop(scene: Phaser.Scene, ms: number): void {
  const speed = scene.time.timeScale;
  if (speed === 0) return;
  let left = ms / speed;
  scene.time.timeScale = 0;
  scene.tweens.timeScale = 0;
  const release = () => {
    scene.events.off(Phaser.Scenes.Events.UPDATE, tick);
    scene.events.off(Phaser.Scenes.Events.SHUTDOWN, release);
    scene.time.timeScale = speed;
    scene.tweens.timeScale = speed;
  };
  const tick = (_time: number, delta: number) => {
    left -= delta;
    if (left <= 0) release();
  };
  scene.events.on(Phaser.Scenes.Events.UPDATE, tick);
  scene.events.once(Phaser.Scenes.Events.SHUTDOWN, release);
}
