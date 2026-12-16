import Phaser from 'phaser';

/**
 * The battle HUD's shared look: a beveled gold frame (dark rim, gold body with a bright upper
 * bevel) around a dark track, and glossy striped fills. Used by the fights progress bar, the
 * health and energy bars, and the round action buttons.
 */
export const GOLD = {
  rim: 0x8a4a0a,
  body: 0xe08a1c,
  bevel: 0xffb938,
  shine: 0xfff0b0,
  inner: 0x6b3608,
  track: 0x1b1512,
  trackLow: 0x2e2620,
} as const;

/**
 * A gold frame around the rectangle x, y, w, h (the track inside, `radius` its corners), `t` px
 * thick. Fills the track dark.
 */
export function drawGoldBar(
  g: Phaser.GameObjects.Graphics,
  x: number,
  y: number,
  w: number,
  h: number,
  t = 11,
  radius = 8,
): void {
  const ro = radius + t * 0.6;
  g.fillStyle(0x000000, 0.3).fillRoundedRect(
    x - t - 1,
    y - t + 2,
    w + 2 * t + 2,
    h + 2 * t + 2,
    ro,
  );
  g.fillStyle(GOLD.rim).fillRoundedRect(x - t - 2, y - t - 2, w + 2 * t + 4, h + 2 * t + 4, ro + 2);
  g.fillStyle(GOLD.body).fillRoundedRect(x - t, y - t, w + 2 * t, h + 2 * t, ro);
  g.fillStyle(GOLD.bevel).fillRoundedRect(x - t, y - t, w + 2 * t, (h + 2 * t) * 0.55, {
    tl: ro,
    tr: ro,
    bl: radius * 0.75,
    br: radius * 0.75,
  });
  g.fillStyle(GOLD.shine, 0.8).fillRoundedRect(x - 4, y - t + 2, w + 8, Math.max(2, t * 0.27), 2);
  g.fillStyle(GOLD.inner).fillRoundedRect(x - 4, y - 4, w + 8, h + 8, radius + 2);
  g.fillStyle(GOLD.track).fillRoundedRect(x - 2, y - 2, w + 4, h + 4, radius + 1);
  g.fillStyle(GOLD.trackLow).fillRoundedRect(x, y + h * 0.55, w, h * 0.45, {
    tl: 0,
    tr: 0,
    bl: radius,
    br: radius,
  });
}

/**
 * A glossy fill from x to x + w: a darker base, the main colour, diagonal light stripes every
 * `step` px, and a white shine along the top.
 */
export function drawGlossyFill(
  g: Phaser.GameObjects.Graphics,
  x: number,
  y: number,
  w: number,
  h: number,
  colors: { base: number; main: number; stripe: number },
  radius = 8,
  step = 26,
): void {
  if (w <= 0) return;
  const r = Math.min(radius, w / 2, h / 2);
  g.fillStyle(colors.base).fillRoundedRect(x, y, w, h, r);
  g.fillStyle(colors.main).fillRoundedRect(x, y, w, h - Math.max(3, h * 0.18), r);
  g.fillStyle(colors.stripe, 0.85);
  const lean = h * 0.7;
  for (let sx = x - h; sx < x + w; sx += step) {
    const xs = [sx, sx + step * 0.46, sx + step * 0.46 + lean, sx + lean].map((v) =>
      Phaser.Math.Clamp(v, x + 4, x + w - 4),
    );
    g.fillPoints(
      [
        { x: xs[0]!, y: y + h - 5 },
        { x: xs[1]!, y: y + h - 5 },
        { x: xs[2]!, y: y + 2 },
        { x: xs[3]!, y: y + 2 },
      ],
      true,
    );
  }
  g.fillStyle(0xffffff, 0.3).fillRoundedRect(
    x + 5,
    y + 3,
    Math.max(0, w - 10),
    Math.max(2, h * 0.16),
    2,
  );
}

/** A round gold-framed button face of radius r centred on 0, 0, its centre filled with `face`. */
export function drawGoldRing(g: Phaser.GameObjects.Graphics, r: number, face: number): void {
  const t = Math.max(7, r * 0.13);
  g.fillStyle(0x000000, 0.35).fillCircle(2, 4, r + 2);
  g.fillStyle(GOLD.rim).fillCircle(0, 0, r + 2);
  g.fillStyle(GOLD.body).fillCircle(0, 0, r);
  // Bright upper bevel: the top half of the gold body.
  g.fillStyle(GOLD.bevel);
  g.slice(0, 0, r, Math.PI, 0, false).fillPath();
  g.fillStyle(GOLD.shine, 0.7);
  g.slice(0, 0, r - 2, Math.PI * 1.15, Math.PI * 1.55, false).fillPath();
  g.fillStyle(GOLD.inner).fillCircle(0, 0, r - t + 2);
  g.fillStyle(face).fillCircle(0, 0, r - t);
  // Soft gloss on the face's upper half.
  g.fillStyle(0xffffff, 0.08);
  g.slice(0, 0, r - t - 2, Math.PI, 0, false).fillPath();
}
