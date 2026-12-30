import Phaser from 'phaser';
import { ENCOUNTERS } from '../../content';
import type { DebugParams } from '../../core/debugParams';
import {
  cardNeighbours,
  cardPages,
  firstPage,
  markCardsSeen,
  newCards,
  storyCard,
  type StoryCard,
} from '../../core/progress/storyCards';
import { progress } from '../../services/progress';
import { readSafeAreaInsets, toGameInsets } from '../../services/safeArea';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import { COLOR } from '../battle/actionInfo';
import { Button } from '../ui/Button';
import { pixelBox, UI } from '../ui/pixelUi';
import { enableTextScroll, scrolled, scrolls, type ScrollingText } from '../ui/textScroll';
import { FONT_READ, FONT_UI, FONT_VERSE } from '../util';
import {
  cardWindow,
  isPainted,
  loadCardArt,
  loadCardMoves,
  loadedCardMoves,
  playCardMove,
  useNearestFilterForWall,
  WALL_TEXTURE,
  WINDOW_H,
  WINDOW_W,
  type CardWindow,
} from './cardArt';
import { BACK_FILL, center, menuFrame } from './menuFrame';

const IDS = ENCOUNTERS.map((e) => e.id);
/** Design pixels per window unit: on the wall, and for the open card. */
const SMALL = 1.5;
const LARGE = 3;
const ROWS = 2;
/** Width of one window's place on the wall, and of the plaque under it. */
const CELL_W = 212;
const PLAQUE_W = 198;
const PLAQUE_H = 46;
/** Room at each side of the wall for the page buttons. */
const SIDE = 88;
/** Top of the windows, and of the open passage's page. */
const TOP = 104;
const BOTTOM_GAP = 14;
/** Parchment frame width in design pixels (14 native pixels at the UI's 3x). */
const PAGE_FRAME = 40;
const PLAQUE_INK = '#4a2c12';

type Targets = Record<string, { x: number; y: number }>;

/**
 * Story Cards (docs/DESIGN.md §2.5): a stone wall of stained-glass windows, one per passage,
 * grouped by story. A window is dark until its passage is won and lights up the first time the
 * player sees it after that; three stars give it a gold frame. Tapping a lit window opens it large
 * beside the full passage, to read again (a card that can move plays its second of movement first,
 * and also when a mouse passes over it), with arrows on to the next won passage. Rules live in core/progress/storyCards.ts.
 */
export class CardsScene extends Phaser.Scene {
  /** Which page of the wall is shown (0-based); null picks the first with a new card. */
  private page: number | null = null;
  private open: string | null = null;
  /** The open passage's verses, clipped to their page and scrolled by drag or wheel. */
  private scroll?: ScrollingText;
  private hint?: Phaser.GameObjects.Text;
  /** Wall cards playing their movement now, and the tapped one that opens when its own ends. */
  private readonly moving = new Set<string>();
  private opening: string | null = null;

  constructor() {
    super('cards');
  }

  init(data: { page?: number; open?: string | null }): void {
    this.page = data.page ?? null;
    this.open = data.open ?? null;
    this.scroll = undefined;
    this.hint = undefined;
    this.moving.clear();
    this.opening = null;
  }

  preload(): void {
    if (this.isOpen()) loadCardArt(this, [this.open!]);
    else {
      const { cards } = this.shownPage();
      loadCardArt(
        this,
        cards.map((c) => c.id),
      );
      loadCardMoves(
        this,
        cards.filter((c) => c.lit).map((c) => c.id),
      );
    }
  }

  create(): void {
    useNearestFilterForWall(this.textures);
    if (this.isOpen()) this.showCard(this.open!);
    else this.showWall();
  }

  private isOpen(): boolean {
    return !!this.open && this.open in progress.save.completed;
  }

  private stoneWall = (): void => {
    const { width: W, height: H } = this.scale.gameSize;
    this.add.tileSprite(0, 0, W, H, WALL_TEXTURE).setOrigin(0).setTileScale(2).setDepth(-5);
    this.add.rectangle(0, 0, W, H, 0x0e0a18, 0.35).setOrigin(0).setDepth(-5);
  };

  // ── The wall of windows ──────────────────────────────────────────────────

  private showWall(): void {
    const { width: W, height: H } = this.scale.gameSize;
    const { insets, back } = menuFrame(this, 'Story Cards', 'map', undefined, this.stoneWall);
    const targets: Targets = { back: center(back) };
    const save = progress.save;
    const { cols, pages } = this.wallPages();
    const { page, names, cards } = this.shownPage();
    const earned = IDS.filter((id) => id in save.completed).length;

    this.add
      .text(W / 2, insets.top + 72, names.join('  ·  '), {
        fontFamily: FONT_READ,
        fontSize: '19px',
        fontStyle: 'bold',
        color: '#f3e6c8',
      })
      .setOrigin(0.5, 0);
    this.add
      .text(W - insets.right - 28, insets.top + 50, `${earned} / ${IDS.length}`, {
        fontFamily: FONT_READ,
        fontSize: '28px',
        fontStyle: 'bold',
        color: '#f4c95d',
        stroke: '#3a2410',
        strokeThickness: 6,
      })
      .setOrigin(1, 0.5);

    const fresh = newCards(save, IDS).filter((id) => cards.some((c) => c.id === id));
    const rowH = (H - insets.bottom - BOTTOM_GAP - TOP) / ROWS;
    // Even rows: 11 windows hang as 6 and 5, not 7 and 4.
    const perRow = Math.max(Math.ceil(cards.length / ROWS), Math.min(cols, cards.length, 4));
    cards.forEach((card, i) => {
      const row = Math.floor(i / perRow);
      const inRow = Math.min(perRow, cards.length - row * perRow);
      const x = W / 2 + ((i % perRow) - (inRow - 1) / 2) * CELL_W;
      const y = TOP + row * rowH;
      targets[`card:${card.id}`] = this.wallCard(card, x, y, page, fresh.includes(card.id));
    });
    if (fresh.length > 0) {
      sfx.play('orbCollect');
      progress.update((s) => markCardsSeen(s, fresh));
    }

    const turn = (d: number) => this.scene.restart({ page: page + d, open: null });
    if (page > 0) targets['cards:prev'] = this.pageButton('◀', insets.left + 48, () => turn(-1));
    if (page < pages.length - 1)
      targets['cards:next'] = this.pageButton('▶', W - insets.right - 48, () => turn(1));

    this.publish(targets, {
      cards: {
        page,
        pages: pages.length,
        earned,
        total: IDS.length,
        shown: cards.map(({ id, lit, gold }) => ({ id, lit, gold, painted: isPainted(id) })),
        fresh,
      },
    });
  }

  /** The wall's pages, as many windows to each as fit across this screen. */
  private wallPages() {
    const W = this.scale.gameSize.width;
    const insets = toGameInsets(readSafeAreaInsets(), W, this.scale.displaySize.width);
    const side = Math.max(insets.left, insets.right) + SIDE;
    const cols = Math.max(2, Math.floor((W - 2 * side) / CELL_W));
    return { cols, pages: cardPages(progress.save, IDS, cols * ROWS) };
  }

  /** The page on screen: the one turned to, or the first with a new card. */
  private shownPage() {
    const { pages } = this.wallPages();
    const page = Phaser.Math.Clamp(
      this.page ?? firstPage(progress.save, pages),
      0,
      pages.length - 1,
    );
    return { page, ...pages[page]! };
  }

  /** One window with its stars and plaque; returns where to tap it. */
  private wallCard(card: StoryCard, x: number, top: number, page: number, fresh: boolean) {
    const h = WINDOW_H * SMALL;
    const window = cardWindow(this, x, top + h / 2, SMALL, card);
    if (card.lit)
      for (let i = 0; i < 3; i++)
        this.add
          .image(x + (i - 1) * 32, top + h - 12, i < card.stars ? UI.star : UI.starEmpty)
          .setAlpha(i < card.stars ? 1 : 0.9);
    const title = ENCOUNTERS.find((e) => e.id === card.id)!.title;
    this.plaque(
      x,
      top + h + 6 + PLAQUE_H / 2,
      PLAQUE_W,
      PLAQUE_H,
      card.lit ? title : '???',
      17,
    ).forEach((o) => o.setAlpha(card.lit ? 1 : 0.55));
    this.add
      .rectangle(x, top + (h + PLAQUE_H + 6) / 2, CELL_W - 8, h + PLAQUE_H + 6, 0, 0)
      .setInteractive()
      // A finger going down counts as passing over, so a tap starts the movement at once.
      .on('pointerover', () => {
        if (card.lit) this.move(window, card.id, page);
      })
      .on('pointerup', () => {
        if (!card.lit) return this.showHint();
        sfx.play('uiTap');
        // A second tap does not wait for the movement to end.
        const again = this.opening === card.id;
        this.opening = card.id;
        if (again || !this.move(window, card.id, page)) this.openCard(card.id, page);
      });
    if (fresh && !this.frozen()) this.lightUp(window);
    return { x: Math.round(x), y: Math.round(top + h / 2) };
  }

  /** Plays a card's movement unless it is playing already; false when it has none. */
  private move(window: CardWindow, id: string, page: number): boolean {
    if (this.frozen()) return false;
    if (this.moving.has(id)) return true;
    const plays = playCardMove(this, window, id, () => {
      this.moving.delete(id);
      updateTestState({ cardsMoving: [...this.moving] });
      if (this.opening === id) this.openCard(id, page);
    });
    if (plays) {
      this.moving.add(id);
      updateTestState({ cardsMoving: [...this.moving] });
    }
    return plays;
  }

  private openCard(id: string, page: number): void {
    this.scene.restart({ page, open: id });
  }

  /** The light comes on behind a new window. */
  private lightUp({ view, glass }: CardWindow): void {
    glass.setAlpha(0);
    this.tweens.add({ targets: glass, alpha: 1, duration: 900, delay: 350, ease: 'Sine.easeIn' });
    const flash = this.add
      .image(0, 0, glass.texture.key)
      .setBlendMode(Phaser.BlendModes.ADD)
      .setAlpha(0);
    view.addAt(flash, 2);
    this.tweens.add({
      targets: flash,
      alpha: 0.7,
      duration: 350,
      delay: 1000,
      yoyo: true,
      onComplete: () => flash.destroy(),
    });
  }

  private plaque(x: number, y: number, w: number, h: number, label: string, size: number) {
    const board = this.add.rectangle(x, y, w, h, 0xead9ae).setStrokeStyle(3, 0x3a2a18);
    const text = this.add
      .text(x, y, label, {
        fontFamily: FONT_READ,
        fontSize: `${size}px`,
        fontStyle: 'bold',
        color: PLAQUE_INK,
        align: 'center',
        wordWrap: { width: w - 12 },
      })
      .setOrigin(0.5);
    return [board, text];
  }

  private pageButton(label: string, x: number, onTap: () => void) {
    const y = this.scale.gameSize.height / 2;
    const size = { width: 72, height: 72, radius: 20 };
    return center(new Button(this, x, y, { ...size, label, fontSize: 26, fill: BACK_FILL, onTap }));
  }

  /** What a dark window needs, for a player who taps one. */
  private showHint(): void {
    const { width: W, height: H } = this.scale.gameSize;
    this.hint?.destroy();
    const hint = this.add
      .text(W / 2, H / 2, 'Win this passage on the map to light its window', {
        fontFamily: FONT_UI,
        fontSize: '24px',
        fontStyle: 'bold',
        color: '#fff6d8',
        backgroundColor: '#2a1c12',
        padding: { x: 24, y: 14 },
      })
      .setOrigin(0.5)
      .setDepth(10);
    this.hint = hint;
    this.tweens.add({
      targets: hint,
      alpha: 0,
      delay: 2200,
      duration: 400,
      onComplete: () => hint.destroy(),
    });
  }

  // ── One card, open to read ───────────────────────────────────────────────

  private showCard(id: string): void {
    const e = ENCOUNTERS.find((x) => x.id === id)!;
    const { width: W, height: H } = this.scale.gameSize;
    const backData = { page: this.page ?? undefined, open: null };
    const { insets, back } = menuFrame(this, e.title, 'cards', backData, this.stoneWall);
    const card = storyCard(progress.save, id);
    const h = H - insets.bottom - 24 - TOP;
    const windowW = WINDOW_W * LARGE;
    const windowX = insets.left + 36 + windowW / 2;
    cardWindow(this, windowX, TOP + (WINDOW_H * LARGE) / 2, LARGE, card);

    // Under the window: on to the won passage before or after this one.
    const targets: Targets = { back: center(back) };
    const near = cardNeighbours(progress.save, IDS, id);
    const under = h - WINDOW_H * LARGE;
    const step = (label: string, to: string | null, side: number) => {
      if (!to) return null;
      const { pages } = this.wallPages();
      // Back then returns to the page of the wall that holds the card on screen.
      const page = pages.findIndex((p) => p.cards.some((c) => c.id === to));
      return center(
        new Button(this, windowX + side * 90, TOP + h - under / 2 + 6, {
          width: 130,
          height: Math.min(64, under - 16),
          radius: 20,
          label,
          fontSize: 26,
          fill: BACK_FILL,
          onTap: () => this.scene.restart({ page, open: to }),
        }),
      );
    };
    const prev = step('◀', near.prev, -1);
    const next = step('▶', near.next, 1);
    if (prev) targets['card:prev'] = prev;
    if (next) targets['card:next'] = next;

    const x = insets.left + 36 + windowW + 32;
    const w = W - insets.right - 24 - x;
    pixelBox(this, UI.panel, x + w / 2, TOP + h / 2, w, h);
    const left = x + PAGE_FRAME + 4;
    const right = x + w - PAGE_FRAME - 4;
    this.add.text(left, TOP + PAGE_FRAME - 4, e.reference, {
      fontFamily: FONT_UI,
      fontSize: '22px',
      fontStyle: 'bold',
      color: '#8a5a00',
    });
    for (let i = 0; i < 3; i++)
      this.add.image(
        right - 16 - (2 - i) * 34,
        TOP + PAGE_FRAME + 10,
        i < card.stars ? UI.star : UI.starEmpty,
      );
    this.add
      .rectangle(left, TOP + PAGE_FRAME + 38, right - left, 3, 0x4a2c12, 0.3)
      .setOrigin(0, 0.5);

    // A long passage scrolls: clip the text to the page below the heading.
    const top = TOP + PAGE_FRAME + 52;
    const room = TOP + h - PAGE_FRAME - top;
    const body = this.add.text(left, top, e.verses.map((v) => `${v.ref}  ${v.text}`).join('\n\n'), {
      fontFamily: FONT_VERSE,
      fontSize: '26px',
      color: COLOR.ink,
      lineSpacing: 6,
      wordWrap: { width: right - left, useAdvancedWrap: true },
    });
    const clip = this.make.graphics({}, false).fillRect(x, top - 4, w, room + 4);
    body.setMask(clip.createGeometryMask());
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => clip.destroy());
    this.scroll = { text: body, top, room, area: new Phaser.Geom.Rectangle(x, TOP, w, h) };
    enableTextScroll(
      this,
      () => this.scroll,
      (s) => updateTestState({ cardScrolled: scrolled(s) }),
    );
    this.publish(targets, { cardOpen: id, cardScrollable: scrolls(this.scroll) });
  }

  private frozen(): boolean {
    return (this.registry.get('debug') as DebugParams | undefined)?.freeze ?? false;
  }

  private publish(targets: Targets, state: Parameters<typeof updateTestState>[0]): void {
    const { width, height } = this.scale.gameSize;
    updateTestState({
      ready: true,
      scene: 'cards',
      targets,
      gameWidth: width,
      gameHeight: height,
      cards: null,
      cardOpen: null,
      cardScrollable: false,
      cardScrolled: 0,
      cardsMoving: [],
      cardMovesLoaded: loadedCardMoves(this),
      ...state,
    });
  }
}
