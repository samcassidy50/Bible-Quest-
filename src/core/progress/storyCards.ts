import { MAP_IDS, nodesOn, worldMap } from '../map/worldMap';
import type { SaveData } from './progress';

/**
 * Story cards (docs/DESIGN.md §2.5): one stained-glass window per passage. A card is earned by the
 * passage's first win, so cards are read from `completed` and need no save data of their own; only
 * `cardsSeen` is stored, so that each window lights up once in front of the player.
 */
export interface StoryCard {
  id: string;
  /** Won: the window is lit and opens to reread the passage. */
  lit: boolean;
  stars: number;
  /** Three stars: a gold frame. */
  gold: boolean;
}

export interface StoryGroup {
  name: string;
  ids: readonly string[];
}

export interface CardPage {
  /** The stories on this page. */
  names: string[];
  cards: StoryCard[];
}

/** The stories cards are grouped by: each map's main trail, then its paths, in reading order. */
export function storyGroups(built: readonly string[]): StoryGroup[] {
  return MAP_IDS.flatMap((map) => {
    const { short, paths } = worldMap(map);
    const onPath = new Set(paths.flatMap((p) => p.ids));
    const trail = nodesOn(map).flatMap((n) => (onPath.has(n.id) ? [] : [n.id]));
    return [{ name: short, ids: trail }, ...paths];
  })
    .map((g) => ({ name: g.name, ids: g.ids.filter((id) => built.includes(id)) }))
    .filter((g) => g.ids.length > 0);
}

export function storyCard(save: SaveData, id: string): StoryCard {
  const stars = save.completed[id]?.stars ?? 0;
  return { id, lit: id in save.completed, stars, gold: stars === 3 };
}

/**
 * The wall of windows, `perPage` to a page. A story joins the page of the one before it when all
 * of it fits there; otherwise it starts a new page.
 */
export function cardPages(save: SaveData, built: readonly string[], perPage: number): CardPage[] {
  const pages: CardPage[] = [];
  for (const { name, ids } of storyGroups(built)) {
    const cards = ids.map((id) => storyCard(save, id));
    const last = pages.at(-1);
    if (last && last.cards.length + cards.length <= perPage) {
      last.names.push(name);
      last.cards.push(...cards);
      continue;
    }
    for (let i = 0; i < cards.length; i += perPage)
      pages.push({ names: [name], cards: cards.slice(i, i + perPage) });
  }
  return pages;
}

/** The won passages just before and after this one on the wall, to read on from card to card. */
export function cardNeighbours(
  save: SaveData,
  built: readonly string[],
  id: string,
): { prev: string | null; next: string | null } {
  const lit = storyGroups(built)
    .flatMap((g) => g.ids)
    .filter((c) => c in save.completed);
  const at = lit.indexOf(id);
  return at < 0
    ? { prev: null, next: null }
    : { prev: lit[at - 1] ?? null, next: lit[at + 1] ?? null };
}

/** The picture of a passage's window: its own once painted, the plain pattern until then. */
export function windowPicture(id: string, painted: { has(name: string): boolean }): string {
  return painted.has(id) ? id : 'plain';
}

/** Cards earned but not yet seen lit, in the order of `built`. */
export function newCards(save: SaveData, built: readonly string[]): string[] {
  return built.filter((id) => id in save.completed && !save.cardsSeen.includes(id));
}

/** Records that these windows have been seen lit. */
export function markCardsSeen(save: SaveData, ids: readonly string[]): SaveData {
  const add = ids.filter((id) => id in save.completed && !save.cardsSeen.includes(id));
  return add.length === 0 ? save : { ...save, cardsSeen: [...save.cardsSeen, ...add] };
}

/** The page to open on: the first with a new card, or the first page. */
export function firstPage(save: SaveData, pages: readonly CardPage[]): number {
  const fresh = (p: CardPage) => p.cards.some((c) => c.lit && !save.cardsSeen.includes(c.id));
  return Math.max(0, pages.findIndex(fresh));
}
