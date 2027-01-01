import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import {
  BIBLE,
  BOOK_ORDER,
  ENCOUNTERS,
  getEncounter,
  nextEncounter,
  PLANS,
} from '../../src/content';
import { plannedVerses } from '../../src/core/content/plan';
import { parseVpl } from '../../src/core/content/bible';

/**
 * `npm run validate:content` (docs/DESIGN.md §3.2). Loading src/content already validates every
 * file and throws on any mistake; these tests make the guarantees explicit.
 */
const BEGINNINGS = Array.from({ length: 11 }, (_, i) => `gen-${String(i + 1).padStart(3, '0')}`);
const NOAH = Array.from({ length: 9 }, (_, i) => `gen-0${19 + i}`);
const SODOM = ['gen-052', 'gen-053', 'gen-054'];
/** Joseph in Egypt: the 44 chosen passages (docs/joseph-map-plan.md). */
const JOSEPH = [
  'gen-118',
  'gen-119',
  'gen-120',
  ...[
    '124',
    '125',
    '126',
    '127',
    '128',
    '129',
    '130',
    '131',
    '132',
    '133',
    '134',
    '135',
    '136',
    '137',
    '138',
    '139',
    '140',
    '141',
    '142',
    '143',
    '144',
    '145',
    '146',
    '147',
    '148',
    '149',
    '150',
    '151',
    '152',
    '153',
    '154',
    '155',
    '156',
    '157',
    '158',
    '159',
    '160',
    '161',
    '166',
    '167',
    '168',
  ].map((n) => `gen-${n}`),
];

/** Every Genesis encounter, in reading order. */
const GENESIS = ENCOUNTERS.filter((e) => e.book === 'GEN');
/** Every built encounter of the Gospel of John (docs/john-plan.md). */
const JOHN = ENCOUNTERS.filter((e) => e.book === 'JHN');

describe('content: Genesis', () => {
  it('has Beginnings, the Noah, Babel and Sodom paths, then Joseph, in reading order', () => {
    expect(GENESIS.map((e) => e.id)).toEqual([
      ...BEGINNINGS,
      ...NOAH,
      'gen-031',
      ...SODOM,
      ...JOSEPH,
    ]);
  });

  it('reads Genesis 1:1–3:19, 6:9–9:17, 11:1-9, 19:1-29, 37, 39–48 and 50:1-21 with no gaps or overlaps', () => {
    expect(GENESIS.map((e) => e.passage)).toEqual([
      'GEN 1:1-5',
      'GEN 1:6-13',
      'GEN 1:14-19',
      'GEN 1:20-25',
      'GEN 1:26-31',
      'GEN 2:1-7',
      'GEN 2:8-17',
      'GEN 2:18-25',
      'GEN 3:1-7',
      'GEN 3:8-13',
      'GEN 3:14-19',
      'GEN 6:9-16',
      'GEN 6:17-22',
      'GEN 7:1-10',
      'GEN 7:11-16',
      'GEN 7:17-24',
      'GEN 8:1-12',
      'GEN 8:13-22',
      'GEN 9:1-7',
      'GEN 9:8-17',
      'GEN 11:1-9',
      'GEN 19:1-11',
      'GEN 19:12-22',
      'GEN 19:23-29',
      'GEN 37:1-11',
      'GEN 37:12-24',
      'GEN 37:25-36',
      'GEN 39:1-6',
      'GEN 39:7-12',
      'GEN 39:13-23',
      'GEN 40:1-8',
      'GEN 40:9-15',
      'GEN 40:16-23',
      'GEN 41:1-8',
      'GEN 41:9-16',
      'GEN 41:17-24',
      'GEN 41:25-32',
      'GEN 41:33-40',
      'GEN 41:41-46',
      'GEN 41:47-57',
      'GEN 42:1-8',
      'GEN 42:9-17',
      'GEN 42:18-28',
      'GEN 42:29-38',
      'GEN 43:1-10',
      'GEN 43:11-18',
      'GEN 43:19-25',
      'GEN 43:26-34',
      'GEN 44:1-10',
      'GEN 44:11-17',
      'GEN 44:18-26',
      'GEN 44:27-34',
      'GEN 45:1-8',
      'GEN 45:9-15',
      'GEN 45:16-24',
      'GEN 45:25-28',
      'GEN 46:1-7',
      'GEN 46:8-27',
      'GEN 46:28-34',
      'GEN 47:1-12',
      'GEN 47:13-19',
      'GEN 47:20-26',
      'GEN 47:27-31',
      'GEN 48:1-12',
      'GEN 48:13-22',
      'GEN 50:1-6',
      'GEN 50:7-14',
      'GEN 50:15-21',
    ]);
  });

  // The loader (src/content) already rejects bad verses, highlights, section ranges and question
  // counts (tests/unit/contentBuild.test.ts). These are rules it does not check.
  it('gives every reading at least one orb', () => {
    for (const e of ENCOUNTERS)
      e.sections.forEach((s, i) =>
        expect(s.orbs.length, `${e.id} section ${i + 1} orbs`).toBeGreaterThanOrEqual(1),
      );
  });

  it('ends every passage with its boss: the biggest foe', () => {
    for (const e of ENCOUNTERS)
      if (e.waves.length > 1)
        expect(e.waves.at(-1)!.maxHp, e.id).toBeGreaterThan(
          Math.max(...e.waves.slice(0, -1).map((w) => w.maxHp)),
        );
  });

  it('awards all the armor in Beginnings, and the Sling with the shepherds of Joseph’s story', () => {
    expect(ENCOUNTERS.filter((e) => e.unlocks).map((e) => [e.id, e.unlocks])).toEqual([
      ['gen-001', 'sword'],
      ['gen-005', 'shield'],
      ['gen-007', 'breastplate'],
      ['gen-009', 'sandals'],
      ['gen-011', 'ultimate'],
      ['gen-118', 'sling'],
    ]);
  });

  it('sets each passage in a fitting environment', () => {
    expect(GENESIS.map((e) => e.setting)).toEqual([
      'deep',
      'shore',
      'light',
      'wilds',
      'shore',
      'light',
      'garden',
      'garden',
      'grove',
      'grove',
      'wilderness',
      'shipyard',
      'shipyard',
      'shipyard',
      'flood',
      'flood',
      'flood',
      'flood',
      'fields',
      'flood',
      'babel',
      'sodom',
      'plain',
      'brimstone',
      'canaan',
      'dothan',
      'caravan',
      'estate',
      'estate',
      'prison',
      'prison',
      'prison',
      'prison',
      'nile',
      'palace',
      'nile',
      'palace',
      'palace',
      'palace',
      'granary',
      'granary',
      'palace',
      'palace',
      'canaan',
      'canaan',
      'caravan',
      'estate',
      'estate',
      'caravan',
      'caravan',
      'estate',
      'estate',
      'estate',
      'estate',
      'palace',
      'canaan',
      'wilderness',
      'caravan',
      'goshen',
      'palace',
      'granary',
      'granary',
      'goshen',
      'goshen',
      'goshen',
      'goshen',
      'plain',
      'goshen',
    ]);
    // The flood rages, then clears for the dove, the landing and the rainbow.
    expect(ENCOUNTERS.filter((e) => e.setting === 'flood').map((e) => e.weather)).toEqual([
      'storm',
      'storm',
      'clearing',
      'clearing',
      'clearing',
    ]);
  });

  it('has sprite art for every foe', () => {
    for (const e of ENCOUNTERS)
      for (const foe of e.waves) expect(foe.sprite, `${e.id} ${foe.id}`).toBeTruthy();
    expect(getEncounter('gen-009').waves.map((w) => w.sprite)).toEqual([
      'hissling',
      'hissling',
      'viper',
    ]);
    expect(getEncounter('gen-027').waves.at(-1)?.sprite).toBe('whirlwind');
  });

  // nextEncounter wraps nextOnMap (tests/unit/worldMap.test.ts covers Beginnings, Noah, Babel and
  // Sodom); here, the Joseph trail's gaps where chapters are left out.
  it('nextEncounter follows the Joseph trail over the chapters left out', () => {
    expect(getEncounter('gen-009').title).toBe('The Tricky Serpent');
    expect(getEncounter('nope').id).toBe('gen-001');
    expect(nextEncounter('gen-001')?.id).toBe('gen-002');
    expect(nextEncounter('gen-120')?.id).toBe('gen-124'); // Genesis 38 is left out
    expect(nextEncounter('gen-126')?.id).toBe('gen-127');
    expect(nextEncounter('gen-161')?.id).toBe('gen-166'); // Genesis 49 is left out
    expect(nextEncounter('gen-168')).toBeNull(); // the end of the Joseph trail
    expect(nextEncounter('nope')).toBeNull();
  });
});

describe('content: the Gospel of John', () => {
  it('reads the whole book in order, every verse once', () => {
    const web = parseVpl(readFileSync('content/source/web/JHN.txt', 'utf8')).get('JHN')!;
    expect(JOHN.flatMap((e) => e.verses.map((v) => v.ref))).toEqual([...web.keys()]);
    expect(JOHN.map((e) => e.id)).toEqual(
      Array.from({ length: 102 }, (_, i) => `jhn-${String(i + 1).padStart(3, '0')}`),
    );
  });

  it('opens and closes its speech marks within each passage, since each is played alone', () => {
    for (const e of JOHN) {
      const text = e.verses.map((v) => v.text).join(' ');
      expect(text.split('“').length, e.id).toBe(text.split('”').length);
    }
  });

  it('keeps monster names short enough to fit beside the health numbers', () => {
    for (const e of JOHN)
      for (const foe of e.waves) expect(foe.name.length, foe.name).toBeLessThanOrEqual(16);
  });

  it('never makes a person in the story the foe', () => {
    const people =
      /jesus|judas|pilate|peter|caiaphas|annas|barabbas|thomas|jew|priest|pharisee|soldier|leader/i;
    for (const e of JOHN) for (const foe of e.waves) expect(foe.name, e.id).not.toMatch(people);
  });
});

const retoldKeys = () =>
  new Set([...BIBLE].flatMap(([book, verses]) => [...verses.keys()].map((r) => `${book} ${r}`)));

describe('retelling source', () => {
  it('holds only verses some passage reads, built or planned, so no retold verse goes unused', () => {
    // Planned passages (content/plans/) are retold before their encounters are built.
    const read = new Set([
      ...ENCOUNTERS.flatMap((e) => e.verses.map((v) => `${e.book} ${v.ref}`)),
      ...PLANS.flatMap(plannedVerses),
    ]);
    expect([...retoldKeys()].filter((key) => !read.has(key))).toEqual([]);
  });

  it('has a WEB source verse beside every retold verse of a book whose WEB text is saved', () => {
    // content/source/web/<BOOK>.txt (scripts/content/fetch_web.py): the retelling is written from
    // it verse by verse, so a retold verse with no source verse was not retold from anything.
    // Genesis was retold before the WEB files existed and has none.
    for (const [book, verses] of BIBLE) {
      const path = `content/source/web/${book}.txt`;
      if (!existsSync(path)) continue;
      const web = parseVpl(readFileSync(path, 'utf8')).get(book)!;
      expect(
        [...verses.keys()].filter((ref) => !web.has(ref)),
        book,
      ).toEqual([]);
    }
  });

  it('knows the name of every retold book', () => {
    for (const book of BIBLE.keys()) expect(BOOK_ORDER, book).toContain(book);
  });

  it('parses the first verse exactly', () => {
    expect(parseVpl('GEN 1:1 In the beginning.\n').get('GEN')!.get('1:1')).toBe(
      'In the beginning.',
    );
  });
});
