/**
 * Prints the passage maps' layout as JSON for scripts/art/paint_map.py, so the painter keeps its
 * big features (trees, peaks, buildings) clear of the locations and roads without a second copy
 * of their positions.
 *
 *     npx vite-node scripts/art/map_layout.ts
 */
import {
  MAP_NODES,
  TRIAL_NODES,
  trailPath,
  trialPath,
  WORLD_MAPS,
} from '../../src/core/map/worldMap';

const layout = WORLD_MAPS.map((m) => ({
  id: m.id,
  width: m.width,
  stops: [...MAP_NODES, ...TRIAL_NODES]
    .filter((n) => n.map === m.id)
    .map((n) => [n.x, n.y] as const),
  regions: m.regions.map((r) => [r.x, r.y] as const),
  // Points along every road (revealed or not), so big features stay off them.
  roads: [
    ...MAP_NODES.filter((n) => n.map === m.id).map(trailPath),
    ...TRIAL_NODES.filter((n) => n.map === m.id).map(trialPath),
  ].flatMap((path) =>
    path.filter((_, i) => i % 3 === 0).map((p) => [Math.round(p.x), Math.round(p.y)] as const),
  ),
}));
process.stdout.write(JSON.stringify(layout));
