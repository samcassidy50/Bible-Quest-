import Phaser from 'phaser';
import { ENCOUNTERS } from '../../content';
import { progress } from '../../services/progress';
import { updateTestState } from '../../services/testHooks';
import { COLOR } from '../battle/actionInfo';
import { Button } from '../ui/Button';
import { PIXEL_INK, pixelBox, UI } from '../ui/pixelUi';
import { FONT_TITLE, FONT_UI, FONT_VERSE } from '../util';
import { BACK_FILL, center, menuFrame } from './menuFrame';

const ROW = 52;
/** Parchment frame width in design pixels (14 native pixels at the UI's 3x). */
const FRAME = 40;
/** Top and bottom of the list panel and the passage page. */
const TOP = 104;
const BOTTOM_GAP = 24;
const SOFT_INK = '#7a5a3a';
/** The list button of the passage being read. */
const OPEN_FILL = 0x2f7a3a;

/**
 * Verse Journal (docs/DESIGN.md §2.5): reread every passage you have completed. The list pages
 * when there are more passages than fit on the screen, and a long passage scrolls inside its page
 * (drag or mouse wheel).
 */
export class JournalScene extends Phaser.Scene {
  private page?: Phaser.GameObjects.Container;
  /** Which page of the passage list is shown (0-based), kept across restarts. */
  private listPage = 0;
  private open: string | null = null;
  private body?: Phaser.GameObjects.Text;
  private bodyTop = 0;
  private bodyRoom = 0;
  private drag: { y: number; start: number } | null = null;
  /** Left edge of the passage page: just right of the list (which starts after the safe area). */
  private pageX = 340;
  private rightInset = 0;
  /** List buttons by passage id, so the open one can be highlighted. */
  private entries = new Map<string, Button>();

  constructor() {
    super('journal');
  }

  init(data: { listPage?: number; open?: string | null }): void {
    this.listPage = data.listPage ?? 0;
    this.open = data.open ?? null;
  }

  create(): void {
    const { insets, back } = menuFrame(this, 'Verse Journal', 'map', undefined, 'canaan');
    const { width: W, height: H } = this.scale.gameSize;
    const done = ENCOUNTERS.filter((e) => e.id in progress.save.completed);
    const targets: Record<string, { x: number; y: number }> = { back: center(back) };
    this.page = undefined;
    this.body = undefined;
    this.entries.clear();

    if (done.length === 0) {
      const cy = (TOP + H - BOTTOM_GAP) / 2;
      pixelBox(this, UI.panel, W / 2, cy, Math.min(W - 80, 640), 260);
      this.add
        .text(W / 2, cy - 40, 'Your journal is empty', {
          fontFamily: FONT_TITLE,
          fontSize: '32px',
          fontStyle: 'bold',
          color: PIXEL_INK,
        })
        .setOrigin(0.5);
      this.add
        .text(
          W / 2,
          cy + 22,
          'Win a passage on the map to add it here,\nthen come back to read it again.',
          {
            fontFamily: FONT_UI,
            fontSize: '22px',
            color: SOFT_INK,
            align: 'center',
            lineSpacing: 6,
          },
        )
        .setOrigin(0.5);
      this.publish(targets, null, 0, 0);
      return;
    }

    // Passage list on a parchment panel on the left, a page of it at a time; the chosen passage
    // on a parchment page on the right.
    const listW = 280 + 2 * FRAME - 12;
    const listX = insets.left + 24 + listW / 2;
    this.pageX = listX + listW / 2 + 20;
    this.rightInset = insets.right;
    const panelH = H - BOTTOM_GAP - TOP;
    pixelBox(this, UI.panel, listX, TOP + panelH / 2, listW, panelH);
    const listTop = TOP + FRAME - 6 + ROW / 2;
    const fit = Math.max(2, Math.floor((H - BOTTOM_GAP - FRAME + 6 - listTop + ROW / 2) / ROW));
    const paged = done.length > fit;
    const perPage = paged ? fit - 1 : fit; // the last row holds the page buttons
    const pages = Math.ceil(done.length / perPage);
    this.listPage = Phaser.Math.Clamp(this.listPage, 0, pages - 1);
    const shown = done.slice(this.listPage * perPage, (this.listPage + 1) * perPage);
    shown.forEach((e, i) => {
      const b = new Button(this, listX, listTop + i * ROW, {
        width: 280,
        height: 44,
        radius: 22,
        label: e.title,
        fontSize: 19,
        fill: BACK_FILL,
        onTap: () => this.show(e.id),
      });
      targets[`entry:${e.id}`] = center(b);
      this.entries.set(e.id, b);
    });
    if (paged) {
      const y = listTop + perPage * ROW;
      const turn = (d: number) => this.scene.restart({ listPage: this.listPage + d, open: null });
      const prev = new Button(this, listX - 100, y, {
        width: 72,
        height: 44,
        radius: 22,
        label: '◀',
        fontSize: 20,
        fill: BACK_FILL,
        onTap: () => this.listPage > 0 && turn(-1),
      }).setAlpha(this.listPage > 0 ? 1 : 0.35);
      const next = new Button(this, listX + 100, y, {
        width: 72,
        height: 44,
        radius: 22,
        label: '▶',
        fontSize: 20,
        fill: BACK_FILL,
        onTap: () => this.listPage < pages - 1 && turn(1),
      }).setAlpha(this.listPage < pages - 1 ? 1 : 0.35);
      this.add
        .text(listX, y, `${this.listPage + 1} / ${pages}`, {
          fontFamily: FONT_UI,
          fontSize: '20px',
          fontStyle: 'bold',
          color: PIXEL_INK,
        })
        .setOrigin(0.5);
      targets['journal:prev'] = center(prev);
      targets['journal:next'] = center(next);
    }

    this.setupScroll();
    const first = this.open && done.some((e) => e.id === this.open) ? this.open : shown[0]!.id;
    this.show(first);
    this.publish(targets, first, this.listPage, pages);
  }

  private show(id: string): void {
    const e = ENCOUNTERS.find((x) => x.id === id)!;
    const { width: W, height: H } = this.scale.gameSize;
    const x = this.pageX;
    const w = W - x - 24 - this.rightInset;
    const h = H - BOTTOM_GAP - TOP;
    this.open = id;
    for (const [entry, b] of this.entries) b.setFill(entry === id ? OPEN_FILL : BACK_FILL);
    this.page?.destroy();
    const bg = pixelBox(this, UI.panel, w / 2, h / 2, w, h);
    const pad = FRAME + 4;
    const head = this.add.text(pad, FRAME - 4, `${e.title} · ${e.reference}`, {
      fontFamily: FONT_UI,
      fontSize: '22px',
      fontStyle: 'bold',
      color: '#8a5a00',
    });
    const rule = this.add
      .rectangle(pad, FRAME + 38, w - 2 * pad, 3, 0x4a2c12, 0.3)
      .setOrigin(0, 0.5);
    const bodyTop = FRAME + 52;
    const body = this.add.text(
      pad,
      bodyTop,
      e.verses.map((v) => `${v.ref}  ${v.text}`).join('\n\n'),
      {
        fontFamily: FONT_VERSE,
        fontSize: '26px',
        color: COLOR.ink,
        lineSpacing: 6,
        wordWrap: { width: w - 2 * pad, useAdvancedWrap: true },
      },
    );
    const stars = progress.save.completed[id]?.stars ?? 0;
    const starText = this.add
      .text(w - pad, FRAME - 8, '★'.repeat(stars) + '☆'.repeat(3 - stars), {
        fontFamily: FONT_UI,
        fontSize: '26px',
        color: '#b07d00',
      })
      .setOrigin(1, 0);
    this.page = this.add.container(x, TOP, [bg, head, rule, body, starText]);

    // A long passage scrolls inside the page: clip the text to the page below the heading.
    const top = TOP + bodyTop - 6;
    const room = h - bodyTop + 6 - FRAME;
    const maskShape = this.make.graphics({}, false).fillRect(x, top, w, room);
    body.setMask(maskShape.createGeometryMask());
    this.page.once(Phaser.GameObjects.Events.DESTROY, () => maskShape.destroy());
    this.body = body;
    this.bodyTop = bodyTop;
    this.bodyRoom = room;
    updateTestState({ journalOpen: id, journalScrollable: body.height > room });
  }

  /** Drag the page (or turn the mouse wheel) to scroll a passage that is taller than the page. */
  private setupScroll(): void {
    const scrollTo = (y: number) => {
      if (!this.body) return;
      const min = this.bodyTop - Math.max(0, this.body.height - this.bodyRoom);
      this.body.y = Phaser.Math.Clamp(y, min, this.bodyTop);
    };
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => {
      if (this.body && p.x > this.pageX) this.drag = { y: p.y, start: this.body.y };
    });
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => {
      if (this.drag && p.isDown) scrollTo(this.drag.start + (p.y - this.drag.y));
    });
    this.input.on('pointerup', () => (this.drag = null));
    this.input.on(
      'wheel',
      (_p: Phaser.Input.Pointer, _o: unknown, _dx: number, dy: number) =>
        this.body && scrollTo(this.body.y - dy),
    );
  }

  private publish(
    targets: Record<string, { x: number; y: number }>,
    open: string | null,
    page: number,
    pages: number,
  ): void {
    const { width, height } = this.scale.gameSize;
    updateTestState({
      ready: true,
      scene: 'journal',
      targets,
      gameWidth: width,
      gameHeight: height,
      journalOpen: open,
      journalPage: pages > 0 ? { page, pages } : null,
    });
  }
}
