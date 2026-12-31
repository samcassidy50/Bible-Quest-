import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import { cleanHeroName, HERO_NAME_MAX, keepNameChars } from '../../core/progress/heroName';
import { updateSettings } from '../../core/progress/progress';
import { progress } from '../../services/progress';
import { readSafeAreaInsets, toGameInsets } from '../../services/safeArea';
import { sfx } from '../../services/sfx';
import { updateTestState } from '../../services/testHooks';
import type { Backdrop } from '../backdrop/Backdrop';
import { currentHero, HERO_SCALE, HeroSprite } from '../hero/HeroSprite';
import { Button } from '../ui/Button';
import { BACK_FILL, loadMenuScene, menuSceneBackdrop } from './menuFrame';
import { PANEL_INK, panelBox } from '../ui/pixelUi';
import { FONT_TITLE, FONT_UI } from '../util';

/**
 * "What is your name?": the player names their hero (docs/hero-name-plan.md). New players see it
 * right after Choose your hero and before the guardian angel's intro; Settings and the Character
 * screen open it again. The field is a real HTML <input> over the canvas so phones show their
 * keyboard; it sits in the top half because in landscape the keyboard covers the bottom half.
 *
 * Registry `heroNameNext` names the scene to go to afterwards (default: the map). Until the intro
 * has been seen the player goes on through it, and may Skip (the hero is then "Pilgrim").
 */
export class HeroNameScene extends Phaser.Scene {
  private backdrop?: Backdrop;
  private frozen = false;
  private done = false;

  constructor() {
    super('heroName');
  }

  preload(): void {
    loadMenuScene(this, 'garden');
  }

  create(): void {
    const debug = this.registry.get('debug') as DebugParams;
    this.frozen = debug.freeze;
    this.done = false;
    const next = (this.registry.get('heroNameNext') as string | undefined) ?? 'map';
    const firstRun = !progress.save.introSeen;
    const { width: W, height: H } = this.scale.gameSize;
    const insets = toGameInsets(readSafeAreaInsets(), W, this.scale.displaySize.width);

    this.backdrop = menuSceneBackdrop(this, 'garden', this.frozen);
    this.backdrop.layout(W, H, H * 0.82);
    this.add.rectangle(0, 0, W, H, 0x05030d, 0.35).setOrigin(0).setDepth(-5);

    this.add
      .text(W / 2, insets.top + 56, 'What is your name?', {
        fontFamily: FONT_TITLE,
        fontSize: '52px',
        fontStyle: 'bold',
        color: '#ffd76a',
        stroke: '#3a1d08',
        strokeThickness: 10,
      })
      .setOrigin(0.5);

    // ── Name field and Start, side by side in the top half ──
    const rowY = insets.top + 156;
    const fieldW = 440;
    const fieldH = 78;
    const startW = 190;
    const gap = 24;
    const fieldX = W / 2 - (startW + gap) / 2;
    const startX = fieldX + fieldW / 2 + gap + startW / 2;
    panelBox(this, fieldX, rowY, fieldW + 20, fieldH + 16);

    const input = document.createElement('input');
    Object.assign(input, {
      type: 'text',
      maxLength: HERO_NAME_MAX,
      placeholder: 'Your name',
      autocomplete: 'off',
      spellcheck: false,
      enterKeyHint: 'done',
    });
    input.setAttribute('autocapitalize', 'words');
    input.setAttribute('autocorrect', 'off');
    input.setAttribute('aria-label', 'Your hero’s name');
    input.value = debug.name ?? progress.save.settings.heroName ?? '';
    Object.assign(input.style, {
      width: `${fieldW - 24}px`,
      height: `${fieldH - 14}px`,
      boxSizing: 'border-box',
      border: 'none',
      outline: 'none',
      background: 'transparent',
      color: PANEL_INK,
      fontFamily: FONT_UI,
      fontSize: '40px',
      fontWeight: 'bold',
      textAlign: 'center',
      caretColor: PANEL_INK,
      userSelect: 'text',
      webkitUserSelect: 'text',
      touchAction: 'manipulation',
    });
    this.add.dom(fieldX, rowY, input);

    // ── The hero, with the name on a plate under it ──
    const cardW = 300;
    const cardH = Math.min(380, H - (rowY + fieldH / 2) - insets.bottom - 40);
    const cy = rowY + fieldH / 2 + 24 + cardH / 2;
    panelBox(this, W / 2, cy, cardW, cardH);
    const hero = new HeroSprite(this, W / 2, cy + cardH / 2 - 92, currentHero(this)).setScale(
      HERO_SCALE * 1.1,
    );
    hero.frozen = this.frozen;
    hero.loop('idle');
    const plate = this.add
      .text(W / 2, cy + cardH / 2 - 44, '', {
        fontFamily: FONT_TITLE,
        fontSize: '32px',
        fontStyle: 'bold',
        color: '#6b4a22',
      })
      .setOrigin(0.5);

    const targets: Record<string, { x: number; y: number }> = {
      input: { x: Math.round(fieldX), y: Math.round(rowY) },
    };

    const start = new Button(this, startX, rowY, {
      width: startW,
      height: fieldH,
      radius: fieldH / 2,
      label: 'Start ›',
      fontSize: 30,
      fill: 0x2e7d32,
      onTap: () => void this.finish(cleanHeroName(input.value), hero, next),
    });
    targets['start'] = { x: Math.round(start.x), y: Math.round(start.y) };

    const refresh = (e?: Event): void => {
      // Digits and symbols never show in the field (the name plate shows the cleaned name).
      // Not mid-composition, so keyboards that build letters from parts keep working.
      const composing = e instanceof InputEvent && e.isComposing;
      const kept = keepNameChars(input.value);
      if (!composing && kept !== input.value) input.value = kept;
      const name = cleanHeroName(input.value);
      plate.setText(name ?? '');
      start.setEnabled(name !== null);
      updateTestState({ heroName: { value: name ?? '', valid: name !== null } });
    };
    input.addEventListener('input', refresh);
    input.addEventListener('keydown', (e) => {
      if (e.key !== 'Enter') return;
      e.preventDefault();
      const name = cleanHeroName(input.value);
      if (name) void this.finish(name, hero, next);
    });
    refresh();

    if (firstRun) {
      // A child who can't type yet is never stuck: Skip keeps the hero "Pilgrim".
      const skip = new Button(this, W - insets.right - 24 - 65, insets.top + 50, {
        width: 130,
        height: 60,
        radius: 30,
        label: 'Skip ›',
        fontSize: 22,
        fill: 0x2a2350,
        onTap: () => void this.finish(null, hero, next),
      });
      targets['skip'] = { x: Math.round(skip.x), y: Math.round(skip.y) };
    } else {
      const back = new Button(this, insets.left + 24 + 65, insets.top + 50, {
        width: 130,
        height: 60,
        radius: 30,
        label: '‹ Back',
        fontSize: 22,
        fill: BACK_FILL,
        onTap: () => this.scene.start(next),
      });
      targets['back'] = { x: Math.round(back.x), y: Math.round(back.y) };
    }

    this.events.once('shutdown', () => {
      input.blur();
      this.backdrop?.destroy();
      updateTestState({ heroName: null });
    });
    updateTestState({ ready: true, scene: 'heroName', targets, gameWidth: W, gameHeight: H });

    if (debug.autoAnswer)
      this.time.delayedCall(300, () => void this.finish(cleanHeroName(input.value), hero, next));
  }

  update(_t: number, delta: number): void {
    if (!this.frozen) this.backdrop?.scroll(delta * 0.3);
  }

  /** Saves the name (null = skipped: keep any earlier name), then on to the intro or `next`. */
  private async finish(name: string | null, hero: HeroSprite, next: string): Promise<void> {
    if (this.done) return;
    this.done = true;
    (document.activeElement as HTMLElement | null)?.blur();
    if (name !== null) progress.update((s) => updateSettings(s, { heroName: name }));
    updateTestState({ save: progress.save });
    sfx.play('start');
    await hero.act('victory');
    this.cameras.main.fadeOut(200, 27, 21, 48);
    this.cameras.main.once('camerafadeoutcomplete', () => {
      // A new player meets their guardian angel before the journey starts.
      if (!progress.save.introSeen) {
        this.registry.set('introNext', next);
        this.scene.start('intro');
      } else this.scene.start(next);
    });
  }
}
