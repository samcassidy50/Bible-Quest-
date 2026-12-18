import Phaser from 'phaser';
import { RUNE_SOURCES } from '../../content';
import { ITEMS, MERGEABLE_RUNES, RUNES, runeLabel } from '../../core/battle/runes';
import { mergeRunes, ownedRunes } from '../../core/progress/runes';
import { progress } from '../../services/progress';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import { runeHex, runeIcon } from '../runeIcon';
import { Button } from '../ui/Button';
import { PIXEL_INK, pixelBox, UI } from '../ui/pixelUi';
import { FONT_UI } from '../util';
import { center, menuFrame } from './menuFrame';

const SOFT_INK = '#7a5a3a';
const ROW_H = 98;

/**
 * Merge Stones: one row for each kind of blessing that can merge, showing how many plain ones the
 * hero owns. Two of a kind (set in an item or waiting in the bag) merge into one stronger tier-2
 * blessing. Rules live in core/progress/runes.ts (`mergeRunes`); this scene only draws and forwards.
 */
export class MergeScene extends Phaser.Scene {
  constructor() {
    super('merge');
  }

  create(): void {
    // Same granary backdrop as Equipment, which this screen opens from.
    const { insets, back } = menuFrame(
      this,
      'Merge Stones',
      'runes',
      { item: null, selected: null },
      'granary',
    );
    const { width: W, height: H } = this.scale.gameSize;
    const owned = ownedRunes(progress.save, RUNE_SOURCES);
    const targets: Record<string, { x: number; y: number }> = { back: center(back) };
    const ready: string[] = [];

    const total = Math.min(W - insets.left - insets.right - 48, 1000);
    const x0 = (W - total) / 2;
    const top = insets.top + 100;
    const kinds = MERGEABLE_RUNES.filter((k) => owned.some((r) => r.kind === k));
    // The panel fills the screen down to the bottom edge, so an empty screen doesn't look unfinished.
    const panelH = H - insets.bottom - 20 - top;
    pixelBox(this, UI.panel, W / 2, top + panelH / 2, total, panelH);

    this.add
      .text(W / 2, top + 30, 'Two stones of a kind make one stronger stone that takes one slot.', {
        fontFamily: FONT_UI,
        fontSize: '21px',
        fontStyle: 'bold',
        color: PIXEL_INK,
        align: 'center',
        wordWrap: { width: total - 80 },
      })
      .setOrigin(0.5, 0);

    if (kinds.length === 0) {
      // An example in place of the rows: two faded stones becoming one stronger one.
      const kind = MERGEABLE_RUNES[0]!;
      const item = RUNES[kind].item;
      const ey = top + panelH / 2 - 10;
      this.add.circle(W / 2, ey, 120, 0xfff1b0, 0.55);
      runeIcon(this, W / 2 - 110, ey, 64, item, kind).setAlpha(0.45);
      runeIcon(this, W / 2 - 36, ey, 64, item, kind).setAlpha(0.45);
      this.add
        .text(W / 2 + 28, ey, '→', { fontFamily: FONT_UI, fontSize: '38px', color: SOFT_INK })
        .setOrigin(0.5);
      runeIcon(this, W / 2 + 100, ey, 80, item, kind, true, 2).setAlpha(0.6);
      this.add
        .text(W / 2, ey + 92, 'Win passages on the map to earn stones to merge.', {
          fontFamily: FONT_UI,
          fontSize: '21px',
          color: SOFT_INK,
        })
        .setOrigin(0.5, 0);
    }

    kinds.forEach((kind, i) => {
      const plain = owned.filter((r) => r.kind === kind && r.tier === 1);
      const merged = owned.filter((r) => r.kind === kind && r.tier === 2).length;
      const item = RUNES[kind].item;
      const y = top + 84 + i * ROW_H + ROW_H / 2;
      const keep = plain.find((r) => r.slot) ?? plain[0];
      const absorb = plain.find((r) => r !== keep && !r.slot) ?? plain.find((r) => r !== keep);
      const can = !!keep && !!absorb;
      if (can) ready.push(kind);

      this.add
        .rectangle(W / 2, y, total - 80, ROW_H - 12, 0x4a2c12, 0.1)
        .setStrokeStyle(0, 0x000000);
      // Two plain stones → one tier-2 stone.
      const gx = x0 + 100;
      runeIcon(this, gx, y, 56, item, kind).setAlpha(plain.length >= 1 ? 1 : 0.3);
      runeIcon(this, gx + 66, y, 56, item, kind).setAlpha(plain.length >= 2 ? 1 : 0.3);
      this.add
        .text(gx + 112, y, '→', { fontFamily: FONT_UI, fontSize: '34px', color: PIXEL_INK })
        .setOrigin(0.5);
      runeIcon(this, gx + 168, y, 64, item, kind, true, 2);

      const label = runeLabel(kind, 2);
      this.add
        .text(gx + 230, y - 10, label.name, {
          fontFamily: FONT_UI,
          fontSize: '24px',
          fontStyle: 'bold',
          color: runeHex(item),
          stroke: '#3a2410',
          strokeThickness: 3,
        })
        .setOrigin(0, 1);
      this.add
        .text(gx + 230, y - 4, `${label.effect}  ·  ${ITEMS[item].name}`, {
          fontFamily: FONT_UI,
          fontSize: '18px',
          color: PIXEL_INK,
        })
        .setOrigin(0, 0);
      this.add
        .text(
          gx + 230,
          y + 24,
          `You have ${plain.length} plain${merged > 0 ? `, ${merged} merged already` : ''}`,
          { fontFamily: FONT_UI, fontSize: '15px', color: SOFT_INK },
        )
        .setOrigin(0, 0);

      const button = new Button(this, x0 + total - 40 - 100, y, {
        width: 190,
        height: 64,
        radius: 20,
        label: can ? 'Merge' : 'Need 2',
        fontSize: 24,
        fill: can ? 0x2f7a3a : 0x9a7a52,
        onTap: () => (can ? this.merge(keep!.id, absorb!.id) : undefined),
      }).setAlpha(can ? 1 : 0.55);
      if (can) targets[`merge:${kind}`] = center(button);
    });

    updateTestState({
      ready: true,
      scene: 'merge',
      targets,
      merge: { ready },
      gameWidth: W,
      gameHeight: H,
    });
  }

  private merge(keepId: string, absorbId: string): void {
    progress.update((s) => mergeRunes(s, RUNE_SOURCES, keepId, absorbId));
    sfx.play('ultimate');
    this.scene.restart();
  }
}
