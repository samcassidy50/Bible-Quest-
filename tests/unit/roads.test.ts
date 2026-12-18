import { describe, expect, it } from 'vitest';
import {
  cumulative,
  dashedPath,
  pointAlong,
  pointAt,
  slicePath,
  smoothPath,
} from '../../src/core/map/roads';

const line = [
  { x: 0, y: 0 },
  { x: 100, y: 0 },
  { x: 200, y: 0 },
];

describe('roads', () => {
  it('a smooth path passes through its inner points, not the steering ends', () => {
    const pts = [
      { x: -100, y: 0 },
      { x: 0, y: 0 },
      { x: 100, y: 80 },
      { x: 200, y: 0 },
      { x: 300, y: 0 },
    ];
    const path = smoothPath(pts, 8);
    expect(path[0]).toEqual({ x: 0, y: 0 });
    expect(path.at(-1)).toEqual({ x: 200, y: 0 });
    expect(path).toContainEqual({ x: 100, y: 80 });
    expect(path).toHaveLength(2 * 8 + 1);
    expect(() => smoothPath(pts.slice(0, 3))).toThrow();
  });

  it('measures and walks a polyline by distance', () => {
    expect(cumulative(line)).toEqual([0, 100, 200]);
    const cum = cumulative(line);
    expect(pointAt(line, cum, 150)).toEqual({ x: 150, y: 0 });
    expect(pointAt(line, cum, -5)).toEqual({ x: 0, y: 0 });
    expect(pointAt(line, cum, 999)).toEqual({ x: 200, y: 0 });
    expect(pointAlong(line, 0.25)).toEqual({ x: 50, y: 0 });
  });

  it('slices the part of a polyline between two distances', () => {
    expect(slicePath(line, cumulative(line), 50, 150)).toEqual([
      { x: 50, y: 0 },
      { x: 100, y: 0 },
      { x: 150, y: 0 },
    ]);
  });

  it('dashes cover the path with gaps, and stop at the given progress', () => {
    const full = dashedPath(line, 1, 14, 10);
    expect(full.length).toBe(Math.ceil(200 / 24));
    expect(full[0]![2]).toBeCloseTo(14);
    expect(full[1]![0]).toBeCloseTo(24);
    const half = dashedPath(line, 0.5, 14, 10);
    expect(Math.max(...half.map((d) => d[2]))).toBeLessThanOrEqual(100.001);
    expect(dashedPath(line, 0)).toEqual([]);
    expect(dashedPath(line, 2).length).toBe(full.length);
  });
});
