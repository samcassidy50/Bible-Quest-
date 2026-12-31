import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { ENCOUNTERS } from '../../src/content';
import { loadSave, newSave, type SaveData } from '../../src/core/progress/progress';
import {
  cardNeighbours,
  cardPages,
  firstPage,
  markCardsSeen,
  newCards,
  storyCard,
  storyGroups,
  windowPicture,
} from '../../src/core/progress/storyCards';

const BUILT = ENCOUNTERS.map((e) => e.id);

function won(stars: Record<string, 1 | 2 | 3>): SaveData {
  const save = newSave();
  for (const [id, n] of Object.entries(stars)) save.completed[id] = { stars: n, bestAccuracy: 1 };
  return save;
}

describe('story cards', () => {
  it('gives every built passage exactly one card, grouped by story', () => {
    const groups = storyGroups(BUILT);
    expect(groups.map((g) => g.name)).toEqual([
      'Beginnings',
      'Noah and the Flood',
      'The Tower of Babel',
      'Escape from Sodom',
      'Joseph in Egypt',
      'John: Signs',
      'John: The Light',
      'John: The Hour',
    ]);
    expect(groups.flatMap((g) => g.ids).sort()).toEqual([...BUILT].sort());
  });

  it('leaves out passages that are not built', () => {
    expect(storyGroups(['gen-001', 'gen-024'])).toEqual([
      { name: 'Beginnings', ids: ['gen-001'] },
      { name: 'Noah and the Flood', ids: ['gen-024'] },
    ]);
  });

  it('lights a won passage, with a gold frame for three stars', () => {
    const save = won({ 'gen-001': 3, 'gen-002': 2 });
    expect(storyCard(save, 'gen-001')).toMatchObject({ lit: true, stars: 3, gold: true });
    expect(storyCard(save, 'gen-002')).toMatchObject({ lit: true, stars: 2, gold: false });
    expect(storyCard(save, 'gen-003')).toMatchObject({ lit: false, stars: 0, gold: false });
  });

  it('pages the wall, keeping short stories whole and together', () => {
    const pages = cardPages(newSave(), BUILT, 10);
    expect(pages.flatMap((p) => p.cards.map((c) => c.id)).sort()).toEqual([...BUILT].sort());
    for (const p of pages) expect(p.cards.length).toBeLessThanOrEqual(10);
    expect(pages[0]!.names).toEqual(['Beginnings']);
    expect(pages[1]!.names).toEqual(['Beginnings', 'Noah and the Flood']);
    expect(pages[2]!.names).toEqual(['The Tower of Babel', 'Escape from Sodom']);
    expect(pages[3]!.names).toEqual(['Joseph in Egypt']);
  });

  it('shows each new card once, and opens on the first page with one', () => {
    let save = won({ 'gen-001': 1, 'gen-024': 2 });
    expect(newCards(save, BUILT)).toEqual(['gen-001', 'gen-024']);
    expect(firstPage(save, cardPages(save, BUILT, 10))).toBe(0);
    save = markCardsSeen(save, ['gen-001', 'gen-002']); // gen-002 is not won: not recorded
    expect(save.cardsSeen).toEqual(['gen-001']);
    expect(firstPage(save, cardPages(save, BUILT, 10))).toBe(1);
    save = markCardsSeen(save, ['gen-024']);
    expect(newCards(save, BUILT)).toEqual([]);
    expect(markCardsSeen(save, ['gen-024'])).toBe(save);
    expect(firstPage(save, cardPages(save, BUILT, 10))).toBe(0);
  });

  it('gives the cards of passages won before story cards existed', () => {
    const old = JSON.parse(JSON.stringify(won({ 'gen-001': 3 }))) as Partial<SaveData>;
    delete old.cardsSeen;
    const save = loadSave(JSON.stringify(old));
    expect(storyCard(save, 'gen-001').gold).toBe(true);
    expect(newCards(save, BUILT)).toEqual(['gen-001']);
  });

  it('steps from one won passage to the next, past dark ones and across stories', () => {
    const save = won({ 'gen-001': 3, 'gen-003': 1, 'gen-019': 2 });
    expect(cardNeighbours(save, BUILT, 'gen-001')).toEqual({ prev: null, next: 'gen-003' });
    expect(cardNeighbours(save, BUILT, 'gen-003')).toEqual({ prev: 'gen-001', next: 'gen-019' });
    expect(cardNeighbours(save, BUILT, 'gen-019')).toEqual({ prev: 'gen-003', next: null });
    expect(cardNeighbours(save, BUILT, 'gen-002')).toEqual({ prev: null, next: null });
  });

  it('shows the plain window for a passage added before its own is painted', () => {
    const files = readdirSync('src/assets/cards').map((f) => f.replace(/\.\w+$/, ''));
    const painted = new Set(files);
    expect(painted.has('plain')).toBe(true);
    expect(windowPicture('gen-001', painted)).toBe('gen-001');
    expect(windowPicture('exo-001', painted)).toBe('plain');
  });

  it('has a scene script for each painted window, each for a built passage', () => {
    const painted = readdirSync('src/assets/cards').filter((f) => /-\d+\.webp$/.test(f));
    expect(painted.length).toBeGreaterThan(0);
    for (const f of painted) {
      const id = f.replace('.webp', '');
      expect(BUILT).toContain(id);
      expect(existsSync(`scripts/art/story_cards/scenes/${id.replace('-', '_')}.py`)).toBe(true);
    }
  });

  it('has a painting and a description of what moves for each moving card', () => {
    const said = JSON.parse(readFileSync('art/story-cards-animated/cards.json', 'utf8')) as Record<
      string,
      { text: string }
    >;
    const moving = readdirSync('src/assets/cards/moving').map((f) => f.replace('.webp', ''));
    expect(moving).toEqual(expect.arrayContaining(['gen-001', 'gen-005']));
    for (const id of moving) {
      expect(said[id]?.text).toBeTruthy();
      expect(existsSync(`src/assets/cards/${id}.webp`)).toBe(true);
      expect(existsSync(`art/story-cards-animated/${id}.webp`)).toBe(true);
    }
  });
});
