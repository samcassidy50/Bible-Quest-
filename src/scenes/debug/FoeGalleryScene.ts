import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import type { Encounter, EncounterFoe } from '../../core/content/types';
import { ENCOUNTERS } from '../../content';
import { Backdrop } from '../backdrop/Backdrop';
import { fetchSceneArt } from '../backdrop/sceneArt';
import { Fighter } from '../battle/Fighter';
import { FONT_TITLE, FONT_UI } from '../util';
import { updateTestState, type TestState } from '../../services/testHooks';
import { isDraftFoe } from '../../core/content/foeArt';
import { loadHeavySheets } from '../battle/FoeSprite';
import { GUIDE_FOES, GUIDE_NAMES, loadGuideFoe } from './guideFoes';
import { FOE_SPRITES, type FoeSpriteId } from '../../core/content/schema';
import { Button } from '../ui/Button';
import { COLOR } from '../battle/actionInfo';
import { readSafeAreaInsets, toGameInsets } from '../../services/safeArea';

/**
 * Foe gallery (dev builds, `?scene=foes`): one passage per screen, with its foes lined up in
 * that passage's backdrop and named. Every foe loops its whole cycle: idle for 5 seconds, then
 * attack, hurt and death (2 seconds of idle between each), then stands up and starts again. Tap (or press →) for the next passage;
 * `&encounter=gen-005` starts on a given one and `&freeze=1` holds still for screenshots.
 * `&guide=all` (or a foe's name to start at) shows the foes that so far have only a pixel guide.
 * The buttons along the bottom (or keys 1–9) swap the loop for one animation on repeat: idle,
 * move (walking up to the hero and back), attack, heavy (charging, then the heavy attack; foes
 * without their own art for it tremble and attack), hurt, death, guard (its guard up against a blow) or
 * trick (its second attack); a foe without a guard or trick idles. The choice stays across passages.
 */
export const GALLERY_MODES = [
  'loop',
  'idle',
  'move',
  'attack',
  'hurt',
  'death',
  'heavy',
  'guard',
  'trick',
] as const;
export type GalleryMode = (typeof GALLERY_MODES)[number];

/** One screen of foes, in the backdrop of a passage. */
interface Page {
  id: string;
  title: string;
  backdrop: Encounter;
  foes: Pick<EncounterFoe, 'name' | 'color' | 'size' | 'sprite'>[];
  /** What to write under each foe. */
  note: (i: number) => string;
}
const GUIDES_PER_PAGE = 3;
/** How long the gallery's guard stays up before the blow lands on it. */
const GUARD_MS = 900;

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
  private pages: Page[] = [];
  private backdrop?: Backdrop;
  private shown: Phaser.GameObjects.GameObject[] = [];
  private mode: GalleryMode = 'loop';
  /** Test state for the page on screen, and the last animation each foe played. */
  private gallery: NonNullable<TestState['foeGallery']> | null = null;

  constructor() {
    super('foes');
  }

  preload(): void {
    const { guide } = this.registry.get('debug') as DebugParams;
    if (guide === undefined) {
      this.pages = ENCOUNTERS.map((e) => ({
        id: e.id,
        title: `${e.reference} · ${e.title}`,
        backdrop: e,
        foes: e.waves as EncounterFoe[],
        note: (i) => `Wave ${i + 1}`,
      }));
      loadHeavySheets(this, FOE_SPRITES); // every passage is a page here
      return;
    }
    const sprites = GUIDE_NAMES.map((name) => loadGuideFoe(this, name));
    loadHeavySheets(this, sprites);
    this.pages = this.guidePages(sprites);
  }

  create(): void {
    const debug = this.registry.get('debug') as DebugParams;
    const start =
      debug.guide === undefined
        ? this.pages.findIndex((p) => p.id === debug.encounter)
        : Math.floor(GUIDE_NAMES.indexOf(debug.guide) / GUIDES_PER_PAGE);
    this.index = Math.max(0, start);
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

  /** Pages of the foes that so far have only a pixel guide, in the backdrop of one passage. */
  private guidePages(sprites: (FoeSpriteId | undefined)[]): Page[] {
    const { encounter } = this.registry.get('debug') as DebugParams;
    const backdrop = ENCOUNTERS.find((e) => e.id === encounter) ?? ENCOUNTERS[0]!;
    const count = Math.ceil(GUIDE_NAMES.length / GUIDES_PER_PAGE);
    return Array.from({ length: count }, (_, n) => {
      const first = n * GUIDES_PER_PAGE;
      const names = GUIDE_NAMES.slice(first, first + GUIDES_PER_PAGE);
      return {
        id: `guides-${n + 1}`,
        title: `Pixel guides ${n + 1} of ${count}`,
        backdrop,
        foes: names.map((name, i) => ({
          name: name.replace(/(^|-)([a-z])/g, (_m, dash, c) => (dash && ' ') + c.toUpperCase()),
          color: 0x8a7ab8,
          size: 1,
          sprite: sprites[first + i],
        })),
        note: (i) => {
          const extra = GUIDE_FOES[names[i]!]!.extra;
          if (!extra) return '';
          return extra.includes('guard') ? 'Own walk, guard and trick' : 'Own walk and trick';
        },
      };
    });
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
    if (mode === 'idle' || ((mode === 'guard' || mode === 'trick') && !foe.foeSprite?.has(mode))) {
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
      if (mode === 'attack') await this.attack(foe);
      else if (mode === 'heavy') await this.heavy(foe);
      else if (mode === 'trick') await foe.foeStrike(() => {}, 'trick');
      else if (mode === 'guard') {
        foe.foeGuard();
        await wait(GUARD_MS);
        if (!foe.active) return;
        await foe.foeStruck();
      } else await foe.foeAct(mode);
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
    this.index = (this.index + step + this.pages.length) % this.pages.length;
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
    const page = this.pages[this.index]!;
    const encounter = page.backdrop;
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
    this.shown.push(label(W / 2, 22, page.title, 34).setFontFamily(FONT_TITLE));

    const waves = page.foes;
    // Left to right, leaving the right of the screen to the passage's landmark.
    const slots =
      waves.length === 3 ? [0.13, 0.35, 0.6] : waves.map((_, i) => (i + 1) / (waves.length + 1));
    const drafts: string[] = [];
    const foes: Fighter[] = [];
    waves.forEach((spec, i) => {
      const x = W * slots[i]!;
      const foe = new Fighter(this, x, groundY, 'foe', spec.color, spec.size, spec.sprite);
      foes.push(foe);
      this.shown.push(
        foe,
        label(x, groundY + 24, spec.name, 26),
        label(x, groundY + 58, page.note(i), 18),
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
      encounter: page.id,
      foes: waves.map((w) => w.sprite ?? null),
      drafts: [...new Set(drafts)],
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
