import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import { ENCOUNTERS } from '../../content';
import { Backdrop } from '../backdrop/Backdrop';
import { fetchSceneArt } from '../backdrop/sceneArt';
import { HERO_SCALE, HeroSprite } from '../hero/HeroSprite';
import { updateTestState } from '../../services/testHooks';

/**
 * Backdrop viewer (dev builds, `?scene=backdrops`): one passage's smooth picture fills the screen
 * with no text or buttons, the hero runs through it with the layers scrolling. Tap (or press →)
 * for the next passage. `?encounter=gen-005` starts on a given one.
 */
export class BackdropViewerScene extends Phaser.Scene {
  private index = 0;
  private backdrop?: Backdrop;
  private hero?: HeroSprite;

  constructor() {
    super('backdrops');
  }

  create(): void {
    const debug = this.registry.get('debug') as DebugParams;
    const start = ENCOUNTERS.findIndex((e) => e.id === debug.encounter);
    this.index = start >= 0 ? start : 0;
    this.show();
    this.scale.on('resize', this.layout, this);
    this.events.once('shutdown', () => this.scale.off('resize', this.layout, this));
    this.input.on('pointerdown', () => this.next());
    this.input.keyboard?.on('keydown-RIGHT', () => this.next());
    this.input.keyboard?.on('keydown-LEFT', () => this.next(-1));
  }

  private next(step = 1): void {
    this.index = (this.index + step + ENCOUNTERS.length) % ENCOUNTERS.length;
    this.show();
  }

  private show(): void {
    const page = ENCOUNTERS[this.index]!;
    this.backdrop?.destroy();
    this.backdrop = undefined;
    fetchSceneArt(this, page.id, () => {
      if (ENCOUNTERS[this.index] === page) this.draw(page);
    });
  }

  private draw(v: (typeof ENCOUNTERS)[number]): void {
    const debug = this.registry.get('debug') as DebugParams;
    this.backdrop?.destroy();
    this.hero?.destroy();
    this.backdrop = new Backdrop(this, v.setting, v.weather, debug.freeze, v.id);
    this.hero = new HeroSprite(this, 0, 0).setScale(HERO_SCALE);
    this.hero.loop(debug.freeze ? 'idle' : 'run');
    this.layout();
    updateTestState({
      ready: true,
      scene: 'backdrops',
      battle: null,
      scripture: null,
      backdrop: v.id,
    });
  }

  /** Fits the environment and the hero to the screen (again after a resize). */
  private layout(): void {
    const { width: W, height: H } = this.scale.gameSize;
    const groundY = H * 0.78;
    this.backdrop?.layout(W, H, groundY);
    this.hero?.setPosition(W * 0.22, groundY);
    updateTestState({
      gameWidth: W,
      gameHeight: H,
      backdropTweens: this.tweens.getTweens().filter((t) => !t.isDestroyed()).length,
    });
  }

  update(_t: number, delta: number): void {
    const debug = this.registry.get('debug') as DebugParams;
    if (!debug.freeze) this.backdrop?.scroll(delta);
  }
}
