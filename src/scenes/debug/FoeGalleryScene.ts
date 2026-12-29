import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import type { EncounterFoe } from '../../core/content/types';
import { ENCOUNTERS } from '../../content';
import { Backdrop } from '../backdrop/Backdrop';
import { fetchSceneArt } from '../backdrop/sceneArt';
import { Fighter } from '../battle/Fighter';
import { FONT_TITLE, FONT_UI } from '../util';
import { updateTestState, type TestState } from '../../services/testHooks';
import { RIG_FOE_IDS, isDraftFoe, rigFoe } from '../../core/content/rigFoe';
import { loadHeavySheets, type FoeVariant } from '../battle/FoeSprite';
import { FOE_SPRITES } from '../../core/content/schema';
import { Button } from '../ui/Button';
import { COLOR } from '../battle/actionInfo';
import { readSafeAreaInsets, toGameInsets } from '../../services/safeArea';

/**
 * Foe gallery (dev builds, `?scene=foes`): one passage per screen, with its foes lined up in
 * that passage's backdrop and named. Every foe loops its whole cycle: idle for 5 seconds, then
 * attack, hurt and death (2 seconds of idle between each), then stands up and starts again. Tap (or press →) for the next passage;
 * `&encounter=gen-005` starts on a given one and `&freeze=1` holds still for screenshots.
 * The buttons along the bottom (or keys 1–7) swap the loop for one animation on repeat: idle,
 * move (walking up to the hero and back), attack, heavy (charging, then the heavy attack; foes
 * without their own art for it tremble and attack), hurt or death. The choice stays across passages.
 */
export const GALLERY_MODES = ['loop', 'idle', 'move', 'attack', 'hurt', 'death', 'heavy'] as const;
export type GalleryMode = (typeof GALLERY_MODES)[number];

/** How long each foe idles before it attacks, is hurt and dies. */
const IDLE_MS = 5000;
/** Idle time between the attack, the hurt and the death. */
const GAP_MS = 2000;
/** How long the stage stays empty after a foe dies, before it stands up again. */
const DEAD_MS = 1000;
/** Pause between repeats when one animation is picked. */
const REPEAT_MS = 800;
/** How far a foe walks toward the hero in move mode, in game pixels. */
const WALK_PX = 90;
/** How far a charging foe runs at the hero here, in game pixels. */
const CHARGE_PX = 260;

export class FoeGalleryScene extends Phaser.Scene {
  private index = 0;
  private backdrop?: Backdrop;
  private shown: Phaser.GameObjects.GameObject[] = [];
  private mode: GalleryMode = 'loop';
  /** Test state for the page on screen, and the last animation each foe played. */
  private gallery: NonNullable<TestState['foeGallery']> | null = null;

  constructor() {
    super('foes');
  }

  /** Bake-off mode: one screen per rig foe instead of one per passage. */
  private get pages(): number {
    const debug = this.registry.get('debug') as DebugParams;
    return debug.bakeoff ? RIG_FOE_IDS.length : ENCOUNTERS.length;
  }

  preload(): void {
    loadHeavySheets(this, FOE_SPRITES); // every passage is a page here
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
    // A tap on empty screen turns the page; a tap on a mode button only picks the mode.
    this.input.on(
      'pointerdown',
      (_p: Phaser.Input.Pointer, over: Phaser.GameObjects.GameObject[]) => {
        if (over.length === 0) this.next();
      },
    );
    this.input.keyboard?.on('keydown', (e: KeyboardEvent) => {
      const mode = GALLERY_MODES[Number(e.key) - 1];
      if (mode) this.setMode(mode);
    });
    this.input.keyboard?.on('keydown-RIGHT', () => this.next());
    this.input.keyboard?.on('keydown-LEFT', () => this.next(-1));
    this.scale.on('resize', this.show, this);
    this.events.once('shutdown', () => this.scale.off('resize', this.show, this));
  }

  private setMode(mode: GalleryMode): void {
    this.mode = mode;
    this.show();
  }

  private played(i: number, anim: string): void {
    if (!this.gallery) return;
    this.gallery.playing[i] = anim;
    updateTestState({ foeGallery: { ...this.gallery, playing: [...this.gallery.playing] } });
  }

  /** Runs the picked mode on one foe until it is removed (next passage, new mode or resize). */
  private async perform(foe: Fighter, i: number): Promise<void> {
    const wait = (ms: number) => new Promise<void>((r) => this.time.delayedCall(ms, r));
    const mode = this.mode;
    if (mode === 'loop') return this.cycle(foe, i);
    if (mode === 'idle') {
      foe.idle();
      this.played(i, 'idle');
      return;
    }
    if (mode === 'move') {
      // Walk up to the hero (to the left) and back to its spot, over and over.
      const home = foe.x;
      const walk = (x: number, dir: 1 | -1) =>
        new Promise<void>((r) => {
          foe.foeMove(dir);
          this.played(i, 'move');
          this.tweens.add({ targets: foe, x, duration: 1100, onComplete: () => r() });
        });
      while (foe.active) {
        await walk(home - WALK_PX, -1);
        if (!foe.active) return;
        await walk(home, 1);
        if (!foe.active) return;
        foe.foeStop();
        await wait(REPEAT_MS);
      }
      return;
    }
    while (foe.active) {
      this.played(i, mode);
      await (mode === 'attack'
        ? this.attack(foe)
        : mode === 'heavy'
          ? this.heavy(foe)
          : foe.foeAct(mode));
      if (!foe.active) return;
      if (mode === 'death') {
        foe.foeSprite?.setVisible(false);
        await wait(DEAD_MS);
        if (!foe.active) return;
        foe.foeSprite?.setVisible(true);
        foe.foeRevive();
      }
      await wait(REPEAT_MS);
    }
  }

  /** One attack; a charging foe runs toward the hero and walks back, as in a fight. */
  private async attack(foe: Fighter): Promise<void> {
    if (!foe.foeSprite?.charges) return foe.foeAct('attack');
    const home = foe.x;
    await foe.foeCharge(Math.max(Math.min(home, 120), home - CHARGE_PX), () => {});
    if (!foe.active) return;
    foe.foeMove(1);
    await new Promise<void>((r) =>
      this.tweens.add({ targets: foe, x: home, duration: 600, onComplete: () => r() }),
    );
    if (foe.active) foe.foeStop();
  }

  /** A charging turn, a hit while it is charged, then the heavy attack at where a hero stands. */
  private async heavy(foe: Fighter): Promise<void> {
    await foe.foePowerUp();
    await new Promise<void>((r) => this.time.delayedCall(GAP_MS, r));
    if (!foe.active) return;
    if (foe.foeSprite?.hasHeavy) {
      await foe.foeAct('hurt');
      await new Promise<void>((r) => this.time.delayedCall(GAP_MS / 2, r));
      if (!foe.active) return;
      await foe.foeHeavy({ x: Math.max(70, foe.x - CHARGE_PX), y: foe.y - 90 }, () =>
        foe.setCharged(false),
      );
    } else {
      foe.setCharged(false);
      await this.attack(foe);
    }
  }

  private next(step = 1): void {
    this.index = (this.index + step + this.pages) % this.pages;
    this.show();
  }

  /** Idle, attack, hurt, death, then again, until the foe is removed (next passage or resize). */
  private async cycle(foe: Fighter, i: number): Promise<void> {
    const wait = (ms: number) => new Promise<void>((r) => this.time.delayedCall(ms, r));
    while (foe.active) {
      this.played(i, 'idle');
      await wait(IDLE_MS);
      if (!foe.active) return;
      this.played(i, 'attack');
      await this.attack(foe);
      await wait(GAP_MS);
      if (!foe.active) return;
      this.played(i, 'hurt');
      await foe.foeAct('hurt');
      await wait(GAP_MS);
      if (!foe.active) return;
      this.played(i, 'death');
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
    const drawBackdrop = () => {
      const { id, setting, weather } = encounter;
      this.backdrop = new Backdrop(this, setting, weather, debug.freeze, id);
      this.backdrop.layout(W, H, groundY);
      return this.backdrop;
    };
    const first = drawBackdrop();
    fetchSceneArt(this, encounter.id, () => {
      if (this.backdrop !== first) return; // the page has turned
      first.destroy();
      drawBackdrop();
    });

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
    const foes: Fighter[] = [];
    lineup.forEach(({ spec, variant, caption }, i) => {
      const x = W * slots[i]!;
      const foe = new Fighter(this, x, groundY, 'foe', spec.color, spec.size, spec.sprite, variant);
      foes.push(foe);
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

    // Mode buttons along the bottom (not in freeze, so screenshots stay clean).
    const buttons: NonNullable<TestState['foeGallery']>['buttons'] = [];
    if (!debug.freeze) {
      const insets = toGameInsets(readSafeAreaInsets(), W, this.scale.displaySize.width);
      const bw = Math.min(140, (W - insets.left - insets.right - 40) / GALLERY_MODES.length - 10);
      const y = H - insets.bottom - 40;
      GALLERY_MODES.forEach((mode, i) => {
        const x = W / 2 + (i - (GALLERY_MODES.length - 1) / 2) * (bw + 10);
        const b = new Button(this, x, y, {
          width: bw,
          height: 48,
          radius: 24,
          label: `${mode[0]!.toUpperCase()}${mode.slice(1)}`,
          fontSize: 20,
          fill: mode === this.mode ? COLOR.correct : 0x6b5a8a,
          onTap: () => this.setMode(mode),
        });
        this.shown.push(b);
        buttons.push({ mode, x: x / W, y: y / H });
      });
    }

    this.gallery = {
      encounter: encounter.id,
      foes: rigId ? [] : waves.map((w) => w.sprite ?? null),
      drafts: [...new Set(drafts)],
      bakeoff: rigId ? lineup.map((l) => `${rigId}@${l.variant ?? rig!.finisher}`) : null,
      mode: this.mode,
      playing: foes.map(() => null),
      buttons,
    };
    updateTestState({
      ready: true,
      scene: 'foes',
      battle: null,
      scripture: null,
      foeGallery: this.gallery,
    });
    if (!debug.freeze) {
      foes.forEach((foe, i) => {
        foe.idle();
        void this.perform(foe, i);
      });
    }
  }
}
