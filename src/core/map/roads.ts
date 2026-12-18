/**
 * Road geometry for the passage maps: smooth winding paths through points, walking along them by
 * distance, and cutting them into dashes. Pure maths; core/map/worldMap.ts decides where the
 * roads go.
 */

export interface Point {
  x: number;
  y: number;
}

/**
 * A smooth curve (Catmull-Rom) through `pts`, as a polyline with `steps` points per span. The
 * first and last points steer the curve's ends but are not part of it, so a road between two
 * stops can bend the way the roads before and after it run.
 */
export function smoothPath(pts: readonly Point[], steps = 16): Point[] {
  if (pts.length < 4) throw new Error('smoothPath needs a point before and after the road');
  const out: Point[] = [];
  for (let i = 1; i < pts.length - 2; i++) {
    const p0 = pts[i - 1]!;
    const p1 = pts[i]!;
    const p2 = pts[i + 1]!;
    const p3 = pts[i + 2]!;
    for (let k = 0; k < steps; k++) {
      const t = k / steps;
      const t2 = t * t;
      const t3 = t2 * t;
      const at = (a: number, b: number, c: number, d: number) =>
        0.5 *
        (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push({ x: at(p0.x, p1.x, p2.x, p3.x), y: at(p0.y, p1.y, p2.y, p3.y) });
    }
  }
  const end = pts[pts.length - 2]!;
  out.push({ x: end.x, y: end.y });
  return out;
}

/** Distance along a polyline at each of its points (starts at 0). */
export function cumulative(path: readonly Point[]): number[] {
  const cum = [0];
  for (let i = 1; i < path.length; i++)
    cum.push(cum[i - 1]! + Math.hypot(path[i]!.x - path[i - 1]!.x, path[i]!.y - path[i - 1]!.y));
  return cum;
}

/** The point `d` along a polyline (clamped to its ends), given its cumulative distances. */
export function pointAt(path: readonly Point[], cum: readonly number[], d: number): Point {
  const total = cum[cum.length - 1]!;
  const dd = Math.min(Math.max(d, 0), total);
  let i = 1;
  while (i < cum.length - 1 && cum[i]! < dd) i++;
  const span = cum[i]! - cum[i - 1]! || 1;
  const k = (dd - cum[i - 1]!) / span;
  const a = path[i - 1]!;
  const b = path[i] ?? a;
  return { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k };
}

/** The point a fraction `k` (0..1) of the way along a polyline. */
export function pointAlong(path: readonly Point[], k: number): Point {
  const cum = cumulative(path);
  return pointAt(path, cum, cum[cum.length - 1]! * k);
}

/** The part of a polyline between distances `from` and `to` along it. */
export function slicePath(
  path: readonly Point[],
  cum: readonly number[],
  from: number,
  to: number,
): Point[] {
  const out = [pointAt(path, cum, from)];
  for (let i = 0; i < path.length; i++) if (cum[i]! > from && cum[i]! < to) out.push(path[i]!);
  out.push(pointAt(path, cum, to));
  return out;
}

/**
 * Dashes along a polyline, drawn only up to `progress` (0..1) of its length, so a trail can "draw
 * itself" when a new location is revealed. Returns [x1, y1, x2, y2] segments.
 */
export function dashedPath(
  path: readonly Point[],
  progress = 1,
  dash = 14,
  gap = 10,
): [number, number, number, number][] {
  const cum = cumulative(path);
  const limit = cum[cum.length - 1]! * Math.min(1, Math.max(0, progress));
  const out: [number, number, number, number][] = [];
  for (let d = 0; d < limit; d += dash + gap) {
    const a = pointAt(path, cum, d);
    const b = pointAt(path, cum, Math.min(d + dash, limit));
    out.push([a.x, a.y, b.x, b.y]);
  }
  return out;
}
