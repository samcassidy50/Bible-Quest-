import type { LeftOutBooks } from '../content/hiddenBooks';
import type { SaveData } from '../progress/progress';
import { cumulative, pointAt, slicePath, smoothPath, type Point } from './roads';

/**
 * The passage maps (original parchment maps). Pure layout data and reveal rules;
 * scenes/map/MapScene.ts draws them. Coordinates are world pixels on a map that is `width` wide
 * and WORLD_H tall (the design height), panned horizontally on phones.
 *
 * Each map is a tree of paths: each location names the one it follows (`after`), always on the
 * same map. On Genesis 1–11, Beginnings is one trail; after it the player chooses a path (Noah,
 * Babel or Sodom), and each path opens on its own. A later map opens when a location on an
 * earlier one is won (`opensAfter`): Joseph in Egypt opens at the end of the Noah path, and the
 * three maps of the Gospel of John (docs/john-plan.md) follow Joseph one after another.
 *
 * A map may list locations whose passages aren't written yet: such a location shows as "coming
 * soon" when it would otherwise be open. A hidden book's maps are listed here too: in a build that
 * leaves the book out, its maps and places are absent, not even "coming soon". The reveal rules must
 * be given both facts about the build (BuildFacts).
 */
export const WORLD_H = 720;

export const MAP_IDS = ['genesis', 'egypt', 'john-1', 'john-2', 'john-3'] as const;
export type MapId = (typeof MAP_IDS)[number];

export type { Point };

export interface MapNode extends Point {
  id: string;
  /** The map this location is on. */
  map: MapId;
  /** The location this one follows (on the same map); a map's first location has none. */
  after?: string;
}

/** A path the player can choose after the location it branches from. */
export interface MapPath {
  name: string;
  /** Ids of its locations, in reading order. */
  ids: readonly string[];
}

export interface WorldMap {
  id: MapId;
  /** The code of the book its passages are from (`GEN`): a build may leave that book out. */
  book: string;
  /** Shown on the plate at the top of the map. */
  title: string;
  /** Short name, for the signpost and the map switch button. */
  short: string;
  width: number;
  /** Region names painted on the map. */
  regions: readonly (Point & { name: string })[];
  /** Paths offered as a choice at a fork. */
  paths: readonly MapPath[];
  /** The location (on an earlier map) whose win opens this map; the first map has none. */
  opensAfter?: string;
  /** Where the signpost to this map stands on the map of `opensAfter`. */
  signpost?: Point;
}

const BEGINNINGS = [
  'gen-001',
  'gen-002',
  'gen-003',
  'gen-004',
  'gen-005',
  'gen-006',
  'gen-007',
  'gen-008',
  'gen-009',
  'gen-010',
  'gen-011',
];
const NOAH = [
  'gen-019',
  'gen-020',
  'gen-021',
  'gen-022',
  'gen-023',
  'gen-024',
  'gen-025',
  'gen-026',
  'gen-027',
];
const BABEL = ['gen-031'];
const SODOM = ['gen-052', 'gen-053', 'gen-054'];

/** Joseph in Egypt (docs/joseph-map-plan.md): one trail, Genesis 37, 39–48 and 50:1-21. */
const JOSEPH = [
  ...[118, 119, 120],
  ...Array.from({ length: 38 }, (_, i) => 124 + i), // 124–161
  ...[166, 167, 168],
].map((n) => `gen-${String(n).padStart(3, '0')}`);

/** The Gospel of John (docs/john-plan.md, content/plans/JHN.json): one trail per map. */
const johnTrail = (from: number, to: number): string[] =>
  Array.from({ length: to - from + 1 }, (_, i) => `jhn-${String(from + i).padStart(3, '0')}`);
const JOHN_1 = johnTrail(1, 34);
const JOHN_2 = johnTrail(35, 67);
const JOHN_3 = johnTrail(68, 102);

/** The paths after Beginnings, offered as a choice at its last location. */
export const MAP_PATHS: readonly MapPath[] = [
  { name: 'Noah and the Flood', ids: NOAH },
  { name: 'The Tower of Babel', ids: BABEL },
  { name: 'Escape from Sodom', ids: SODOM },
];

export const WORLD_MAPS: readonly WorldMap[] = [
  {
    id: 'genesis',
    book: 'GEN',
    title: 'Genesis 1–11 · Beginnings',
    short: 'Beginnings',
    width: 4200,
    regions: [
      { name: 'THE DEEP', x: 190, y: 140 },
      { name: 'EDEN', x: 1380, y: 120 },
      { name: 'ARARAT', x: 3530, y: 645 },
      { name: 'SHINAR', x: 2640, y: 665 },
    ],
    paths: MAP_PATHS,
  },
  {
    id: 'egypt',
    book: 'GEN',
    title: 'Genesis 37–50 · Joseph',
    short: 'Joseph in Egypt',
    width: 4700,
    regions: [
      // Between the road out (along the top) and the road back (along the bottom).
      { name: 'CANAAN', x: 480, y: 380 },
      { name: 'GOSHEN', x: 960, y: 380 },
      { name: 'THE PRISON', x: 1560, y: 380 },
      { name: 'THE NILE', x: 2400, y: 380 },
      { name: 'STOREHOUSES', x: 3300, y: 380 },
      { name: "JOSEPH'S HOUSE", x: 4180, y: 380 },
    ],
    paths: [],
    opensAfter: 'gen-027',
    signpost: { x: 4030, y: 330 },
  },
  {
    id: 'john-1',
    book: 'JHN',
    title: 'John 1–6 · Signs',
    short: 'John: Signs',
    width: 3900,
    regions: [
      { name: 'THE JORDAN', x: 560, y: 380 },
      { name: 'CANA', x: 1130, y: 380 },
      { name: 'JERUSALEM', x: 2060, y: 380 },
      { name: 'SAMARIA', x: 3330, y: 380 },
      { name: 'SEA OF GALILEE', x: 780, y: 670 },
    ],
    paths: [],
    opensAfter: 'gen-168',
    signpost: { x: 200, y: 335 },
  },
  {
    id: 'john-2',
    book: 'JHN',
    title: 'John 7–12 · The Light',
    short: 'John: The Light',
    width: 3900,
    regions: [
      { name: 'THE TEMPLE', x: 1000, y: 380 },
      { name: 'POOL OF SILOAM', x: 2480, y: 380 },
      { name: 'THE SHEEPFOLD', x: 3370, y: 380 },
      { name: 'BETHANY', x: 2300, y: 670 },
      { name: 'ROAD OF PALMS', x: 900, y: 670 },
    ],
    paths: [],
    opensAfter: 'jhn-034',
    signpost: { x: 200, y: 335 },
  },
  {
    id: 'john-3',
    book: 'JHN',
    title: 'John 13–21 · The Hour',
    short: 'John: The Hour',
    width: 4100,
    regions: [
      { name: 'THE UPPER ROOM', x: 900, y: 380 },
      { name: 'THE VINEYARD', x: 2000, y: 380 },
      { name: 'GETHSEMANE', x: 3480, y: 380 },
      { name: 'THE HILL', x: 2700, y: 670 },
      { name: 'THE GARDEN TOMB', x: 1650, y: 670 },
      { name: 'THE LAKE SHORE', x: 520, y: 670 },
    ],
    paths: [],
    opensAfter: 'jhn-067',
    signpost: { x: 200, y: 335 },
  },
];

/**
 * Genesis 1–11, placed by hand along the land: Beginnings starts out in the Deep, comes ashore,
 * winds through Eden and leaves it to the east, where three paths part: Noah north-east past the
 * flood waters toward Ararat, Babel south onto the plain of Shinar, and Sodom east across the
 * plain.
 */
const GENESIS_PLACES: Record<string, [number, number]> = {
  'gen-001': [230, 430],
  'gen-002': [330, 250],
  'gen-003': [540, 180],
  'gen-004': [700, 330],
  'gen-005': [720, 530],
  'gen-006': [950, 560],
  'gen-007': [1130, 430],
  'gen-008': [1250, 250],
  'gen-009': [1500, 190],
  'gen-010': [1640, 370],
  'gen-011': [1850, 470],
  'gen-019': [2040, 320],
  'gen-020': [2190, 170],
  'gen-021': [2410, 140],
  'gen-022': [2620, 230],
  'gen-023': [2830, 150],
  'gen-024': [3050, 250],
  'gen-025': [3320, 360],
  'gen-026': [3580, 300],
  'gen-027': [3800, 180],
  'gen-031': [2420, 560],
  'gen-052': [2300, 400],
  'gen-053': [2700, 440],
  'gen-054': [3080, 560],
};

/** Bends in the road into a Genesis location, in order from the location before it. */
const GENESIS_BENDS: Record<string, Point[]> = {
  'gen-002': [{ x: 200, y: 330 }],
  'gen-004': [{ x: 660, y: 230 }],
  'gen-005': [{ x: 790, y: 430 }],
  'gen-006': [{ x: 830, y: 600 }],
  'gen-007': [{ x: 1090, y: 540 }],
  'gen-009': [{ x: 1380, y: 260 }],
  'gen-010': [{ x: 1620, y: 270 }],
  'gen-011': [{ x: 1720, y: 480 }],
  'gen-019': [{ x: 1980, y: 420 }],
  'gen-021': [{ x: 2290, y: 120 }],
  'gen-022': [{ x: 2540, y: 230 }],
  'gen-024': [{ x: 2960, y: 160 }],
  'gen-025': [{ x: 3220, y: 260 }],
  'gen-027': [{ x: 3730, y: 300 }],
  'gen-031': [
    { x: 2050, y: 590 },
    { x: 2260, y: 520 },
  ],
  'gen-052': [{ x: 2060, y: 450 }],
  'gen-053': [{ x: 2500, y: 360 }],
  'gen-054': [{ x: 2900, y: 560 }],
};

/**
 * Joseph's road, as waypoints a smooth road passes through: east across the top of the map from
 * Canaan (down the caravan road, past the prison, over the Nile, to the storehouses), round
 * Joseph's house at the east end, then back west along the bottom to Goshen. The bends differ in
 * size and length so the road doesn't zigzag evenly. The passages are spread evenly along it.
 */
const JOSEPH_ROAD: Point[] = [
  { x: 200, y: 190 },
  { x: 390, y: 270 },
  { x: 600, y: 210 },
  { x: 740, y: 130 },
  { x: 980, y: 170 },
  { x: 1120, y: 280 },
  { x: 1330, y: 270 },
  { x: 1480, y: 170 },
  { x: 1700, y: 140 },
  { x: 1900, y: 260 },
  { x: 2150, y: 230 },
  { x: 2330, y: 120 },
  { x: 2560, y: 160 },
  { x: 2760, y: 280 },
  { x: 3000, y: 250 },
  { x: 3160, y: 140 },
  { x: 3420, y: 150 },
  { x: 3640, y: 270 },
  { x: 3900, y: 230 },
  { x: 4140, y: 130 },
  { x: 4420, y: 160 },
  { x: 4560, y: 300 },
  { x: 4500, y: 470 },
  { x: 4290, y: 560 },
  { x: 4040, y: 510 },
  { x: 3820, y: 570 },
  { x: 3560, y: 500 },
  { x: 3260, y: 560 },
  { x: 3000, y: 490 },
  { x: 2760, y: 560 },
  { x: 2520, y: 580 },
  { x: 2330, y: 500 },
  { x: 2080, y: 490 },
  { x: 1850, y: 570 },
  { x: 1560, y: 560 },
  { x: 1360, y: 490 },
  { x: 1120, y: 530 },
  { x: 880, y: 580 },
  { x: 640, y: 500 },
  { x: 400, y: 560 },
  { x: 200, y: 480 },
];

/** The point mirrored through `p` from `q`: a phantom end that keeps a road straight there. */
const mirror = (p: Point, q: Point): Point => ({ x: 2 * p.x - q.x, y: 2 * p.y - q.y });

/**
 * A road in two bands, like Joseph's: east along the top, round the east end, back west along the
 * bottom. The heights (one per bend) keep the bends uneven.
 */
function twoBands(width: number, top: readonly number[], bottom: readonly number[]): Point[] {
  const along = (ys: readonly number[], x0: number, x1: number) =>
    ys.map((y, i) => ({
      x: Math.round(x0 + ((x1 - x0) * i) / (ys.length - 1) + (i % 3 === 1 ? 24 : 0)),
      y,
    }));
  return [
    ...along(top, 200, width - 290),
    { x: width - 145, y: 300 },
    { x: width - 200, y: 465 },
    ...along(bottom, width - 420, 200),
  ];
}

const JOHN_1_ROAD = twoBands(
  3900,
  [190, 280, 170, 120, 250, 295, 190, 120, 240, 290, 180, 125, 230, 290, 200, 120, 215, 290, 180],
  [560, 480, 575, 580, 485, 570, 480, 540, 580, 490, 570, 480, 500, 580, 490, 480, 575, 560, 480],
);
const JOHN_2_ROAD = twoBands(
  3900,
  [190, 120, 240, 290, 170, 125, 265, 285, 160, 120, 230, 290, 200, 120, 180, 290, 240, 130, 170],
  [575, 490, 480, 580, 540, 480, 575, 500, 480, 570, 580, 485, 560, 480, 520, 580, 490, 570, 480],
);
const JOHN_3_ROAD = twoBands(
  4100,
  [
    190, 285, 240, 125, 170, 290, 250, 120, 200, 290, 170, 120, 250, 290, 190, 125, 240, 285, 190,
    150,
  ],
  [
    560, 480, 540, 580, 485, 575, 480, 510, 580, 490, 570, 480, 560, 580, 480, 530, 580, 490, 575,
    480,
  ],
);

/** A trail whose passages are spread evenly along one smooth road. */
interface EvenRoad {
  ids: readonly string[];
  path: Point[];
  cum: number[];
  /** Distance along the road of each passage. */
  at: number[];
}

function evenRoad(ids: readonly string[], pts: readonly Point[]): EvenRoad {
  const path = smoothPath([mirror(pts[0]!, pts[1]!), ...pts, mirror(pts.at(-1)!, pts.at(-2)!)], 24);
  const cum = cumulative(path);
  return { ids, path, cum, at: ids.map((_, i) => (cum.at(-1)! * i) / (ids.length - 1)) };
}

const EVEN_ROADS: readonly EvenRoad[] = [
  evenRoad(JOSEPH, JOSEPH_ROAD),
  evenRoad(JOHN_1, JOHN_1_ROAD),
  evenRoad(JOHN_2, JOHN_2_ROAD),
  evenRoad(JOHN_3, JOHN_3_ROAD),
];

const PLACES: Record<string, [number, number]> = { ...GENESIS_PLACES };
for (const { ids, path, cum, at } of EVEN_ROADS)
  ids.forEach((id, i) => {
    const p = pointAt(path, cum, at[i]!);
    PLACES[id] = [Math.round(p.x), Math.round(p.y)];
  });

/** Each location follows the one before it on its trail; a path's first follows `from`. */
function trail(ids: readonly string[], from?: string): [string, string | undefined][] {
  return ids.map((id, i) => [id, i === 0 ? from : ids[i - 1]]);
}

const AFTER = new Map([
  ...trail(BEGINNINGS),
  ...trail(NOAH, 'gen-011'),
  ...trail(BABEL, 'gen-011'),
  ...trail(SODOM, 'gen-011'),
  ...trail(JOSEPH),
  ...trail(JOHN_1),
  ...trail(JOHN_2),
  ...trail(JOHN_3),
]);

const ON_MAP: [MapId, readonly string[]][] = [
  ['genesis', [...BEGINNINGS, ...NOAH, ...BABEL, ...SODOM]],
  ['egypt', JOSEPH],
  ['john-1', JOHN_1],
  ['john-2', JOHN_2],
  ['john-3', JOHN_3],
];

/** Locations in reading order (each map in turn: Beginnings, then each path, then Joseph, then John). */
export const MAP_NODES: readonly MapNode[] = ON_MAP.flatMap(([map, ids]) =>
  ids.map((id) => {
    const [x, y] = PLACES[id]!;
    const after = AFTER.get(id);
    return after ? { id, map, x, y, after } : { id, map, x, y };
  }),
);

const byId = new Map(MAP_NODES.map((n) => [n.id, n]));

export function mapNode(id: string): MapNode | undefined {
  return byId.get(id);
}

export function worldMap(id: MapId): WorldMap {
  return WORLD_MAPS.find((m) => m.id === id)!;
}

/** The locations on one map, in reading order. */
export function nodesOn(map: MapId): MapNode[] {
  return MAP_NODES.filter((n) => n.map === map);
}

/** The location a node follows, if any. */
export function parentOf(node: MapNode): MapNode | undefined {
  return node.after ? byId.get(node.after) : undefined;
}

/** The locations that follow `id` (two or more where the player chooses a path). */
export function childrenOf(id: string): MapNode[] {
  return MAP_NODES.filter((n) => n.after === id);
}

/** The single location that follows `id`, or null at a fork or the end of a path. */
export function nextOnMap(id: string): string | null {
  const kids = childrenOf(id);
  return kids.length === 1 ? kids[0]!.id : null;
}

/** How many locations lie before this one on its trail. */
function depth(node: MapNode): number {
  let d = 0;
  for (let p = parentOf(node); p; p = parentOf(p)) d++;
  return d;
}

/**
 * Side caves (Cave Run trials, core/caveRun): an optional spur off the last passage of a story
 * group. They are not part of the trails above, so a fork, the next passage and where the hero
 * stands never depend on them, and skipping one costs nothing.
 */
export interface TrialNode extends MapNode {
  /** The passage the cave forks off (the last of its group). */
  after: string;
}

export const TRIAL_NODES: readonly TrialNode[] = [
  // The Creation stories (Genesis 1–2): a cave in the hills west of Eden, off "A Helper for Adam".
  { id: 'cave-creation', map: 'genesis', x: 1090, y: 130, after: 'gen-008' },
];

export function trialNode(id: string): TrialNode | undefined {
  return TRIAL_NODES.find((n) => n.id === id);
}

/** The code of the book a passage or a cave belongs to, by the map it stands on; else undefined. */
export function bookOfPlace(id: string): string | undefined {
  const place = trialNode(id) ?? byId.get(id);
  return place && worldMap(place.map).book;
}

/**
 * The passages always won before reaching a passage or a cave, whatever path the player took:
 * everything up its trail, and for a later map, everything before the location that opens it.
 * Side paths and caves are never counted. Null for an id not on any map.
 */
export function alwaysBefore(id: string): string[] | null {
  const cave = trialNode(id);
  const start = cave ? byId.get(cave.after) : byId.get(id);
  if (!start) return null;
  const out: string[] = cave ? [start.id] : [];
  let node: MapNode | undefined = start;
  while (node) {
    const parent: MapNode | undefined = parentOf(node);
    const opens: string | undefined = parent ? undefined : worldMap(node.map).opensAfter;
    node = parent ?? (opens ? byId.get(opens) : undefined);
    if (node) out.push(node.id);
  }
  return out;
}

/** What the reveal rules need to know of this build; src/content/index.ts has the real one. */
export interface BuildFacts {
  /** The books it leaves out (core/content/hiddenBooks.ts). */
  leftOut: LeftOutBooks;
  /** Whether a location's passage is written. */
  isBuilt(id: string): boolean;
}

/**
 * hidden until the passage it forks off is won (or `unlockAll`); open after that; done once the
 * cave has been won. A lost run changes nothing: the cave stays open to try again.
 */
export function trialStates(
  save: SaveData,
  build: BuildFacts,
  unlockAll = false,
): { id: string; state: Exclude<NodeState, 'soon'> }[] {
  return TRIAL_NODES.filter((n) => !isMapLeftOut(n.map, build)).map((n) => {
    if ((save.trials[n.id]?.wins ?? 0) > 0) return { id: n.id, state: 'done' as const };
    if (unlockAll || n.after in save.completed) return { id: n.id, state: 'open' as const };
    return { id: n.id, state: 'hidden' as const };
  });
}

/** True when a map belongs to a book this build leaves out. */
function isMapLeftOut(map: MapId, { leftOut }: BuildFacts): boolean {
  return leftOut.has(worldMap(map).book);
}

/**
 * True once the player may see a map: the first always, a later one after its `opensAfter`, and
 * one of a book left out never.
 */
export function mapUnlocked(
  save: SaveData,
  map: MapId,
  build: BuildFacts,
  unlockAll = false,
): boolean {
  if (isMapLeftOut(map, build)) return false;
  const opens = worldMap(map).opensAfter;
  return unlockAll || !opens || opens in save.completed;
}

/** The maps the player can visit, in order. */
export function unlockedMaps(save: SaveData, build: BuildFacts, unlockAll = false): MapId[] {
  return MAP_IDS.filter((m) => mapUnlocked(save, m, build, unlockAll));
}

/**
 * done = won; open = playable now (a map's first location once the map is unlocked, or one whose
 * trail-mate before it is won); soon = would be open, but its passage isn't written yet;
 * hidden = not yet revealed.
 */
export type NodeState = 'done' | 'open' | 'soon' | 'hidden';

/** The state of every location, except those of books left out. */
export function nodeStates(
  save: SaveData,
  build: BuildFacts,
  unlockAll = false,
): { id: string; state: NodeState }[] {
  return MAP_NODES.filter((n) => !isMapLeftOut(n.map, build)).map((n) => {
    if (n.id in save.completed) return { id: n.id, state: 'done' as const };
    const reachable = n.after ? n.after in save.completed : mapUnlocked(save, n.map, build);
    if (!unlockAll && !reachable) return { id: n.id, state: 'hidden' as const };
    return { id: n.id, state: build.isBuilt(n.id) ? ('open' as const) : ('soon' as const) };
  });
}

/** Visible locations the player hasn't seen appear yet (they get the reveal animation). */
export function newlyRevealed(save: SaveData, build: BuildFacts, unlockAll = false): string[] {
  return nodeStates(save, build, unlockAll)
    .filter((n) => n.state !== 'hidden' && !save.seenOnMap.includes(n.id))
    .map((n) => n.id);
}

/**
 * The newly revealed locations to animate: a single one, or every path of one fork (however many
 * part there). Bigger jumps, like `unlockAll`, just appear.
 */
export function revealsToAnimate(fresh: readonly string[]): string[] {
  const from = fresh.map((id) => byId.get(id)?.after);
  const oneFork = from[0] !== undefined && from.every((after) => after === from[0]);
  return fresh.length === 1 || oneFork ? [...fresh] : [];
}

/**
 * Where the hero stands on a map: at the open location furthest along its trail. When the furthest
 * open locations are the start of a choice of paths, the hero waits at the fork instead.
 */
export function focusNode(
  save: SaveData,
  build: BuildFacts,
  unlockAll = false,
  map: MapId = 'genesis',
): MapNode {
  const states = new Map(nodeStates(save, build, unlockAll).map((s) => [s.id, s.state]));
  const here = nodesOn(map);
  const open = here.filter((n) => states.get(n.id) === 'open');
  const visible = here.filter((n) => states.get(n.id) !== 'hidden');
  const pool = open.length > 0 ? open : visible;
  if (pool.length === 0) return here[0]!;
  const best = Math.max(...pool.map(depth));
  const furthest = pool.filter((n) => depth(n) === best);
  const fork = furthest[0]?.after;
  if (furthest.length > 1 && furthest.every((n) => n.after === fork) && fork)
    return byId.get(fork)!;
  return furthest[0] ?? here[0]!;
}

/** True while the player stands at a fork on this map with no path started yet. */
export function choosingPath(
  save: SaveData,
  build: BuildFacts,
  unlockAll = false,
  map: MapId = 'genesis',
): boolean {
  const fork = focusNode(save, build, unlockAll, map);
  const kids = childrenOf(fork.id);
  return (
    fork.id in save.completed && kids.length > 1 && kids.every((k) => !(k.id in save.completed))
  );
}

/**
 * The map to show when the player opens the passage map: the latest map the player has really
 * opened (by winning, not by `unlockAll`) that has a playable location, so a map whose passages
 * are all still coming soon doesn't take over, and debug unlocking doesn't move the start.
 */
export function startMap(save: SaveData, build: BuildFacts, unlockAll = false): MapId {
  const states = new Map(nodeStates(save, build, unlockAll).map((s) => [s.id, s.state]));
  const playable = unlockedMaps(save, build).filter((m) =>
    nodesOn(m).some((n) => states.get(n.id) === 'open' || states.get(n.id) === 'done'),
  );
  return playable[playable.length - 1] ?? 'genesis';
}

/** A map whose signpost stands on `map` and is unlocked (the next map to travel to), if any. */
export function signpostsOn(
  save: SaveData,
  map: MapId,
  build: BuildFacts,
  unlockAll = false,
): WorldMap[] {
  return WORLD_MAPS.filter(
    (m) =>
      m.opensAfter &&
      m.signpost &&
      mapNode(m.opensAfter)?.map === map &&
      mapUnlocked(save, m.id, build, unlockAll),
  );
}

/**
 * The road into `node` from the location it follows, as a polyline from that location to `node`
 * (empty for a map's first location). Roads bend through their bends (Genesis) or follow their
 * map's one road (Joseph, John), and curve smoothly on through each location into the road after it.
 */
export function trailPath(node: MapNode): Point[] {
  let path = roadCache.get(node.id);
  if (!path) {
    path = buildRoad(node);
    roadCache.set(node.id, path);
  }
  return path;
}

const roadCache = new Map<string, Point[]>();

function buildRoad(node: MapNode): Point[] {
  const a = parentOf(node);
  if (!a) return [];
  const road = EVEN_ROADS.find((r) => r.ids.includes(node.id));
  if (road) {
    const i = road.ids.indexOf(node.id);
    return slicePath(road.path, road.cum, road.at[i - 1]!, road.at[i]!);
  }
  const bends = GENESIS_BENDS[node.id] ?? [];
  // The points either side steer the curve: where the road before `a` comes from, and where the
  // road after `node` goes (its first bend, or the location itself).
  const before = parentOf(a);
  const prev = before
    ? ((GENESIS_BENDS[a.id] ?? []).at(-1) ?? before)
    : mirror(a, bends[0] ?? node);
  const kid = childrenOf(node.id)[0];
  const next = kid ? ((GENESIS_BENDS[kid.id] ?? [])[0] ?? kid) : mirror(node, bends.at(-1) ?? a);
  return smoothPath([prev, a, ...bends, node, next]);
}

/** The short road from a passage to the side cave that forks off it, bowing to one side. */
export function trialPath(node: TrialNode): Point[] {
  const from = mapNode(node.after)!;
  const bend = { x: (from.x + node.x) / 2 - 40, y: (from.y + node.y) / 2 + 20 };
  return smoothPath([mirror(from, bend), from, bend, node, mirror(node, bend)]);
}
