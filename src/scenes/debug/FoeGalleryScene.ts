import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import type { EncounterFoe } from '../../core/content/types';
import { ENCOUNTERS } from '../../content';
import { Backdrop } from '../backdrop/Backdrop';
import { Fighter } from '../battle/Fighter';
import { FONT_TITLE, FONT_UI } from '../util';
import { updateTestState } from '../../services/testHooks';

/**
 * Foe gallery (dev builds, `?scene=foes`): one passage per screen, with its foes lined up in
 * that passage's backdrop and named. Every foe loops its whole cycle: idle for 5 seconds, then
 * attack, hurt and death (2 seconds of idle between each), then stands up and starts again. Tap (or press →) for the next passage;
 * `&encounter=gen-005` starts on a given one and `&freeze=1` holds still for screenshots.
 */
/** How long each foe idles before it attacks, is hurt and dies. */
const IDLE_MS = 5000;
/** Idle time between the attack, the hurt and the death. */
const GAP_MS = 2000;
/** How long the stage stays empty after a foe dies, before it stands up again. */
const DEAD_MS = 1000;

export class FoeGalleryScene extends Phaser.Scene {
  private index = 0;
  private backdrop?: Backdrop;
  private shown: Phaser.GameObjects.GameObject[] = [];

  constructor() {
    super('foes');
  }

  create(): void {
    const debug = this.registry.get('debug') as DebugParams;
    const start = ENCOUNTERS.findIndex((e) => e.id === debug.encounter);
    this.index = start >= 0 ? start : 0;
    this.show();
    this.input.on('pointerdown', () => this.next());
    this.input.keyboard?.on('keydown-RIGHT', () => this.next());
    this.input.keyboard?.on('keydown-LEFT', () => this.next(-1));
    this.scale.on('resize', this.show, this);
    this.events.once('shutdown', () => this.scale.off('resize', this.show, this));
  }

  private next(step = 1): void {
    this.index = (this.index + step + ENCOUNTERS.length) % ENCOUNTERS.length;
    this.show();
  }

  /** Idle, attack, hurt, death, then again, until the foe is removed (next passage or resize). */
  private async cycle(foe: Fighter): Promise<void> {
    const wait = (ms: number) => new Promise<void>((r) => this.time.delayedCall(ms, r));
    while (foe.active) {
      await wait(IDLE_MS);
      if (!foe.active) return;
      await foe.foeAct('attack');
      await wait(GAP_MS);
      if (!foe.active) return;
      await foe.foeAct('hurt');
      await wait(GAP_MS);
      if (!foe.active) return;
      await foe.foeAct('death');
      if (!foe.active) return;
      foe.foeSprite?.setVisible(false); // nothing (puddle, smoke, shadow) is left behind
      await wait(DEAD_MS);
      if (!foe.active) return;
      foe.foeSprite?.setVisible(true);
      foe.foeRevive();
    }
  }

  private show(): void {
    const debug = this.registry.get('debug') as DebugParams;
    const encounter = ENCOUNTERS[this.index]!;
    const { width: W, height: H } = this.scale.gameSize;
    const groundY = H * 0.7;
    this.backdrop?.destroy();
    this.shown.forEach((o) => o.destroy());
    this.shown = [];
    this.backdrop = new Backdrop(this, encounter.setting, encounter.weather, debug.freeze);
    this.backdrop.layout(W, H, groundY);

    const label = (x: number, y: number, text: string, size: number, font = FONT_UI) =>
      this.add
        .text(x, y, text, {
          fontFamily: font,
          fontSize: `${size}px`,
          fontStyle: 'bold',
          color: '#fdf6e3',
          stroke: '#0b0816',
          strokeThickness: Math.max(4, size / 5),
        })
        .setOrigin(0.5, 0);
    this.shown.push(
      label(W / 2, 22, `${encounter.reference} · ${encounter.title}`, 34, FONT_TITLE),
    );
    // Foe names and wave captions sit on the ground, which is often bright grass or sand: a thick
    // dark outline and a drop shadow keep them readable on every backdrop.
    const foeLabel = (x: number, y: number, text: string, size: number) =>
      label(x, y, text, size)
        .setStroke('#0b0816', Math.max(6, Math.round(size * 0.35)))
        .setShadow(0, 2, '#0b0816', 4, true, true);

    // Left to right in wave order, leaving the right of the screen to the passage's landmark.
    const waves = encounter.waves as EncounterFoe[];
    const slots =
      waves.length === 3 ? [0.13, 0.35, 0.6] : waves.map((_, i) => (i + 1) / (waves.length + 1));
    const foeLabels: Phaser.GameObjects.Text[] = [];
    waves.forEach((spec, i) => {
      const x = W * slots[i]!;
      const foe = new Fighter(this, x, groundY, 'foe', spec.color, spec.size, spec.sprite);
      if (!debug.freeze) {
        foe.idle();
        void this.cycle(foe);
      }
      const name = foeLabel(x, groundY + 24, spec.name, 26);
      const wave = foeLabel(x, groundY + 58, `Wave ${i + 1}`, 18);
      foeLabels.push(name, wave);
      this.shown.push(foe, name, wave);
    });

    updateTestState({
      ready: true,
      scene: 'foes',
      battle: null,
      scripture: null,
      foeGallery: {
        encounter: encounter.id,
        foes: waves.map((w) => w.sprite ?? null),
        labels: foeLabels.map((t) => ({
          text: t.text,
          size: parseFloat(String(t.style.fontSize)),
          stroke: String(t.style.stroke),
          strokeThickness: t.style.strokeThickness,
          shadow: t.style.shadowFill || t.style.shadowStroke,
        })),
      },
    });
  }
}
