import Phaser from 'phaser';
import { drawGlossyFill, drawGoldBar } from '../ui/goldFrame';

type BadgeStyle = 'won' | 'current' | 'locked';

/**
 * The fights in a battle as one gold-framed progress bar, centred on `cx` at height `y`. Its
 * striped green fill grows one step for every fight won; each step ends in a sword badge hanging
 * over the bar: gold once that fight is won, glowing for the current fight, dark with an orange
 * rim for the rest.
 */
export function drawWaveBar(
  g: Phaser.GameObjects.Graphics,
  cx: number,
  y: number,
  fights: number,
  won: number,
): void {
  const bw = Math.max(300, 140 * fights);
  const bh = 22;
  const bx = cx - bw / 2;
  const top = y - bh / 2;
  drawGoldBar(g, bx, top, bw, bh, 11, 8);
  // Striped green fill, as far as the last fight won.
  if (won > 0)
    drawGlossyFill(g, bx, top, (bw * won) / fights, bh, {
      base: 0x3f8f1c,
      main: 0x6cc531,
      stripe: 0xa8ec5c,
    });
  // One sword badge at the end of each step.
  for (let i = 0; i < fights; i++) {
    const x = bx + (bw * (i + 1)) / fights - (i === fights - 1 ? 6 : 0);
    const style = i < won ? 'won' : i === won ? 'current' : 'locked';
    drawSwordBadge(g, x, y + 1, 1.3, style);
  }
}

const BADGE_PALETTES: Record<
  BadgeStyle,
  { rim: number; lit: number; shade: number; guard: number; guardShade: number; grip: number }
> = {
  won: {
    rim: 0x7a3c06,
    lit: 0xfff09a,
    shade: 0xf2a61f,
    guard: 0xffc43a,
    guardShade: 0xd9831a,
    grip: 0x9c4f17,
  },
  current: {
    rim: 0xffd34d,
    lit: 0x86625a,
    shade: 0x5e4038,
    guard: 0x9a6a4e,
    guardShade: 0x6e4a36,
    grip: 0x3e2a22,
  },
  locked: {
    rim: 0xe0892a,
    lit: 0x6b4c42,
    shade: 0x4a3229,
    guard: 0x7a5440,
    guardShade: 0x553a2c,
    grip: 0x33231c,
  },
};

/** A chunky upright sword badge (beveled blade, curled guard, grip, pommel) centred on x, y. */
function drawSwordBadge(
  g: Phaser.GameObjects.Graphics,
  x: number,
  y: number,
  k: number,
  style: BadgeStyle,
): void {
  const pal = BADGE_PALETTES[style];
  const P = (pts: number[], dx = 0, dy = 0): Phaser.Types.Math.Vector2Like[] => {
    const out: Phaser.Types.Math.Vector2Like[] = [];
    for (let j = 0; j < pts.length; j += 2)
      out.push({ x: x + pts[j]! * k + dx, y: y + pts[j + 1]! * k + dy });
    return out;
  };
  const blade = [0, -24, 6, -17, 6, 3, -6, 3, -6, -17];
  const bladeLeft = [0, -24, 0, 3, -6, 3, -6, -17];
  const guard = { x: x - 13 * k, y: y + 3 * k, w: 26 * k, h: 6 * k };
  const grip = { x: x - 2.6 * k, y: y + 9 * k, w: 5.2 * k, h: 9 * k };
  const pommel = { x, y: y + 20.5 * k, r: 4 * k };
  const ends = [-13, 13].map((ex) => ({ x: x + ex * k, y: y + 6 * k, r: 3.8 * k }));
  // Soft glow behind the current fight's sword.
  if (style === 'current') {
    g.fillStyle(0xffd34d, 0.18).fillCircle(x, y, 30 * k);
    g.fillStyle(0xffe27a, 0.22).fillCircle(x, y, 22 * k);
  }
  // Drop shadow, then the rim: every piece stroked thick so the outline wraps the silhouette.
  const silhouette = (color: number, alpha: number, dx: number, dy: number, line: number) => {
    g.lineStyle(line, color, alpha).fillStyle(color, alpha);
    g.fillPoints(P(blade, dx, dy), true).strokePoints(P(blade, dx, dy), true, true);
    g.fillRoundedRect(guard.x + dx, guard.y + dy, guard.w, guard.h, 2 * k);
    g.strokeRoundedRect(guard.x + dx, guard.y + dy, guard.w, guard.h, 2 * k);
    for (const e of ends) g.fillCircle(e.x + dx, e.y + dy, e.r + line / 2);
    g.fillRect(grip.x + dx - line / 2, grip.y + dy, grip.w + line, grip.h);
    g.fillCircle(pommel.x + dx, pommel.y + dy, pommel.r + line / 2);
  };
  silhouette(0x000000, 0.35, 2, 3, 6);
  silhouette(pal.rim, 1, 0, 0, 6);
  // Pieces, each with a light and a shaded half like a bevel.
  g.fillStyle(pal.grip).fillRect(grip.x, grip.y, grip.w, grip.h);
  g.fillStyle(0x000000, 0.25);
  for (let gy = 2; gy < 9; gy += 3) g.fillRect(grip.x, grip.y + gy * k, grip.w, 1.2 * k);
  g.fillStyle(pal.guardShade).fillCircle(pommel.x, pommel.y, pommel.r);
  g.fillStyle(pal.guard).fillCircle(pommel.x - 0.8 * k, pommel.y - 0.8 * k, pommel.r * 0.65);
  g.fillStyle(pal.guardShade).fillRoundedRect(guard.x, guard.y, guard.w, guard.h, 2 * k);
  g.fillStyle(pal.guard).fillRoundedRect(guard.x, guard.y, guard.w, guard.h * 0.5, {
    tl: 2 * k,
    tr: 2 * k,
    bl: 0,
    br: 0,
  });
  for (const e of ends) {
    g.fillStyle(pal.guardShade).fillCircle(e.x, e.y, e.r);
    g.fillStyle(pal.guard).fillCircle(e.x - 0.6 * k, e.y - 0.6 * k, e.r * 0.6);
  }
  g.fillStyle(pal.shade).fillPoints(P(blade), true);
  g.fillStyle(pal.lit).fillPoints(P(bladeLeft), true);
  if (style === 'won') {
    g.fillStyle(0xffffff, 0.85).fillPoints(P([-1.5, -19, -1.5, 0, -3.5, 0, -3.5, -16.5]), true);
  }
}
