/**
 * The balance bot's report (docs/DESIGN.md §8.4): plays thousands of passages and prints what is
 * too strong, too weak or never used.
 *
 *   npx vite-node scripts/balance/report.ts                  # everything (several minutes)
 *   npx vite-node scripts/balance/report.ts quick            # a rough look
 *   npx vite-node scripts/balance/report.ts actions foes     # only these parts: players,
 *                                                  actions, blessings, foes, road, whatif, playthroughs
 */
import { ENCOUNTERS, RUNE_SOURCES, TRIALS } from '../../src/content';
import { playCampaign, setupFor, winPassage, type World } from '../../src/core/balance/campaign';
import {
  ACTIONS,
  playPassage,
  scoreOf,
  type PassageSetup,
  type Picker,
} from '../../src/core/balance/passage';
import { plain, planner, sensible, tapper } from '../../src/core/balance/players';
import {
  hasTiers,
  ITEM_IDS,
  MIX_IDS,
  RUNE_IDS,
  RUNES,
  runeLabel,
  runeLoadout,
  type SetRune,
} from '../../src/core/battle/runes';
import type { ActionId, FoeSpec, SpecialId } from '../../src/core/battle/types';
import { newSave } from '../../src/core/progress/progress';

const args = process.argv.slice(2);
const quick = args.includes('quick');
const parts = args.filter((a) => a !== 'quick');
const wants = (part: string) => parts.length === 0 || parts.includes(part);
const N = quick ? 4 : 16;
const world: World = { encounters: ENCOUNTERS, sources: RUNE_SOURCES, trials: TRIALS };
const ACCURACIES = [0.3, 0.45, 0.6, 0.75, 0.9];
const ORBS = 0.8;
const pct = (n: number, d = 0) => `${(100 * n).toFixed(d)}%`;
const mean = (a: readonly number[]) => a.reduce((s, x) => s + x, 0) / Math.max(1, a.length);
let played = 0;
const row = (...c: (string | number)[]) => console.log(`| ${c.join(' | ')} |`);
const head = (title: string, ...c: string[]) => {
  console.log(`\n## ${title}\n`);
  row(...c);
  row(...c.map(() => '---'));
};

/** Each passage as a player who never opens the Equipment screen reaches it. */
const setups: { id: string; setup: PassageSetup }[] = [];
let save = newSave();
for (const e of ENCOUNTERS) {
  setups.push({ id: e.id, setup: setupFor(save, e, world) });
  save = winPassage(save, e, world);
}
/** After Beginnings, with everything but the Sling, or with that too. */
const armed = setups.filter((s) => s.setup.ultimate);

interface Tally {
  win: number;
  score: number;
  hp: number;
  turns: number;
}
function run(
  list: readonly PassageSetup[],
  accuracy: number,
  pick: Picker,
  n = N,
  each?: (r: ReturnType<typeof playPassage>, i: number) => void,
): Tally {
  const rs = list.flatMap((setup, i) =>
    Array.from({ length: n }, (_, k) => {
      const r = playPassage(setup, { accuracy, orbRate: ORBS }, pick, i * 7_001 + k * 13 + 1);
      each?.(r, i);
      return r;
    }),
  );
  played += rs.length;
  return {
    win: mean(rs.map((r) => (r.victory ? 1 : 0))),
    score: mean(rs.map(scoreOf)),
    hp: mean(rs.filter((r) => r.victory).map((r) => r.hpLeft)),
    turns: mean(rs.map((r) => r.turns)),
  };
}
const all = setups.map((s) => s.setup);
const late = armed.map((s) => s.setup);

// ── Players ────────────────────────────────────────────────────────────────
if (wants('players')) {
  head(
    'Wins by player and accuracy (win rate · health left after a win · hero turns)',
    'Player',
    ...ACCURACIES.map((a) => pct(a)),
  );
  for (const [name, pick] of [
    ['taps anything', tapper],
    ['Attack only', plain],
    ['sensible', sensible],
    ['plans ahead', planner()],
  ] as [string, Picker][])
    row(
      name,
      ...ACCURACIES.map((a) => {
        const t = run(all, a, pick);
        return `${pct(t.win)} · ${pct(t.hp)} · ${t.turns.toFixed(1)}`;
      }),
    );
}

// ── Actions ────────────────────────────────────────────────────────────────
if (wants('actions')) {
  head(
    'Actions: how often the planner uses each when it can (after Beginnings)',
    'Action',
    ...ACCURACIES.map((a) => pct(a)),
    'never used in a passage where offered',
  );
  const usage = ACCURACIES.map((a) => {
    const used: Record<string, number> = {};
    const offered: Record<string, number> = {};
    const never: Record<string, number> = {};
    const seen: Record<string, number> = {};
    run(late, a, planner(), N, (r) => {
      for (const x of ACTIONS) {
        used[x] = (used[x] ?? 0) + r.used[x];
        offered[x] = (offered[x] ?? 0) + r.offered[x];
        if (r.offered[x] > 0) {
          seen[x] = (seen[x] ?? 0) + 1;
          if (r.used[x] === 0) never[x] = (never[x] ?? 0) + 1;
        }
      }
    });
    return { used, offered, never, seen };
  });
  for (const x of ACTIONS)
    row(
      x,
      ...usage.map((u) => pct(u.used[x]! / u.offered[x]!)),
      pct(mean(usage.map((u) => (u.never[x] ?? 0) / u.seen[x]!))),
    );

  head(
    'What each piece is worth: the planner with it, less the same player without it (points of win rate / score ×100)',
    'Without',
    ...ACCURACIES.map((a) => pct(a)),
  );
  const withAll = ACCURACIES.map((a) => run(late, a, planner(), N));
  const diff = (t: Tally, i: number) =>
    `${(100 * (withAll[i]!.win - t.win)).toFixed(1)} / ${(100 * (withAll[i]!.score - t.score)).toFixed(1)}`;
  for (const x of ['sword', 'shield', 'sling', 'ultimate'] as ActionId[])
    row(x, ...ACCURACIES.map((a, i) => diff(run(late, a, planner(12, [x])), i)));
  for (const x of ['breastplate', 'sandals'] as SpecialId[]) {
    const bare = late.map((s) => ({ ...s, specials: s.specials.filter((y) => y !== x) }));
    row(x, ...ACCURACIES.map((a, i) => diff(run(bare, a, planner()), i)));
  }
}

// ── Blessings ──────────────────────────────────────────────────────────────
if (wants('blessings')) {
  const options: SetRune[] = [
    ...RUNE_IDS.flatMap((kind): SetRune[] =>
      hasTiers(kind)
        ? ([1, 2, 3] as const).map((tier) => ({ kind, tier }))
        : [{ kind, tier: 1 as const }],
    ),
    ...MIX_IDS.map((kind): SetRune => ({ kind, tier: 1 })),
  ];
  const dressed = (set: readonly SetRune[]) =>
    late.map((s) => ({ ...s, loadout: runeLoadout(set) }));
  const LEVELS = [0.3, 0.45, 0.6, 0.75];
  head(
    'One blessing alone, against none (score ×100, planner)',
    'Blessing',
    'Effect',
    ...LEVELS.map((a) => pct(a)),
    'mean',
  );
  const B = quick ? 4 : 8;
  const none = LEVELS.map((a) => run(dressed([]), a, planner(), B));
  for (const item of ITEM_IDS)
    for (const o of options.filter((x) => RUNES[x.kind].item === item)) {
      const gains = LEVELS.map(
        (a, i) => 100 * (run(dressed([o]), a, planner(), B).score - none[i]!.score),
      );
      const label = runeLabel(o.kind, o.tier);
      row(
        label.name.replace('Blessing of ', ''),
        label.effect,
        ...gains.map((g) => g.toFixed(1)),
        mean(gains).toFixed(1),
      );
    }
}

// ── Foes ───────────────────────────────────────────────────────────────────
if (wants('foes')) {
  head(
    'Foes, against a sensible player at 60% (share of full health lost to each, and hero turns)',
    'Foe',
    'boss',
    'fights',
    'health lost',
    'turns',
    'worst passage',
  );
  const foes = new Map<string, { dmg: number[]; turns: number[]; at: Map<string, number[]> }>();
  run(late, 0.6, sensible, N * 4, (r, i) =>
    r.waves.forEach((w, k) => {
      if (w.turns === 0) return;
      const foe = ENCOUNTERS.find((e) => e.id === armed[i]!.id)!.waves[k]!;
      const key = `${foe.sprite}${foe.partner ? ' pair' : ''} | ${foe.boss ? 'boss' : ''}`;
      const f = foes.get(key) ?? { dmg: [], turns: [], at: new Map<string, number[]>() };
      f.dmg.push(w.damage);
      f.turns.push(w.turns);
      f.at.set(armed[i]!.id, [...(f.at.get(armed[i]!.id) ?? []), w.damage]);
      foes.set(key, f);
    }),
  );
  for (const [key, f] of [...foes].sort((a, b) => mean(b[1].dmg) - mean(a[1].dmg))) {
    const worst = [...f.at].sort((a, b) => mean(b[1]) - mean(a[1]))[0]!;
    row(
      key,
      f.at.size,
      pct(mean(f.dmg)),
      mean(f.turns).toFixed(1),
      `${worst[0]} ${pct(mean(worst[1]))}`,
    );
  }
}

// ── The road ───────────────────────────────────────────────────────────────
if (wants('road')) {
  head(
    'Passages in order: sensible player, blessings set by themselves',
    'Passage',
    'wins at 30%',
    'wins at 45%',
    'wins at 60%',
    'health left at 60%',
  );
  setups.forEach(({ id, setup }) => {
    const t = [0.3, 0.45, 0.6].map((a) => run([setup], a, sensible, N * 12));
    row(id, ...t.map((x) => pct(x.win)), pct(t[2]!.hp));
  });
}

// ── What if ────────────────────────────────────────────────────────────────
if (wants('whatif')) {
  head(
    'What if foes in Egypt hit harder? (sensible player: win rate · health left)',
    'Foe attack',
    ...ACCURACIES.map((a) => pct(a)),
  );
  const egypt = late.filter((s) => s.specials.includes('sling'));
  const harder = (f: FoeSpec, by: number): FoeSpec => ({
    ...f,
    attack: Math.round(f.attack * by),
    ...(f.partner ? { partner: harder(f.partner, by) } : {}),
  });
  for (const by of [1, 1.3, 1.6, 2]) {
    const list = egypt.map((s) => ({ ...s, waves: s.waves.map((w) => harder(w, by)) }));
    row(
      `×${by}`,
      ...ACCURACIES.map((a) => {
        const t = run(list, a, sensible, N * 8);
        return `${pct(t.win)} · ${pct(t.hp)}`;
      }),
    );
  }
}

// ── Whole playthroughs ─────────────────────────────────────────────────────
if (wants('playthroughs')) {
  head(
    'Whole playthroughs: tries needed for all passages',
    'Accuracy',
    'never opens Equipment',
    'forges everything',
    'most tries at one passage',
  );
  for (const a of [0.3, 0.45, 0.6]) {
    const plays = (['auto', (r: SetRune) => r.tier] as const).map((outfit) =>
      Array.from({ length: N }, (_, k) => {
        const { logs } = playCampaign(
          world,
          { accuracy: a, orbRate: ORBS },
          sensible,
          k + 1,
          outfit,
        );
        played += logs.reduce((s, l) => s + l.tries.length, 0);
        return logs.map((l) => l.tries.length);
      }),
    );
    const total = (p: number[][]) => mean(p.map((t) => t.reduce((s, x) => s + x, 0))).toFixed(1);
    row(pct(a), total(plays[0]!), total(plays[1]!), Math.max(...plays.flat(2)));
  }
}

console.log(`\nPassages played: ${played.toLocaleString('en')}`);
