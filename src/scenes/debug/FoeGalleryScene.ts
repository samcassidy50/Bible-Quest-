import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import type { EncounterFoe } from '../../core/content/types';
import { ENCOUNTERS } from '../../content';
import { Backdrop } from '../backdrop/Backdrop';
import { Fighter } from '../battle/Fighter';
import { FONT_TITLE, FONT_UI } from '../util';
import { updateTestState } from '../../services/testHooks';
import { RIG_FOE_IDS, isDraftFoe, rigFoe } from '../../core/content/rigFoe';
import type { FoeVariant } from '../battle/FoeSprite';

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

  /** Bake-off mode: one screen per rig foe instead of one per passage. */
  private get pages(): number {
    const debug = this.registry.get('debug') as DebugParams;
    return debug.bakeoff ? RIG_FOE_IDS.length : ENCOUNTERS.length;
  }

  create(): void {
    const debug = this.registry.get('debug') as DebugParams;
    const start = debug.bakeoff
      ? RIG_FOE_IDS.findIndex((id) =>
          ENCOUNTERS.find((e) => e.id === debug.encounter)?.waves.some((w) => w.sprite === id),
        )
      : ENCOUNTERS.findIndex((e) => e.id === debug.encounter);
    this.index = start >= 0 ? start : 0;
    this.show();
    this.input.on('pointerdown', () => this.next());
    this.input.keyboard?.on('keydown-RIGHT', () => this.next());
    this.input.keyboard?.on('keydown-LEFT', () => this.next(-1));
    this.scale.on('resize', this.show, this);
    this.events.once('shutdown', () => this.scale.off('resize', this.show, this));
  }

  private next(step = 1): void {
    this.index = (this.index + step + this.pages) % this.pages;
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
    const rigId = debug.bakeoff ? RIG_FOE_IDS[this.index] : undefined;
    const encounter = rigId
      ? (ENCOUNTERS.find((e) => e.waves.some((w) => w.sprite === rigId)) ?? ENCOUNTERS[0]!)
      : ENCOUNTERS[this.index]!;
    const { width: W, height: H } = this.scale.gameSize;
    const groundY = H * 0.7;
    this.backdrop?.destroy();
    this.shown.forEach((o) => o.destroy());
    this.shown = [];
    this.backdrop = new Backdrop(this, encounter.setting, encounter.weather, debug.freeze);
    this.backdrop.layout(W, H, groundY);

    const label = (x: number, y: number, text: string, size: number, color = '#fdf6e3') =>
      this.add
        .text(x, y, text, {
          fontFamily: FONT_UI,
          fontSize: `${size}px`,
          fontStyle: 'bold',
          color,
          stroke: '#0b0816',
          strokeThickness: Math.max(4, size / 5),
        })
        .setOrigin(0.5, 0);
    const title = rigId
      ? `Bake-off · ${rigId} (${encounter.id})`
      : `${encounter.reference} · ${encounter.title}`;
    this.shown.push(label(W / 2, 22, title, 34).setFontFamily(FONT_TITLE));

    // Bake-off: the game's sheet, then each other finisher's sheet, side by side.
    const waves = encounter.waves as EncounterFoe[];
    const rig = rigFoe(rigId);
    const lineup: { spec: EncounterFoe; variant?: FoeVariant; caption: string }[] = rigId
      ? [
          { caption: `${rig!.finisher} (in game)` },
          ...rig!.variants.map((v) => ({ variant: v, caption: v })),
        ].map((l) => ({
          ...l,
          spec: { ...(waves.find((w) => w.sprite === rigId) ?? waves[0]!), sprite: rigId },
        }))
      : waves.map((spec, i) => ({ spec, caption: `Wave ${i + 1}` }));

    // Left to right, leaving the right of the screen to the passage's landmark.
    const slots =
      lineup.length === 3 ? [0.13, 0.35, 0.6] : lineup.map((_, i) => (i + 1) / (lineup.length + 1));
    const drafts: string[] = [];
    lineup.forEach(({ spec, variant, caption }, i) => {
      const x = W * slots[i]!;
      const foe = new Fighter(this, x, groundY, 'foe', spec.color, spec.size, spec.sprite, variant);
      if (!debug.freeze) {
        foe.idle();
        void this.cycle(foe);
      }
      this.shown.push(
        foe,
        label(x, groundY + 24, spec.name, 26),
        label(x, groundY + 58, caption, 18),
      );
      if (isDraftFoe(spec.sprite)) {
        drafts.push(spec.sprite!);
        this.shown.push(label(x, groundY + 82, 'DRAFT', 18, '#f4c95d'));
      }
    });

    updateTestState({
      ready: true,
      scene: 'foes',
      battle: null,
      scripture: null,
      foeGallery: {
        encounter: encounter.id,
        foes: rigId ? [] : waves.map((w) => w.sprite ?? null),
        drafts: [...new Set(drafts)],
        bakeoff: rigId ? lineup.map((l) => `${rigId}@${l.variant ?? rig!.finisher}`) : null,
      },
    });
  }
}
