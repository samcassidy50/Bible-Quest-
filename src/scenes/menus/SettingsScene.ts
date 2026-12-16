import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import {
  resetProgress,
  updateSettings,
  type ReadingSpeed,
  type Settings,
} from '../../core/progress/progress';
import { progress } from '../../services/progress';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import { TEST_HOOKS_ENABLED } from '../../config';
import { COLOR } from '../battle/actionInfo';
import { Backdrop } from '../backdrop/Backdrop';
import { Button } from '../ui/Button';
import { PIXEL_INK, pixelBox, UI } from '../ui/pixelUi';
import { FONT_TITLE, FONT_UI } from '../util';
import { center, menuFrame } from './menuFrame';
import { heroNameLine } from '../hero/heroName';

const SPEEDS: ReadingSpeed[] = ['slow', 'normal', 'fast'];

/** One checkbox: ticked when `on` is true; tapping it applies `next`. */
interface Toggle {
  key: string;
  label: string;
  hint: string;
  on: (s: Settings) => boolean;
  next: (s: Settings) => Partial<Settings>;
}

const flag = (key: keyof Settings & string, label: string, hint: string): Toggle => ({
  key,
  label,
  hint,
  on: (s) => s[key] === true,
  next: (s) => ({ [key]: !s[key] }) as Partial<Settings>,
});

const SOUND: Toggle[] = [
  flag('sound', 'Sound effects', 'Hits, chimes and fanfares'),
  flag('music', 'Music', 'Background music while you play'),
  flag('narration', 'Read verses aloud', 'The verse is still shown on screen'),
  flag('readQuestions', 'Read questions aloud', 'Reads the question and each answer you tap'),
];

const PLAY: Toggle[] = [
  flag('autoCollect', 'Auto-collect orbs', 'Orbs collect themselves (easier to play)'),
  flag('timer', 'Question timer', '20 seconds per question; running out counts as wrong'),
  flag('caveSlow', 'Cave Run: slow mode', 'No time limit on Cave Run questions'),
  ...(TEST_HOOKS_ENABLED
    ? [
        flag('quickTest', 'Quick test mode', 'Test builds: one hit defeats a foe; Skip readings'),
        flag('unlockAll', 'Unlock all passages', 'Test builds: every passage on the map is open'),
      ]
    : []),
];

/** Parchment frame width in design pixels (14 native pixels at the UI's 3x). */
const FRAME = 40;
const HINT_INK = '#7a5634';
const BOX = 36;

/**
 * Settings (docs/DESIGN.md §5): saved with the player's progress. Two parchment panels of
 * checkboxes over a painted backdrop; Reading speed is a three-way choice.
 */
export class SettingsScene extends Phaser.Scene {
  private confirmReset = false;
  private backdrop?: Backdrop;
  private frozen = false;

  constructor() {
    super('settings');
  }

  create(): void {
    const debug = this.registry.get('debug') as DebugParams | undefined;
    this.frozen = debug?.freeze ?? false;
    const { width: W, height: H } = this.scale.gameSize;
    this.backdrop = new Backdrop(this, 'fields', undefined, this.frozen);
    this.backdrop.layout(W, H, H * 0.9);
    this.events.once('shutdown', () => this.backdrop?.destroy());
    this.add.rectangle(0, 0, W, H, 0x120a06, 0.3).setOrigin(0).setDepth(-5);

    const from = (this.registry.get('settingsBack') as string | undefined) ?? 'map';
    const { insets, back } = menuFrame(this, 'Settings', from, undefined, false);
    const s = progress.save.settings;
    const targets: Record<string, { x: number; y: number }> = { back: center(back) };

    // Two panels share the space between the top buttons and the bottom row, so a short phone
    // screen never runs them into either.
    const gap = 28;
    const totalW = Math.min(W - insets.left - insets.right - 48, 1160);
    const panelW = (totalW - gap) / 2;
    const top = insets.top + 94;
    const bottom = H - insets.bottom - 50 - 28 - 14;
    const panelH = bottom - top;
    const rows = Math.max(SOUND.length + 1, PLAY.length);
    const headH = 46;
    const step = Math.min(86, (panelH - 2 * FRAME + 12 - headH) / rows);
    const leftX = (W - totalW) / 2;
    const rightX = leftX + panelW + gap;

    const panel = (x: number, title: string) => {
      pixelBox(this, UI.panel, x + panelW / 2, top + panelH / 2, panelW, panelH);
      const ty = top + FRAME - 8;
      this.add.text(x + FRAME, ty, title, {
        fontFamily: FONT_TITLE,
        fontSize: '28px',
        fontStyle: 'bold',
        color: PIXEL_INK,
      });
      this.add
        .rectangle(x + FRAME, ty + 38, panelW - 2 * FRAME, 3, 0x4a2c12, 0.35)
        .setOrigin(0, 0.5);
      return ty + headH;
    };

    const toggle = (x: number, y: number, t: Toggle) => {
      const checked = t.on(s);
      const cy = y + step / 2 - 4;
      const bx = x + FRAME + BOX / 2;
      this.drawCheckbox(bx, cy, checked);
      const textX = bx + BOX / 2 + 16;
      this.add
        .text(textX, cy - 2, t.label, {
          fontFamily: FONT_UI,
          fontSize: '22px',
          fontStyle: 'bold',
          color: PIXEL_INK,
        })
        .setOrigin(0, 1);
      this.add.text(textX, cy + 2, t.hint, {
        fontFamily: FONT_UI,
        fontSize: '15px',
        color: HINT_INK,
        wordWrap: { width: panelW - (textX - x) - FRAME },
      });
      // The whole row is the tap target, not just the small box.
      const hit = this.add
        .rectangle(x + panelW / 2, cy + 6, panelW - 2 * FRAME + 16, step - 4, 0x4a2c12, 0)
        .setInteractive({ useHandCursor: true });
      hit.on('pointerover', () => hit.setFillStyle(0x4a2c12, 0.08));
      hit.on('pointerout', () => hit.setFillStyle(0x4a2c12, 0));
      hit.on('pointerdown', () => {
        sfx.play('uiTap');
        progress.update((save) => updateSettings(save, t.next(save.settings)));
        this.scene.restart();
      });
      targets[`setting:${t.key}`] = center({ x: bx, y: cy });
    };

    // Left: sound and reading.
    let y = panel(leftX, 'Sound & reading');
    for (const t of SOUND) {
      toggle(leftX, y, t);
      y += step;
    }
    this.add
      .text(leftX + FRAME, y + 6, 'Reading speed', {
        fontFamily: FONT_UI,
        fontSize: '22px',
        fontStyle: 'bold',
        color: PIXEL_INK,
      })
      .setOrigin(0, 0);
    const segW = Math.min(120, (panelW - 2 * FRAME - 200 - 16) / 3);
    SPEEDS.forEach((speed, i) => {
      const chosen = s.readingSpeed === speed;
      const b = new Button(this, leftX + panelW - FRAME - (2 - i) * (segW + 8) - segW / 2, y + 20, {
        width: segW,
        height: 44,
        radius: 22,
        label: speed[0]!.toUpperCase() + speed.slice(1),
        fontSize: 18,
        fill: chosen ? COLOR.correct : 0x9a7a52,
        onTap: () => {
          progress.update((save) => updateSettings(save, { readingSpeed: speed }));
          this.scene.restart();
        },
      });
      targets[`speed:${speed}`] = center(b);
    });

    // Right: how the game plays.
    y = panel(rightX, 'Play');
    for (const t of PLAY) {
      toggle(rightX, y, t);
      y += step;
    }

    // Choose hero: opens the same screen new players see after the title.
    const hero = s.hero ?? 'boy';
    const heroBtn = new Button(this, W - insets.right - 24 - 120, insets.top + 50, {
      width: 240,
      height: 60,
      radius: 30,
      label: `Hero: ${hero === 'girl' ? 'Girl' : 'Boy'} ›`,
      fontSize: 22,
      fill: 0x8e6bd8,
      onTap: () => {
        this.registry.set('heroSelectNext', 'settings');
        this.scene.start('heroSelect');
      },
    });
    targets['hero'] = center(heroBtn);

    // Watch the guardian angel's intro again.
    const introBtn = new Button(this, heroBtn.x - 120 - 16 - 90, insets.top + 50, {
      width: 180,
      height: 60,
      radius: 30,
      label: '▶ Intro',
      fontSize: 22,
      fill: 0x8e6bd8,
      onTap: () => {
        this.registry.set('introNext', 'settings');
        this.scene.start('intro');
      },
    });
    targets['intro'] = center(introBtn);

    // Bottom row: the hero's name and Reset, side by side.
    const by = H - insets.bottom - 50;
    const nameBtn = new Button(this, W / 2 - 20 - 140, by, {
      width: 280,
      height: 56,
      radius: 28,
      label: heroNameLine(this, 'settings', 'settings'),
      fontSize: 21,
      fill: 0x8e6bd8,
      onTap: () => {
        this.registry.set('heroNameNext', 'settings');
        this.scene.start('heroName');
      },
    });
    targets['name'] = center(nameBtn);

    const reset = new Button(this, W / 2 + 20 + 140, by, {
      width: 280,
      height: 56,
      radius: 28,
      label: this.confirmReset ? 'Tap again to erase' : 'Reset progress',
      fontSize: 21,
      fill: this.confirmReset ? COLOR.wrong : 0x6b4a3a,
      onTap: () => {
        if (!this.confirmReset) {
          this.confirmReset = true;
          this.scene.restart();
          return;
        }
        this.confirmReset = false;
        progress.update(resetProgress);
        sfx.play('foeDefeat');
        this.scene.restart();
      },
    });
    targets['reset'] = center(reset);
    updateTestState({ ready: true, scene: 'settings', targets, gameWidth: W, gameHeight: H });
  }

  update(_t: number, delta: number): void {
    if (!this.frozen) this.backdrop?.scroll(delta * 0.15);
  }

  /** A chunky pixel-style checkbox: cream when off, green with a white tick when on. */
  private drawCheckbox(x: number, y: number, checked: boolean): void {
    const g = this.add.graphics();
    const h = BOX / 2;
    g.fillStyle(0x4a2c12, 0.25).fillRect(x - h + 3, y - h + 3, BOX, BOX);
    g.fillStyle(checked ? COLOR.correct : 0xfffaf0, 1).fillRect(x - h, y - h, BOX, BOX);
    g.lineStyle(4, checked ? 0x1e6b3a : 0x4a2c12, 1).strokeRect(x - h, y - h, BOX, BOX);
    if (checked) {
      g.lineStyle(6, 0xffffff, 1);
      g.beginPath();
      g.moveTo(x - 10, y + 1);
      g.lineTo(x - 3, y + 8);
      g.lineTo(x + 11, y - 8);
      g.strokePath();
    }
  }
}
