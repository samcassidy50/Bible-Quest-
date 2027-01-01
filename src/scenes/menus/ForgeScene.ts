import Phaser from 'phaser';
import { RUNE_SOURCES } from '../../content';
import { RECIPE_IDS, RECIPES, type RecipeId } from '../../core/battle/recipes';
import { ITEMS, RUNES, runeLabel, type BlessingKind, type RuneTier } from '../../core/battle/runes';
import type { DebugParams } from '../../core/debugParams';
import {
  forge,
  forgeIngredients,
  forgePreview,
  ingredientCounts,
  knownRecipes,
  markRecipesSeen,
  newRecipes,
  ownedRunes,
} from '../../core/progress/runes';
import { progress } from '../../services/progress';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import { recipeIcon, runeHex, runeIcon } from '../runeIcon';
import { Button } from '../ui/Button';
import { PANEL_INK, panelBox } from '../ui/pixelUi';
import { FONT_HEADING, FONT_UI, tweenAsync, wait } from '../util';
import { center, menuFrame } from './menuFrame';
import { forgeHearth, loadForgeFire, type ForgeFire } from './forgeFire';
import { readSafeAreaInsets, toGameInsets } from '../../services/safeArea';

const SOFT_INK = '#7a5a3a';
const GOOD_INK = '#23692f';
const WARN_INK = '#8f3b12';
const READY = 0x3fae55;
/** Height of the panel over the fire. */
const PANEL_H = 236;

type Targets = Record<string, { x: number; y: number }>;

/**
 * The Forge (docs/DESIGN.md §2.5): a close-up of a smith's fire, where blessings combine, by
 * recipe only. The recipe book on the left lists every recipe, one per row: found ones by name
 * with their two ingredients' marks and how many the hero holds (glowing green when ready), the
 * rest as sealed "???" scrolls. Tapping a found recipe shows its ingredients over the fire and what
 * forging would change; Forge drops them in (bag first, then set ones), the fire roars and the new
 * blessing rises out of the flames. Rules live
 * in core/progress/runes.ts (`forge`); this scene only draws and forwards.
 */
export class ForgeScene extends Phaser.Scene {
  private selected: RecipeId | null = null;
  /** The blessing just forged (its id), shown rising from the fire. */
  private made: string | null = null;
  private busy = false;
  private targets: Targets = {};
  private fire!: ForgeFire;
  /** The fire's own objects: they stay while everything over them is drawn again. */
  private hearth = new Set<Phaser.GameObjects.GameObject>();
  private burning = false;
  /** What the chosen recipe's panel says forging would change (for tests). */
  private preview: string[] = [];

  constructor() {
    super('forge');
  }

  init(data: { selected?: RecipeId | null }): void {
    this.selected = data.selected ?? null;
    this.made = null;
    this.busy = false;
    this.hearth.clear();
    this.burning = false;
  }

  preload(): void {
    loadForgeFire(this);
  }

  create(): void {
    // Opening the Forge settles any new recipes (the glow on the buttons stops).
    if (newRecipes(progress.save, RUNE_SOURCES).length > 0)
      progress.update((s) => markRecipesSeen(s, RUNE_SOURCES));
    this.draw();
  }

  /** Draws the screen again for another choice, over the same fire (a new one would jump). */
  private redraw(selected: RecipeId): void {
    this.selected = selected;
    this.made = null;
    this.busy = false;
    for (const o of [...this.children.list]) {
      if (this.hearth.has(o)) continue;
      this.tweens.killTweensOf(o);
      o.destroy();
    }
    this.draw();
  }

  private draw(): void {
    const { width: W, height: H } = this.scale.gameSize;
    const freeze = (this.registry.get('debug') as DebugParams | undefined)?.freeze ?? false;
    const insets = toGameInsets(readSafeAreaInsets(), W, this.scale.displaySize.width);
    const bookW = Math.min(440, W * 0.36);
    const bookRight = insets.left + 20 + bookW;
    const fireX = Math.round((bookRight + W - insets.right) / 2);
    const { back } = menuFrame(this, 'The Forge', 'runes', undefined, (scene) => {
      if (this.hearth.size > 0) return;
      this.fire = forgeHearth(scene, fireX, freeze, () => {
        this.burning = true;
        this.sync();
      });
      this.hearth = new Set(scene.children.list);
    });
    const save = progress.save;
    const known = knownRecipes(save, RUNE_SOURCES);
    if (!this.selected || !known.includes(this.selected)) this.selected = known[0] ?? null;
    this.targets = { back: center(back) };

    // ── The recipe book: one full-width row per recipe ──────────────────
    const top = insets.top + 96;
    const bottom = H - insets.bottom - 16;
    const bookX = bookRight - bookW / 2;
    panelBox(this, bookX, (top + bottom) / 2, bookW, bottom - top);
    this.add
      .text(bookX, top + 20, `Recipes found: ${known.length} of ${RECIPE_IDS.length}`, {
        fontFamily: FONT_UI,
        fontSize: '20px',
        fontStyle: 'bold',
        color: PANEL_INK,
      })
      .setOrigin(0.5, 0);
    const listTop = top + 54;
    const rowW = bookW - 44;
    const rowH = Math.min(46, (bottom - 22 - listTop) / RECIPE_IDS.length);
    RECIPE_IDS.forEach((id, i) =>
      this.recipeRow(id, bookX, listTop + rowH * (i + 0.5), rowW, rowH - 4, known.includes(id)),
    );

    // ── The chosen recipe, over the fire ────────────────────────────────
    const panelW = Math.min(W - bookRight - insets.right - 40, 560);
    const panelX = fireX;
    const panelY = top + PANEL_H / 2;
    panelBox(this, panelX, panelY, panelW, PANEL_H);
    this.preview = [];
    const sel = this.selected;
    if (!sel) {
      this.add
        .text(panelX, panelY, 'Find recipes on your journey,\nthen forge them here.', {
          fontFamily: FONT_UI,
          fontSize: '22px',
          fontStyle: 'bold',
          color: PANEL_INK,
          align: 'center',
        })
        .setOrigin(0.5);
    } else {
      const gemsY = Math.round((panelY + PANEL_H / 2 + this.fire.y) / 2);
      this.showRecipe(sel, panelX, panelY, panelW, gemsY);
    }

    this.sync();
  }

  /** One recipe in the book: its name, its two ingredients' marks and the count held, or a sealed scroll. */
  private recipeRow(id: RecipeId, x: number, y: number, w: number, h: number, found: boolean) {
    const r = RECIPES[id];
    const item = RUNES[r.output.kind].item;
    const chosen = id === this.selected;
    const box = this.add
      .rectangle(x, y, w, h, chosen ? 0xfff1b0 : 0x4a2c12, chosen ? 0.8 : 0.1)
      .setStrokeStyle(chosen ? 3 : 0, 0xc8902c);
    const left = x - w / 2 + 10;
    const icon = Math.max(30, Math.min(36, h - 2)); // big enough to show the mark
    if (!found) {
      recipeIcon(this, left + 12, y, h * 0.8, null);
      this.add
        .text(left + 32, y, '???', { fontFamily: FONT_HEADING, fontSize: '22px', color: SOFT_INK })
        .setOrigin(0, 0.5);
      return;
    }
    const can = !!forgeIngredients(progress.save, RUNE_SOURCES, id);
    if (can) {
      if (!chosen) box.setFillStyle(0xcdf0c4, 0.95);
      box.setStrokeStyle(chosen ? 4 : 3, READY);
      this.readyGlow(x, y, w, h);
    }
    const name = this.add
      .text(left, y, runeLabel(r.output.kind, r.output.tier).name.replace('Blessing of ', ''), {
        fontFamily: FONT_UI,
        fontSize: '20px',
        fontStyle: 'bold',
        color: runeHex(item),
        stroke: '#3a2410',
        strokeThickness: 3,
      })
      .setOrigin(0, 0.5);
    let ix = Math.max(left + name.width + 18, x - w / 2 + w * 0.5) + icon / 2;
    r.inputs.forEach((input, i) => {
      if (i) {
        this.add
          .text(ix, y, '+', {
            fontFamily: FONT_UI,
            fontSize: '18px',
            color: PANEL_INK,
          })
          .setOrigin(0.5);
        ix += icon * 0.78;
      }
      runeIcon(this, ix, y, icon, RUNES[input.kind].item, input.kind, true, input.tier);
      ix += icon * 0.85;
    });
    const counts = ingredientCounts(progress.save, RUNE_SOURCES, id);
    const have = counts.reduce((n, c) => n + c.have, 0);
    this.add
      .text(x + w / 2 - 10, y, can ? '✓ Ready' : `${have} of 2`, {
        fontFamily: FONT_UI,
        fontSize: '17px',
        fontStyle: 'bold',
        color: can ? GOOD_INK : SOFT_INK,
      })
      .setOrigin(1, 0.5);
    box.setInteractive().on('pointerdown', () => {
      if (this.busy) return;
      sfx.play('uiTap');
      this.redraw(id);
    });
    this.targets[`recipe:${id}`] = center(box);
  }

  /** A soft green glow breathing around a recipe that can be forged now. */
  private readyGlow(x: number, y: number, w: number, h: number): void {
    const glow = this.add.rectangle(x, y, w + 6, h + 6).setStrokeStyle(4, READY, 0.55);
    if ((this.registry.get('debug') as DebugParams | undefined)?.freeze) return;
    this.tweens.add({
      targets: glow,
      alpha: 0.15,
      duration: 900,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
  }

  /** What forging would change, one "Attack 17 → 20" each, side by side on one line. */
  private showChanges(id: RecipeId, px: number, y: number): void {
    const p = forgePreview(progress.save, RUNE_SOURCES, id);
    if (!p) return;
    const parts = p.toBag
      ? [{ text: 'Goes in your bag, ready to set', color: GOOD_INK }]
      : p.changes.map((c) => ({
          text: `${c.label} ${c.before} → ${c.after}`,
          color: c.better ? GOOD_INK : WARN_INK,
        }));
    if (parts.length === 0) parts.push({ text: 'Same strength as now', color: SOFT_INK });
    this.preview = parts.map((t) => t.text);
    const gap = 26;
    const texts = parts.map((t) =>
      this.add
        .text(0, y, t.text, {
          fontFamily: FONT_UI,
          fontSize: '20px',
          fontStyle: 'bold',
          color: t.color,
        })
        .setOrigin(0, 0.5),
    );
    let x = px - (texts.reduce((n, t) => n + t.width, 0) + gap * (texts.length - 1)) / 2;
    for (const t of texts) {
      t.setX(x);
      x += t.width + gap;
    }
  }

  /** What the hero holds of the chosen recipe's ingredients: "You have 1 of 2 Might." */
  private lacking(id: RecipeId): string {
    const name = (c: { kind: BlessingKind; tier: RuneTier }) =>
      runeLabel(c.kind, c.tier).name.replace('Blessing of ', '');
    const counts = ingredientCounts(progress.save, RUNE_SOURCES, id);
    if (counts.length === 1)
      return `You have ${counts[0]!.have} of ${counts[0]!.need} ${name(counts[0]!)}.`;
    return `You still need ${counts
      .filter((c) => c.have < c.need)
      .map(name)
      .join(' and ')}.`;
  }

  /** The chosen recipe: its effect and what it would change, its ingredients, and the Forge button. */
  private showRecipe(id: RecipeId, px: number, py: number, pw: number, gemsY: number) {
    const r = RECIPES[id];
    const out = runeLabel(r.output.kind, r.output.tier);
    const item = RUNES[r.output.kind].item;
    this.add
      .text(px, py - 90, out.name, {
        fontFamily: FONT_HEADING,
        fontSize: '30px',
        fontStyle: 'bold',
        color: runeHex(item),
        stroke: '#ffffff',
        strokeThickness: 3,
      })
      .setOrigin(0.5);
    this.add
      .text(px, py - 66, `${out.effect}  ·  ${ITEMS[item].name}`, {
        fontFamily: FONT_UI,
        fontSize: '18px',
        color: PANEL_INK,
        align: 'center',
        wordWrap: { width: pw - 40 },
      })
      .setOrigin(0.5, 0);
    const used = forgeIngredients(progress.save, RUNE_SOURCES, id);
    const counts = ingredientCounts(progress.save, RUNE_SOURCES, id);
    const has = (i: 0 | 1) => (counts.length === 1 ? counts[0]!.have > i : counts[i]!.have > 0);
    // The two ingredients hover over the fire, bobbing in the heat. One the hero lacks is faded on
    // a dark socket, so it does not get lost in the flames.
    const gems = r.inputs.map((input, i) => {
      if (!has(i as 0 | 1))
        this.add
          .circle(px + (i ? 70 : -70), gemsY, 52, 0x1a0f08, 0.8)
          .setStrokeStyle(3, 0xf4c95d, 0.7);
      const gem = runeIcon(
        this,
        px + (i ? 70 : -70),
        gemsY,
        76,
        RUNES[input.kind].item,
        input.kind,
        true,
        input.tier,
      ).setAlpha(has(i as 0 | 1) ? 1 : 0.45);
      const freeze = (this.registry.get('debug') as DebugParams | undefined)?.freeze ?? false;
      if (!freeze && has(i as 0 | 1))
        this.tweens.add({
          targets: gem,
          y: gemsY - 8,
          duration: 900 + i * 170,
          yoyo: true,
          repeat: -1,
          ease: 'Sine.inOut',
        });
      return gem;
    });
    if (used) this.showChanges(id, px, py + 1);
    this.add
      .text(
        px,
        used ? py + 27 : py + 14,
        used ? 'This uses up both blessings for good.' : this.lacking(id),
        {
          fontFamily: FONT_UI,
          fontSize: '17px',
          fontStyle: 'bold',
          color: used ? WARN_INK : SOFT_INK,
        },
      )
      .setOrigin(0.5);
    const button = new Button(this, px, py + 74, {
      width: 220,
      height: 62,
      radius: 22,
      label: used ? '🔥 Forge' : 'Need blessings',
      fontSize: 26,
      fill: used ? 0xc0601e : 0x9a7a52,
      onTap: () => {
        if (used && !this.busy) void this.strike(id, gems);
      },
    }).setAlpha(used ? 1 : 0.6);
    if (used) this.targets.forge = center(button);
  }

  /** Forges the recipe: the gems drop into the fire, it roars three times, the new one rises. */
  private async strike(id: RecipeId, gems: Phaser.GameObjects.Container[]): Promise<void> {
    this.busy = true;
    const debug = this.registry.get('debug') as DebugParams | undefined;
    const fast = debug?.fast ?? false;
    const before = new Set(ownedRunes(progress.save, RUNE_SOURCES).map((r) => r.id));
    progress.update((s) => forge(s, RUNE_SOURCES, id));
    const made = ownedRunes(progress.save, RUNE_SOURCES).find((r) => !before.has(r.id)) ?? null;
    this.made = made?.id ?? null;
    this.sync();
    const { x, y } = this.fire;
    gems.forEach((g) => this.tweens.killTweensOf(g));
    await tweenAsync(this, {
      targets: gems,
      x,
      y: y + 10,
      scale: 0.3,
      alpha: 0.2,
      duration: fast ? 50 : 500,
      ease: 'Quad.in',
    });
    gems.forEach((g) => g.destroy());
    for (let i = 0; i < 3; i++) {
      this.fire.flare();
      sfx.play('anvil');
      this.cameras.main.shake(90, 0.004);
      await wait(this, fast ? 30 : 380);
    }
    const r = RECIPES[id];
    const item = RUNES[r.output.kind].item;
    const glow = this.add
      .circle(x, y, 80, ITEMS[item].color, 0.45)
      .setBlendMode(Phaser.BlendModes.ADD);
    const gem = runeIcon(this, x, y, 104, item, r.output.kind, true, r.output.tier);
    sfx.play('ultimate');
    await tweenAsync(this, {
      targets: [gem, glow],
      y: y - 150,
      duration: fast ? 50 : 800,
      ease: 'Back.out',
    });
    await wait(this, fast ? 100 : 1400);
    this.redraw(id);
  }

  private sync(): void {
    const save = progress.save;
    const { width: W, height: H } = this.scale.gameSize;
    const known = knownRecipes(save, RUNE_SOURCES);
    updateTestState({
      ready: true,
      scene: 'forge',
      targets: this.targets,
      forge: {
        known,
        ready: known.filter((r) => !!forgeIngredients(save, RUNE_SOURCES, r)),
        selected: this.selected,
        made: this.made,
        preview: this.preview,
        burning: this.burning,
      },
      gameWidth: W,
      gameHeight: H,
    });
  }
}
