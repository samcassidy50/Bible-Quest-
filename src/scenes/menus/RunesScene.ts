import Phaser from 'phaser';
import { RUNE_SOURCES } from '../../content';
import { ITEM_IDS, ITEMS, RUNE_SLOTS, runeLabel, type ItemId } from '../../core/battle/runes';
import {
  clearSlot,
  forgeableCount,
  itemOpen,
  knownRecipes,
  newRecipes,
  ownedRunes,
  setRune,
  validSlots,
  type OwnedRune,
} from '../../core/progress/runes';
import { progress } from '../../services/progress';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import { ACTION_INFO } from '../battle/actionInfo';
import { ITEM_ART_CELL, itemArtSprite } from '../itemArt';
import { runeHex, runeIcon } from '../runeIcon';
import { Button } from '../ui/Button';
import { PANEL_INK, panelBox } from '../ui/pixelUi';
import { pulseGlow } from '../ui/pulseGlow';
import { FONT_UI } from '../util';
import { center, loadMenuScene, menuFrame } from './menuFrame';

const SOFT_INK = '#7a5a3a';
const SLOT = 120;
/** Scale of the item picture on an item's own page (32 px icon, about the old 168 px). */
const DETAIL_SCALE = 5;
/** Parchment frame width in design pixels (14 native pixels at the UI's 3x). */
const FRAME = 40;
/** Warm painted setting behind both views. */
const BACKDROP = 'granary';

type Targets = Record<string, { x: number; y: number }>;

/**
 * Blessings (docs/DESIGN.md §2.5): every item has two slots, and each blessing fits one item only, in
 * that item's colour. The screen opens on one button per item; tapping one shows that item's
 * slots and the blessings that fit it. Tap a blessing to set it in a free slot (or, when both are full,
 * then tap a slot to swap it in); tap a set blessing to take it back out. Rules live in
 * core/progress/runes.ts; this scene only draws and forwards.
 */
export class RunesScene extends Phaser.Scene {
  /** The item opened, or null for the item buttons. */
  private item: ItemId | null = null;
  /** The blessing picked (its passage id), waiting for a slot tap because both slots are full. */
  private selected: string | null = null;
  private info?: Phaser.GameObjects.Text;
  private forgeState = { shown: false, glowing: false };

  constructor() {
    super('runes');
  }

  init(data: { item?: ItemId | null; selected?: string | null }): void {
    this.item = data.item ?? null;
    this.selected = data.selected ?? null;
  }

  preload(): void {
    loadMenuScene(this, BACKDROP);
  }

  create(): void {
    if (this.item) this.drawItem(this.item);
    else this.drawOverview();
  }

  // ── The item buttons ──────────────────────────────────────────────────────
  private drawOverview(): void {
    const { insets, back } = menuFrame(this, 'Equipment', 'map', undefined, BACKDROP);
    const { width: W, height: H } = this.scale.gameSize;
    const save = progress.save;
    const runes = ownedRunes(save, RUNE_SOURCES);
    const slots = validSlots(save, RUNE_SOURCES);
    const byId = new Map(runes.map((r) => [r.id, r]));
    const targets: Targets = { back: center(back) };

    // Blessings combine at the Forge, by recipe; its button shows once the first recipe is found
    // and glows while a new one waits to be seen.
    const recipes = knownRecipes(save, RUNE_SOURCES).length;
    const glowing = newRecipes(save, RUNE_SOURCES).length > 0;
    if (recipes > 0) {
      const ready = forgeableCount(save, RUNE_SOURCES);
      const forgeButton = new Button(this, W - insets.right - 24 - 120, insets.top + 50, {
        width: 240,
        height: 60,
        radius: 30,
        label: ready > 0 ? `🔨 Forge (${ready})` : '🔨 Forge',
        fontSize: 22,
        fill: ready > 0 ? 0xc0601e : 0x6b4a3a,
        onTap: () => this.scene.start('forge'),
      });
      if (glowing) pulseGlow(this, forgeButton, 240, 60);
      targets['forge'] = center(forgeButton);
    }
    this.forgeState = { shown: recipes > 0, glowing: recipes > 0 && glowing };

    // Use nearly the whole width: the Back button sits above the row, so no side margin is needed.
    const total = Math.min(W - insets.left - insets.right - 40, 1600);
    const x0 = (W - total) / 2;
    const top = insets.top + 100;
    const bottom = H - insets.bottom - 20;
    const gap = 32;
    const cardW = (total - gap * (ITEM_IDS.length - 1)) / ITEM_IDS.length;
    const cardH = bottom - top;
    const cy = top + cardH / 2;
    // The panel under each picture (name, slots, news); the picture gets the rest of the height.
    const PANEL_H = 210;
    const picH = cardH - PANEL_H;
    // Size of the item picture, as big as fits the space.
    const artScale = Math.max(
      1,
      Math.floor(Math.min(picH - FRAME - 20, cardW - 2 * FRAME - 10) / ITEM_ART_CELL),
    );

    ITEM_IDS.forEach((item, i) => {
      const cx = x0 + i * (cardW + gap) + cardW / 2;
      const open = itemOpen(save, RUNE_SOURCES, item);
      const waiting = runes.filter((r) => r.item === item && !r.slot).length;
      const y0 = cy - cardH / 2;
      // One parchment card per item: the picture on a soft glow, then its name, slots and news
      // under a divider. Locked items are greyed.
      const card = panelBox(this, cx, cy, cardW, cardH);
      if (!open) card.setTint(0xc4b8a2);
      if (open)
        this.add.circle(cx, y0 + picH / 2 + 8, (ITEM_ART_CELL * artScale) / 2, 0xfff1b0, 0.7);
      const nameH = 64;
      const panelTop = y0 + picH;
      this.add.rectangle(cx, panelTop, cardW - 2 * FRAME, 3, 0x4a2c12, 0.3);
      const nameTop = panelTop + 4;
      const slotTop = nameTop + nameH - 8;

      const icon = itemArtSprite(this, item, artScale).setPosition(cx, y0 + picH / 2 + 8);
      if (!open) icon.setAlpha(0.45);

      const name = this.add
        .text(cx, nameTop + nameH / 2, ITEMS[item].name, {
          fontFamily: FONT_UI,
          fontSize: '36px',
          fontStyle: 'bold',
          color: open ? PANEL_INK : SOFT_INK,
        })
        .setOrigin(0.5);
      // Long names (Breastplate) shrink to fit the panel rather than spill over its edge.
      const room = cardW - 2 * FRAME - 16;
      if (name.width > room) name.setFontSize(Math.floor((36 * room) / name.width));

      // The two slots in small, so the player sees what is set without opening the item.
      const miniY = slotTop + 50;
      for (let s = 0; s < RUNE_SLOTS; s++) {
        const sx = cx + (s - (RUNE_SLOTS - 1) / 2) * 74;
        this.add
          .rectangle(sx, miniY, 62, 62, 0x2a1d10, open ? 0.85 : 0.35)
          .setStrokeStyle(3, 0x6b4a22);
        if (open) {
          const id = slots[item][s];
          const held = id ? byId.get(id) : undefined;
          runeIcon(this, sx, miniY, 44, item, held?.kind, true, held?.tier);
        } else {
          this.add.text(sx, miniY, '🔒', { fontSize: '22px' }).setOrigin(0.5).setAlpha(0.6);
        }
      }
      const note = !open
        ? `Earn the ${ACTION_INFO[item].short} on the map`
        : waiting > 0
          ? `${waiting} new blessing${waiting > 1 ? 's' : ''} to set`
          : '';
      if (note)
        this.add
          .text(cx, miniY + 42, note, {
            fontFamily: FONT_UI,
            fontSize: '15px',
            fontStyle: open ? 'bold' : 'normal',
            color: open ? '#2f7a3a' : SOFT_INK,
            align: 'center',
            wordWrap: { width: cardW - 40 },
          })
          .setOrigin(0.5, 0);

      const hit = this.add
        .zone(cx, cy, cardW, cardH)
        .setInteractive({ useHandCursor: true })
        .on('pointerup', () => {
          sfx.play('uiTap');
          this.scene.restart({ item, selected: null });
        });
      targets[`item:${item}`] = center(hit);
    });

    this.publish(targets, []);
  }

  // ── One item: its slots and the blessings that fit it ─────────────────────────
  private drawItem(item: ItemId): void {
    const { insets, back } = menuFrame(
      this,
      `${ITEMS[item].name} Blessings`,
      'runes',
      { item: null, selected: null },
      BACKDROP,
    );
    const { width: W, height: H } = this.scale.gameSize;
    const save = progress.save;
    const open = itemOpen(save, RUNE_SOURCES, item);
    const runes = ownedRunes(save, RUNE_SOURCES).filter((r) => r.item === item);
    const slots = validSlots(save, RUNE_SOURCES)[item];
    const byId = new Map(runes.map((r) => [r.id, r]));
    const selected = this.selected ? byId.get(this.selected) : undefined;
    const targets: Targets = { back: center(back) };

    const total = Math.min(W - insets.left - insets.right - 48, 1180);
    const x0 = (W - total) / 2;
    const top = insets.top + 100;
    const bottom = H - insets.bottom - 16;
    const gap = 20;
    const leftW = Math.round(total * 0.42);
    const rightW = total - leftW - gap;
    const panelH = bottom - top;

    // Left: the item and its two slots.
    const lx = x0 + leftW / 2;
    const card = panelBox(this, lx, top + panelH / 2, leftW, panelH);
    if (!open) card.setTint(0x9a9080);
    // The item picture big and centred, its name under it, then its two slots.
    itemArtSprite(this, item, DETAIL_SCALE).setPosition(
      lx,
      top + 26 + (ITEM_ART_CELL * DETAIL_SCALE) / 2,
    );
    this.add
      .text(lx, top + 34 + ITEM_ART_CELL * DETAIL_SCALE, ITEMS[item].name, {
        fontFamily: FONT_UI,
        fontSize: '30px',
        fontStyle: 'bold',
        color: PANEL_INK,
      })
      .setOrigin(0.5, 0);

    const slotY = top + 110 + ITEM_ART_CELL * DETAIL_SCALE + SLOT / 2;
    for (let s = 0; s < RUNE_SLOTS; s++) {
      const sx = lx + (s - (RUNE_SLOTS - 1) / 2) * (SLOT + 30);
      const id = slots[s] ?? null;
      const swap = open && !!selected;
      const socket = this.add
        .rectangle(sx, slotY, SLOT, SLOT, 0x2a1d10, open ? 0.85 : 0.35)
        .setStrokeStyle(swap ? 5 : 3, swap ? 0xfff1b0 : 0x6b4a22);
      if (open) {
        const rune = id ? byId.get(id) : undefined;
        runeIcon(this, sx, slotY, SLOT - 34, item, rune?.kind, true, rune?.tier);
        if (rune)
          this.add
            .text(
              sx,
              slotY + SLOT / 2 + 8,
              runeLabel(rune.kind, rune.tier).name.replace('Blessing of ', ''),
              {
                fontFamily: FONT_UI,
                fontSize: '19px',
                fontStyle: 'bold',
                color: runeHex(item),
                stroke: '#3a2410',
                strokeThickness: 3,
              },
            )
            .setOrigin(0.5, 0);
        this.add
          .text(
            sx,
            slotY + SLOT / 2 + (rune ? 36 : 8),
            rune ? runeLabel(rune.kind, rune.tier).effect : 'Empty',
            {
              fontFamily: FONT_UI,
              fontSize: '15px',
              color: rune ? PANEL_INK : SOFT_INK,
              align: 'center',
              wordWrap: { width: SLOT + 20, useAdvancedWrap: true },
            },
          )
          .setOrigin(0.5, 0);
      } else {
        this.add.text(sx, slotY, '🔒', { fontSize: '34px' }).setOrigin(0.5).setAlpha(0.6);
      }
      socket.setInteractive({ useHandCursor: open }).on('pointerup', () => this.tapSlot(item, s));
      targets[`slot:${item}:${s}`] = center(socket);
    }

    // Right: the blessings for this item still in the bag.
    const rx = x0 + leftW + gap;
    panelBox(this, rx + rightW / 2, top + panelH / 2, rightW, panelH);
    const bag = runes.filter((r) => !r.slot);
    this.add
      .text(rx + 28, top + 26, `${ITEMS[item].name} blessings in your bag (${bag.length})`, {
        fontFamily: FONT_UI,
        fontSize: '21px',
        fontStyle: 'bold',
        color: PANEL_INK,
      })
      .setOrigin(0, 0);
    // One row per kind of blessing (each item takes two kinds), with how many are waiting: a long
    // map awards many of each, and one row apiece would run off the screen. Tapping a row sets
    // the first one of that kind.
    const rows = new Map<string, OwnedRune[]>();
    for (const r of bag)
      rows.set(`${r.kind}:${r.tier}`, [...(rows.get(`${r.kind}:${r.tier}`) ?? []), r]);
    const rowH = 76;
    [...rows.values()].forEach((group, i) => {
      const r = group[0]!;
      const label = runeLabel(r.kind, r.tier);
      const y = top + 100 + i * rowH;
      const isSel =
        !!selected && selected.kind === r.kind && selected.tier === r.tier && !selected.slot;
      const hit = this.add
        .rectangle(rx + rightW / 2, y, rightW - 48, rowH - 10, isSel ? 0xfff1b0 : 0x000000)
        .setFillStyle(isSel ? 0xfff1b0 : 0x000000, isSel ? 0.9 : 0.08)
        .setStrokeStyle(isSel ? 4 : 0, 0xb07d00);
      runeIcon(this, rx + 70, y, 54, item, r.kind, true, r.tier);
      this.add
        .text(rx + 114, y - 4, label.name + (group.length > 1 ? `  x${group.length}` : ''), {
          fontFamily: FONT_UI,
          fontSize: '19px',
          fontStyle: 'bold',
          color: runeHex(item),
          stroke: '#3a2410',
          strokeThickness: 3,
        })
        .setOrigin(0, 1);
      this.add
        .text(rx + 114, y + 2, label.effect, {
          fontFamily: FONT_UI,
          fontSize: '16px',
          color: PANEL_INK,
        })
        .setOrigin(0, 0);
      hit.setInteractive({ useHandCursor: true }).on('pointerup', () => this.tapBag(item, r.id));
      targets[`rune:${r.id}`] = center(hit);
    });

    this.info = this.add
      .text(rx + 28, bottom - 24, '', {
        fontFamily: FONT_UI,
        fontSize: '17px',
        color: SOFT_INK,
        wordWrap: { width: rightW - 56 },
        lineSpacing: 4,
      })
      .setOrigin(0, 1);
    const name = ITEMS[item].name;
    if (!open)
      this.info.setText(`Earn the ${ACTION_INFO[item].short} on the map to set these blessings.`);
    else if (selected)
      this.info.setText(
        `Both slots are full: tap a slot to swap in the ${runeLabel(selected.kind, selected.tier).name}.`,
      );
    else if (runes.length === 0)
      this.info.setText(`Win passages on the map to earn blessings for the ${name}.`);
    else if (bag.length > 0)
      this.info.setText('Tap a blessing to set it. Tap a set blessing to take it out.');
    else this.info.setText('Tap a set blessing to take it out.');

    this.publish(
      targets,
      bag.map((r) => r.id),
    );
  }

  private publish(targets: Targets, bag: string[]): void {
    const { width: W, height: H } = this.scale.gameSize;
    updateTestState({
      ready: true,
      scene: 'runes',
      targets,
      runes: { item: this.item, selected: this.selected, bag, forge: this.forgeState },
      gameWidth: W,
      gameHeight: H,
    });
  }

  /** A blessing goes straight into the first free slot; with both full it waits for a slot tap. */
  private tapBag(item: ItemId, id: string): void {
    const save = progress.save;
    if (!itemOpen(save, RUNE_SOURCES, item)) return;
    const free = validSlots(save, RUNE_SOURCES)[item].findIndex((s) => s === null);
    if (free >= 0) {
      progress.update((s) => setRune(s, RUNE_SOURCES, id, item, free));
      sfx.play('poweredUp');
      this.scene.restart({ item, selected: null });
      return;
    }
    sfx.play('uiTap');
    this.scene.restart({ item, selected: this.selected === id ? null : id });
  }

  private tapSlot(item: ItemId, index: number): void {
    const save = progress.save;
    if (!itemOpen(save, RUNE_SOURCES, item)) return;
    if (this.selected) {
      const id = this.selected;
      progress.update((s) => setRune(s, RUNE_SOURCES, id, item, index));
      sfx.play('poweredUp');
      this.scene.restart({ item, selected: null });
      return;
    }
    if (!validSlots(save, RUNE_SOURCES)[item][index]) return;
    progress.update((s) => clearSlot(s, RUNE_SOURCES, item, index));
    sfx.play('uiTap');
    this.scene.restart({ item, selected: null });
  }
}
