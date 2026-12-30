import Phaser from 'phaser';
import { RUNE_SOURCES } from '../../content';
import { characterSheet, type StatLine } from '../../core/progress/characterSheet';
import { RUNES } from '../../core/battle/runes';
import type { SpecialId } from '../../core/battle/types';
import { runeIcon } from '../runeIcon';
import { progress } from '../../services/progress';
import { readSafeAreaInsets, toGameInsets } from '../../services/safeArea';
import { recordNameShown, updateTestState } from '../../services/testHooks';
import { savedHeroName } from '../hero/heroName';
import { ACTION_INFO } from '../battle/actionInfo';
import { glowTexture } from '../fx/light';
import { HERO_SCALE, HeroSprite, currentHero } from '../hero/HeroSprite';
import { iconSprite, type IconId } from '../icons';
import { Button } from '../ui/Button';
import { drawGoldBar, drawGlossyFill, drawGoldRing } from '../ui/goldFrame';
import { PIXEL_INK } from '../ui/pixelUi';
import { FONT_UI } from '../util';
import type { DebugParams } from '../../core/debugParams';
import { center, menuFrame } from './menuFrame';
import { loadScreenArt, screenPicture } from './screenArt';

const SOFT_INK = '#6b4a2c';
/** Middle of the round step the hero stands on, in the painting's pixels. */
const STEP = { x: 330, y: 646 };
/** The hero's gear, down each side of them. */
const GEAR: (SpecialId | 'ultimate')[][] = [
  ['sword', 'shield', 'sling'],
  ['breastplate', 'sandals', 'ultimate'],
];
const SLOT_R = 40;

const STAT_LOOK: Record<StatLine['id'], { icon: IconId; bar: [number, number, number] }> = {
  health: { icon: 'move-drain', bar: [0x9c2f22, 0xe2574a, 0xf07a6c] },
  attack: { icon: 'attack', bar: [0xa8540f, 0xf0922e, 0xffb45c] },
  defence: { icon: 'shield', bar: [0, 0, 0] },
  healing: { icon: 'breastplate', bar: [0x1f7a3e, 0x3fb765, 0x6fd48c] },
  energy: { icon: 'energy', bar: [0, 0, 0] },
  ultimate: { icon: 'ultimate', bar: [0, 0, 0] },
};

type Targets = Record<string, { x: number; y: number }>;

/**
 * Character sheet: the chosen hero standing in a painted armory between the pieces of armor they
 * have earned (dark until then), and their battle stats, a tile each
 * (core/progress/characterSheet.ts, the same numbers a fight uses).
 */
export class CharacterScene extends Phaser.Scene {
  constructor() {
    super('character');
  }

  preload(): void {
    loadScreenArt(this, 'character');
  }

  create(): void {
    const debug = this.registry.get('debug') as DebugParams;
    // The heading is the hero's name once they have one.
    const heading = savedHeroName(this) ?? 'Your Hero';
    recordNameShown('character', heading);
    const { width: W, height: H } = this.scale.gameSize;
    let step = { x: 0, y: 0 };
    const { insets, back } = menuFrame(this, heading, 'map', undefined, () => {
      // The hero's side takes the left two fifths, clear of the notch.
      const x = insetLeft(this) + (W * 0.42) / 2;
      step = screenPicture(this, 'character', { px: STEP.x, x }).at(STEP.x, STEP.y);
    });
    const sheet = characterSheet(progress.save, RUNE_SOURCES);
    const targets: Targets = { back: center(back) };
    const top = insets.top + 100;
    const bottom = H - insets.bottom - 20;

    // ── The hero between their gear ─────────────────────────────────────
    const footY = Math.min(step.y, bottom - 104);
    if (!debug.freeze) this.breathingLight(step.x, footY - 150);
    this.add.ellipse(step.x, footY, 210, 30, 0x2a1608, 0.35);
    const hero = new HeroSprite(this, step.x, footY).setScale(HERO_SCALE * 1.75);
    hero.frozen = debug.freeze;
    hero.loop('idle');

    const pieces = [...sheet.armor, ...(sheet.ultimate ? (['ultimate'] as const) : [])];
    const slotStep = (footY - top - 10) / 3;
    GEAR.forEach((ids, side) =>
      ids.forEach((id, i) =>
        this.gearSlot(
          id,
          step.x + (side ? 1 : -1) * 188,
          top + SLOT_R + 6 + i * slotStep,
          pieces.includes(id),
        ),
      ),
    );

    // Stars and passages, then the two buttons, under the step.
    this.add
      .text(step.x, bottom - 76, `★ ${sheet.stars} stars  ·  ${sheet.passagesDone} passages`, {
        fontFamily: FONT_UI,
        fontSize: '20px',
        fontStyle: 'bold',
        color: '#ffe08a',
        stroke: '#2a1608',
        strokeThickness: 5,
      })
      .setOrigin(0.5);
    const button = (label: string, side: number, next: string, scene: string) =>
      center(
        new Button(this, step.x + side * 92, bottom - 28, {
          width: 174,
          height: 56,
          label,
          fontSize: 20,
          fill: 0x8e6bd8,
          onTap: () => {
            this.registry.set(next, 'character');
            this.scene.start(scene);
          },
        }),
      );
    targets['change-hero'] = button('Change hero', -1, 'heroSelectNext', 'heroSelect');
    targets['change-name'] = button('Change name', 1, 'heroNameNext', 'heroName');

    // ── The stats: two columns of tiles ─────────────────────────────────
    const gap = 14;
    const left = Math.max(step.x + 188 + SLOT_R + 24, W * 0.44);
    const right = W - insets.right - 24;
    const w = (right - left - gap) / 2;
    const h = (bottom - top - gap * 2) / 3;
    sheet.stats.forEach((stat, i) =>
      this.statTile(stat, left + (i % 2) * (w + gap), top + Math.floor(i / 2) * (h + gap), w, h),
    );

    updateTestState({
      ready: true,
      scene: 'character',
      targets,
      gameWidth: W,
      gameHeight: H,
      character: {
        hero: currentHero(this),
        stats: sheet.stats.map((s) => ({ id: s.id, value: s.value })),
        armor: pieces,
      },
    });
  }

  /** Morning light swelling and fading behind the hero. */
  private breathingLight(x: number, y: number): void {
    const light = this.add
      .image(x, y, glowTexture(this.textures))
      .setDisplaySize(460, 460)
      .setTint(0xffd98a)
      .setAlpha(0.25)
      .setBlendMode(Phaser.BlendModes.ADD);
    this.tweens.add({
      targets: light,
      alpha: 0.5,
      duration: 2400,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
  }

  /** One piece of gear in a gold ring with its name; a dark shape until it is earned. */
  private gearSlot(id: SpecialId | 'ultimate', x: number, y: number, owned: boolean): void {
    const ring = this.add.graphics({ x, y });
    drawGoldRing(ring, SLOT_R, owned ? 0x3a3166 : 0x2a2230);
    const icon = iconSprite(this, id, 54).setPosition(x, y);
    if (!owned) {
      ring.setAlpha(0.75);
      icon.setTintFill(0x000000).setAlpha(0.45);
    }
    this.add
      .text(x, y + SLOT_R + 5, owned ? ACTION_INFO[id].short : '???', {
        fontFamily: FONT_UI,
        fontSize: '16px',
        fontStyle: 'bold',
        color: owned ? '#fff1c4' : '#d8c8ac',
        stroke: '#2a1608',
        strokeThickness: 5,
      })
      .setOrigin(0.5, 0);
  }

  /** A stat: its picture, name and number, a bar where it can grow, and what it means. */
  private statTile(stat: StatLine, x: number, y: number, w: number, h: number): void {
    const look = STAT_LOOK[stat.id];
    const g = this.add.graphics();
    g.fillStyle(0x000000, 0.35).fillRoundedRect(x + 2, y + 5, w, h, 18);
    g.fillStyle(0x8a5a1c).fillRoundedRect(x, y, w, h, 18);
    g.fillStyle(0xe8b34a).fillRoundedRect(x + 2, y + 2, w - 4, h - 4, 16);
    g.fillStyle(0xf8ebca).fillRoundedRect(x + 5, y + 5, w - 10, h - 10, 13);
    g.fillStyle(0xffffff, 0.35).fillRoundedRect(x + 9, y + 8, w - 18, 20, 9);

    const pad = 18;
    iconSprite(this, look.icon, 46).setPosition(x + pad + 22, y + 36);
    const label = this.add
      .text(x + pad + 54, y + 36, stat.label, {
        fontFamily: FONT_UI,
        fontSize: '23px',
        fontStyle: 'bold',
        color: PIXEL_INK,
      })
      .setOrigin(0, 0.5);
    const value = this.add
      .text(x + w - pad, y + 36, stat.value, {
        fontFamily: FONT_UI,
        fontSize: '27px',
        fontStyle: 'bold',
        color: '#9a5200',
      })
      .setOrigin(1, 0.5);
    // The set blessings that change this stat, in their item's colour.
    const room = value.x - value.width - (label.x + label.width);
    const size = Math.min(26, (room - 12) / Math.max(1, stat.runes.length));
    stat.runes.forEach((kind, n) =>
      runeIcon(
        this,
        label.x + label.width + 6 + size * (n + 0.5),
        y + 36,
        size - 2,
        RUNES[kind].item,
        kind,
      ),
    );

    let textY = y + 66;
    if (stat.fill !== null) {
      const bar = { x: x + pad + 6, y: y + 70, w: w - 2 * pad - 12, h: 12 };
      drawGoldBar(g, bar.x, bar.y, bar.w, bar.h, 4, 5);
      const [base, main, stripe] = look.bar;
      drawGlossyFill(g, bar.x, bar.y, bar.w * stat.fill, bar.h, { base, main, stripe }, 5, 20);
      textY = y + 94;
    }
    const detail = this.add.text(x + pad, textY, stat.detail, {
      fontFamily: FONT_UI,
      fontSize: '20px',
      color: SOFT_INK,
      wordWrap: { width: w - 2 * pad, useAdvancedWrap: true },
    });
    // Long explanations shrink to stay in the tile.
    for (let px = 19; detail.height > y + h - 10 - textY && px >= 12; px--) detail.setFontSize(px);
  }
}

/** Left safe inset in game pixels (needed before menuFrame returns it). */
function insetLeft(scene: Phaser.Scene): number {
  return toGameInsets(readSafeAreaInsets(), scene.scale.width, scene.scale.displaySize.width).left;
}
