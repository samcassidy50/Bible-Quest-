import { describe, expect, it } from 'vitest';
import { BUILD, ENCOUNTERS, TRIALS } from '../../src/content';
import { NO_BOOKS } from '../../src/core/content/hiddenBooks';
import {
  childrenOf,
  choosingPath,
  focusNode,
  mapNode,
  MAP_NODES,
  MAP_PATHS,
  mapUnlocked,
  newlyRevealed,
  nextOnMap,
  nodeStates,
  nodesOn,
  parentOf,
  revealsToAnimate,
  signpostsOn,
  startMap,
  trailPath,
  trialPath,
  trialNode,
  trialStates,
  TRIAL_NODES,
  unlockedMaps,
  worldMap,
  type BuildFacts,
  WORLD_H,
  WORLD_MAPS,
} from '../../src/core/map/worldMap';
import {
  markSeenOnMap,
  newSave,
  recordTrialWin,
  recordVictory,
} from '../../src/core/progress/progress';

/** A build with every book, and every passage written. */
const ALL: BuildFacts = { leftOut: NO_BOOKS, isBuilt: () => true };

const won = (...ids: string[]) => ids.reduce((s, id) => recordVictory(s, id, 1, 1).save, newSave());

const BEGINNINGS = Array.from({ length: 11 }, (_, i) => `gen-${String(i + 1).padStart(3, '0')}`);
const open = (s: ReturnType<typeof newSave>, unlockAll = false) =>
  nodeStates(s, ALL, unlockAll)
    .filter((n) => n.state === 'open')
    .map((n) => n.id);

describe('map layout', () => {
  it('has one location per encounter, in reading order, inside its map', () => {
    expect(MAP_NODES.filter((n) => BUILD.isBuilt(n.id)).map((n) => n.id)).toEqual(
      ENCOUNTERS.map((e) => e.id),
    );
    expect(new Set(MAP_NODES.map((n) => n.id)).size).toBe(MAP_NODES.length);
    for (const n of MAP_NODES) {
      expect(n.x).toBeGreaterThan(100);
      expect(n.x).toBeLessThan(worldMap(n.map).width - 100);
      expect(n.y).toBeGreaterThan(100);
      expect(n.y).toBeLessThan(WORLD_H - 100);
    }
  });

  it('keeps locations apart so their name plates do not overlap', () => {
    for (const a of MAP_NODES)
      for (const b of MAP_NODES)
        if (a !== b && a.map === b.map)
          expect(Math.hypot(a.x - b.x, a.y - b.y), `${a.id}–${b.id}`).toBeGreaterThan(170);
  });

  it('Beginnings is one trail, then it forks into the Noah, Babel and Sodom paths', () => {
    expect(mapNode('gen-001')!.after).toBeUndefined();
    for (let i = 1; i < BEGINNINGS.length; i++)
      expect(mapNode(BEGINNINGS[i]!)!.after).toBe(BEGINNINGS[i - 1]);
    expect(childrenOf('gen-011').map((n) => n.id)).toEqual(['gen-019', 'gen-031', 'gen-052']);
    expect(MAP_PATHS.map((p) => p.ids[0])).toEqual(['gen-019', 'gen-031', 'gen-052']);
    expect(MAP_PATHS[0]!.ids).toHaveLength(9);
    for (const n of nodesOn('genesis').slice(1)) expect(parentOf(n), n.id).toBeDefined();
  });

  it('nextOnMap follows a trail and stops at a fork or the end of a path', () => {
    expect(nextOnMap('gen-001')).toBe('gen-002');
    expect(nextOnMap('gen-011')).toBeNull();
    expect(nextOnMap('gen-026')).toBe('gen-027');
    expect(nextOnMap('gen-027')).toBeNull();
    expect(nextOnMap('gen-031')).toBeNull();
    expect(nextOnMap('gen-052')).toBe('gen-053');
    expect(nextOnMap('gen-054')).toBeNull();
  });
});

const NOAH = Array.from({ length: 9 }, (_, i) => `gen-${String(19 + i).padStart(3, '0')}`);
/** Joseph in Egypt is planned but not written yet: its locations are all "coming soon". */
const none = () => false;

describe('Joseph in Egypt map', () => {
  it('is one trail of the 44 chosen Joseph passages, every step on the same map', () => {
    const ids = nodesOn('egypt').map((n) => n.id);
    expect(ids).toHaveLength(44);
    expect(ids[0]).toBe('gen-118');
    expect(ids).not.toContain('gen-121'); // Judah and Tamar, left out
    expect(ids).toContain('gen-161');
    expect(ids.at(-1)).toBe('gen-168');
    expect(mapNode('gen-118')!.after).toBeUndefined();
    expect(mapNode('gen-124')!.after).toBe('gen-120');
    expect(mapNode('gen-166')!.after).toBe('gen-161');
    for (const n of MAP_NODES) if (n.after) expect(mapNode(n.after)!.map, n.id).toBe(n.map);
    expect(nextOnMap('gen-168')).toBeNull();
  });

  it('opens at the end of the Noah path, not at the end of Beginnings', () => {
    expect(worldMap('egypt').opensAfter).toBe('gen-027');
    expect(mapUnlocked(won(...BEGINNINGS), 'egypt', ALL)).toBe(false);
    expect(mapUnlocked(won(...BEGINNINGS, 'gen-031', 'gen-052'), 'egypt', ALL)).toBe(false);
    expect(mapUnlocked(won(...BEGINNINGS, ...NOAH), 'egypt', ALL)).toBe(true);
    expect(mapUnlocked(newSave(), 'egypt', ALL, true)).toBe(true);
    expect(mapUnlocked(newSave(), 'genesis', ALL)).toBe(true);
    expect(unlockedMaps(won(...BEGINNINGS), ALL)).toEqual(['genesis']);
    expect(unlockedMaps(won(...BEGINNINGS, ...NOAH), ALL)).toEqual(['genesis', 'egypt']);
  });

  it('shows its first location as coming soon until its passage is written', () => {
    const state = (s: ReturnType<typeof newSave>, built = ALL.isBuilt) =>
      Object.fromEntries(nodeStates(s, { ...ALL, isBuilt: built }).map((n) => [n.id, n.state]));
    expect(state(won(...BEGINNINGS))['gen-118']).toBe('hidden');
    const done = won(...BEGINNINGS, ...NOAH);
    expect(state(done, none)['gen-118']).toBe('soon');
    expect(state(done, none)['gen-119']).toBe('hidden');
    expect(state(done)['gen-118']).toBe('open');
    expect(
      newlyRevealed(markSeenOnMap(done, [...BEGINNINGS, ...NOAH]), { ...ALL, isBuilt: none }),
    ).toEqual(expect.arrayContaining(['gen-118']));
    expect(focusNode(done, { ...ALL, isBuilt: none }, false, 'egypt').id).toBe('gen-118');
  });

  it('the map shown first is the latest one with something to play', () => {
    const done = won(...BEGINNINGS, ...NOAH);
    expect(startMap(newSave(), ALL)).toBe('genesis');
    expect(startMap(done, { ...ALL, isBuilt: none })).toBe('genesis');
    expect(startMap(done, ALL)).toBe('egypt');
    expect(startMap(newSave(), { ...ALL, isBuilt: none }, true)).toBe('genesis');
    // ?unlockAll opens every map but doesn't move where the player starts.
    expect(startMap(newSave(), ALL, true)).toBe('genesis');
    expect(startMap(done, ALL, true)).toBe('egypt');
  });

  it('puts a signpost to Egypt on the Genesis map once Egypt is open', () => {
    expect(signpostsOn(won(...BEGINNINGS), 'genesis', ALL)).toEqual([]);
    const done = won(...BEGINNINGS, ...NOAH);
    expect(signpostsOn(done, 'genesis', ALL).map((m) => m.id)).toEqual(['egypt']);
    expect(signpostsOn(done, 'egypt', ALL)).toEqual([]);
    const post = worldMap('egypt').signpost!;
    expect(post.x).toBeLessThan(worldMap('genesis').width - 100);
    // Clear of the Genesis locations' medallions and name plates.
    for (const n of nodesOn('genesis'))
      expect(Math.hypot(n.x - post.x, n.y - post.y), n.id).toBeGreaterThan(120);
  });

  it('keeps every location clear of the menu buttons along the bottom of a 720px screen', () => {
    // Medallion, name plate and stars reach 64px below a location; the buttons start at 652.
    for (const n of MAP_NODES) expect(n.y + 64, n.id).toBeLessThan(652);
  });

  it('every map has a title, a short name and regions', () => {
    for (const m of WORLD_MAPS) {
      expect(m.title.length).toBeGreaterThan(0);
      expect(m.short.length).toBeGreaterThan(0);
      expect(m.regions.length).toBeGreaterThan(0);
      expect(nodesOn(m.id).length).toBeGreaterThan(0);
    }
    expect(choosingPath(won(...BEGINNINGS), ALL, false, 'egypt')).toBe(false);
  });
});

describe('reveal rules', () => {
  it('a new player sees only the first location', () => {
    const states = nodeStates(newSave(), ALL);
    expect(states.filter((s) => s.state !== 'hidden').map((s) => s.id)).toEqual(['gen-001']);
    expect(states[0]!.state).toBe('open');
  });

  it('each win reveals the next location', () => {
    const states = nodeStates(won('gen-001', 'gen-002'), ALL);
    expect(states.slice(0, 4).map((s) => s.state)).toEqual(['done', 'done', 'open', 'hidden']);
  });

  it('finishing Beginnings opens every path, and each path then opens on its own', () => {
    expect(open(won(...BEGINNINGS.slice(0, 10)))).toEqual(['gen-011']);
    const fork = won(...BEGINNINGS);
    expect(open(fork)).toEqual(['gen-019', 'gen-031', 'gen-052']);
    expect(open(won(...BEGINNINGS, 'gen-019'))).toEqual(['gen-020', 'gen-031', 'gen-052']);
    expect(open(won(...BEGINNINGS, 'gen-031'))).toEqual(['gen-019', 'gen-052']);
    expect(open(won(...BEGINNINGS, 'gen-052'))).toEqual(['gen-019', 'gen-031', 'gen-053']);
  });

  it('shows the choice of paths until one is started', () => {
    expect(choosingPath(won(...BEGINNINGS.slice(0, 10)), ALL)).toBe(false);
    expect(choosingPath(won(...BEGINNINGS), ALL)).toBe(true);
    expect(choosingPath(won(...BEGINNINGS, 'gen-031'), ALL)).toBe(false);
    expect(choosingPath(won(...BEGINNINGS, 'gen-019'), ALL)).toBe(false);
  });

  it('unlockAll opens everything', () => {
    expect(nodeStates(newSave(), ALL, true).every((s) => s.state !== 'hidden')).toBe(true);
  });

  it('newly revealed = visible but not yet seen', () => {
    let s = newSave();
    expect(newlyRevealed(s, ALL)).toEqual(['gen-001']);
    s = markSeenOnMap(s, ['gen-001']);
    expect(newlyRevealed(s, ALL)).toEqual([]);
    s = recordVictory(s, 'gen-001', 1, 1).save;
    expect(newlyRevealed(s, ALL)).toEqual(['gen-002']);
    expect(markSeenOnMap(s, ['gen-001'])).toBe(s);
    s = markSeenOnMap(won(...BEGINNINGS), BEGINNINGS);
    expect(newlyRevealed(s, ALL)).toEqual(['gen-019', 'gen-031', 'gen-052']);
  });

  it('draws in one new location or every path of a fork, but not bigger jumps', () => {
    expect(revealsToAnimate([])).toEqual([]);
    expect(revealsToAnimate(['gen-001'])).toEqual(['gen-001']);
    const paths = ['gen-019', 'gen-031', 'gen-052'];
    expect(revealsToAnimate(paths)).toEqual(paths);
    expect(revealsToAnimate(paths.slice(1))).toEqual(paths.slice(1));
    expect(revealsToAnimate(['gen-002', 'gen-003'])).toEqual([]);
    expect(revealsToAnimate(['gen-001', 'gen-118'])).toEqual([]);
  });

  it('puts the hero at the furthest open location, or at the fork while choosing', () => {
    expect(focusNode(newSave(), ALL).id).toBe('gen-001');
    expect(focusNode(won('gen-001', 'gen-002'), ALL).id).toBe('gen-003');
    expect(focusNode(won(...BEGINNINGS), ALL).id).toBe('gen-011');
    expect(focusNode(won(...BEGINNINGS, 'gen-019', 'gen-020'), ALL).id).toBe('gen-021');
    // Babel done, Noah and Sodom both unstarted: the hero waits at the fork.
    expect(focusNode(won(...BEGINNINGS, 'gen-031'), ALL).id).toBe('gen-011');
    expect(focusNode(won(...BEGINNINGS, 'gen-052'), ALL).id).toBe('gen-053');
    expect(focusNode(newSave(), ALL, true).id).toBe('gen-027');
  });
});

describe('trails', () => {
  const near = (p: { x: number; y: number }, q: { x: number; y: number }) =>
    Math.hypot(p.x - q.x, p.y - q.y);
  /** How far a road strays from the straight line between its ends, at most. */
  const bow = (path: { x: number; y: number }[]) => {
    const a = path[0]!;
    const b = path.at(-1)!;
    const len = near(a, b) || 1;
    return Math.max(
      ...path.map((p) => Math.abs((b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)) / len),
    );
  };

  it('runs from the location before to the location, and a first location has none', () => {
    expect(trailPath(mapNode('gen-001')!)).toEqual([]);
    for (const n of MAP_NODES.filter((m) => m.after)) {
      const path = trailPath(n);
      expect(near(path[0]!, parentOf(n)!), n.id).toBeLessThan(1);
      expect(near(path.at(-1)!, n), n.id).toBeLessThan(1);
    }
  });

  it('roads wind: most of them bow well off the straight line', () => {
    const roads = MAP_NODES.filter((m) => m.after).map(trailPath);
    const curvy = roads.filter((r) => bow(r) > 12);
    expect(curvy.length / roads.length).toBeGreaterThan(0.6);
  });

  it('roads curve on through a location without a sharp corner', () => {
    const heading = (p: { x: number; y: number }, q: { x: number; y: number }) =>
      Math.atan2(q.y - p.y, q.x - p.x);
    for (const n of MAP_NODES) {
      const kids = MAP_NODES.filter((m) => m.after === n.id);
      if (kids.length !== 1 || !n.after) continue;
      const into = trailPath(n);
      const out = trailPath(kids[0]!);
      const a = heading(into.at(-4)!, into.at(-1)!);
      const b = heading(out[0]!, out[3]!);
      const turn = Math.abs(Math.atan2(Math.sin(b - a), Math.cos(b - a)));
      expect(turn, n.id).toBeLessThan(Math.PI / 4);
    }
  });

  it('a cave road runs from its passage to the cave', () => {
    for (const cave of TRIAL_NODES) {
      const path = trialPath(cave);
      expect(near(path[0]!, mapNode(cave.after)!)).toBeLessThan(1);
      expect(near(path.at(-1)!, cave)).toBeLessThan(1);
    }
  });
});

describe('side caves (Cave Run trials)', () => {
  const cave = trialNode('cave-creation')!;

  it('the Creation cave forks off the last Creation passage, on the Genesis map', () => {
    expect(cave).toMatchObject({ map: 'genesis', after: 'gen-008' });
    expect(TRIAL_NODES.map((n) => n.id)).toEqual(TRIALS.map((t) => t.id));
    expect(trialNode('nope')).toBeUndefined();
    for (const n of TRIAL_NODES) {
      expect(n.y).toBeGreaterThan(100);
      expect(n.y).toBeLessThan(WORLD_H - 100);
      for (const m of MAP_NODES)
        if (m.map === n.map) expect(Math.hypot(m.x - n.x, m.y - n.y), m.id).toBeGreaterThan(170);
    }
  });

  it('never blocks the main path: the next passage and forks ignore it', () => {
    expect(MAP_NODES.some((n) => n.id === cave.id)).toBe(false);
    expect(nextOnMap('gen-008')).toBe('gen-009');
    expect(childrenOf('gen-008').map((n) => n.id)).toEqual(['gen-009']);
    const s = won(...BEGINNINGS.slice(0, 8));
    expect(open(s)).toEqual(['gen-009']);
    expect(choosingPath(s, ALL)).toBe(false);
    expect(focusNode(s, ALL).id).toBe('gen-009');
  });

  it('is hidden until gen-008 is won, then open, then done once won; a loss changes nothing', () => {
    const state = (s: ReturnType<typeof newSave>, all = false) =>
      trialStates(s, ALL, all).find((t) => t.id === cave.id)!.state;
    expect(state(newSave())).toBe('hidden');
    expect(state(newSave(), true)).toBe('open');
    const s = won(...BEGINNINGS.slice(0, 8));
    expect(state(s)).toBe('open');
    expect(state(recordTrialWin(s, cave.id).save)).toBe('done');
  });
});

describe('the Gospel of John: three maps', () => {
  const ids = (from: number, to: number) =>
    Array.from({ length: to - from + 1 }, (_, i) => `jhn-${String(from + i).padStart(3, '0')}`);

  it('splits the 102 passages in order: 1–34, 35–67 and 68–102', () => {
    expect(nodesOn('john-1').map((n) => n.id)).toEqual(ids(1, 34));
    expect(nodesOn('john-2').map((n) => n.id)).toEqual(ids(35, 67));
    expect(nodesOn('john-3').map((n) => n.id)).toEqual(ids(68, 102));
    expect(ids(1, 102).filter((id) => !BUILD.isBuilt(id))).toEqual([]);
  });

  it('opens each map by winning the end of the one before, the first after Joseph', () => {
    for (const [map, last] of [
      ['john-1', 'gen-168'],
      ['john-2', 'jhn-034'],
      ['john-3', 'jhn-067'],
    ] as const) {
      expect(mapUnlocked(newSave(), map, ALL), map).toBe(false);
      expect(mapUnlocked(won(last), map, ALL), map).toBe(true);
    }
  });

  it('starts each map with only its first passage open', () => {
    const s = won('gen-168');
    const states = nodeStates(s, ALL).filter((n) => n.id.startsWith('jhn-'));
    expect(states.filter((n) => n.state === 'open').map((n) => n.id)).toEqual(['jhn-001']);
  });
});
