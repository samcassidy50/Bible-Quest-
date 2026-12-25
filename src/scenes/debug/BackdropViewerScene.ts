import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import { Backdrop, type Weather } from '../backdrop/Backdrop';
import type { Setting } from '../../core/content/schema';
import { HERO_SCALE, HeroSprite } from '../hero/HeroSprite';
import { updateTestState } from '../../services/testHooks';

/** Every environment variant, in story order. */
export const BACKDROP_VARIANTS: { id: string; setting: Setting; weather?: Weather }[] = [
  { id: 'deep', setting: 'deep' },
  { id: 'light', setting: 'light' },
  { id: 'shore', setting: 'shore' },
  { id: 'wilds', setting: 'wilds' },
  { id: 'garden', setting: 'garden' },
  { id: 'grove', setting: 'grove' },
  { id: 'wilderness', setting: 'wilderness' },
  { id: 'fields', setting: 'fields' },
  { id: 'shipyard', setting: 'shipyard' },
  { id: 'flood-storm', setting: 'flood', weather: 'storm' },
  { id: 'flood-clearing', setting: 'flood', weather: 'clearing' },
  { id: 'babel', setting: 'babel' },
  { id: 'sodom', setting: 'sodom' },
  { id: 'plain', setting: 'plain' },
  { id: 'brimstone', setting: 'brimstone' },
  { id: 'canaan', setting: 'canaan' },
  { id: 'dothan', setting: 'dothan' },
  { id: 'caravan', setting: 'caravan' },
  { id: 'estate', setting: 'estate' },
  { id: 'prison', setting: 'prison' },
  { id: 'nile', setting: 'nile' },
  { id: 'palace', setting: 'palace' },
  { id: 'granary', setting: 'granary' },
  { id: 'goshen', setting: 'goshen' },
  { id: 'jordan', setting: 'jordan' },
  { id: 'cana', setting: 'cana' },
  { id: 'temple', setting: 'temple' },
  { id: 'well', setting: 'well' },
  { id: 'galilee', setting: 'galilee' },
  { id: 'lake-storm', setting: 'lake-storm' },
  { id: 'jerusalem', setting: 'jerusalem' },
  { id: 'sheepfold', setting: 'sheepfold' },
  { id: 'bethany', setting: 'bethany' },
  { id: 'upper-room', setting: 'upper-room' },
  { id: 'vineyard', setting: 'vineyard' },
  { id: 'gethsemane', setting: 'gethsemane' },
  { id: 'courtyard', setting: 'courtyard' },
  { id: 'golgotha', setting: 'golgotha' },
  { id: 'garden-tomb', setting: 'garden-tomb' },
  { id: 'cave', setting: 'cave' },
];

/**
 * Backdrop viewer (dev builds, `?scene=backdrops`): one environment fills the screen with no
 * text or buttons, the hero runs through it with the layers scrolling. Tap (or press →) for the
 * next environment. `?env=garden` starts on a given one.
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
    const start = BACKDROP_VARIANTS.findIndex((v) => v.id === debug.env);
    this.index = start >= 0 ? start : 0;
    this.show();
    this.scale.on('resize', this.layout, this);
    this.events.once('shutdown', () => this.scale.off('resize', this.layout, this));
    this.input.on('pointerdown', () => this.next());
    this.input.keyboard?.on('keydown-RIGHT', () => this.next());
    this.input.keyboard?.on('keydown-LEFT', () => this.next(-1));
  }

  private next(step = 1): void {
    this.index = (this.index + step + BACKDROP_VARIANTS.length) % BACKDROP_VARIANTS.length;
    this.show();
  }

  private show(): void {
    const debug = this.registry.get('debug') as DebugParams;
    const v = BACKDROP_VARIANTS[this.index]!;
    this.backdrop?.destroy();
    this.hero?.destroy();
    this.backdrop = new Backdrop(this, v.setting, v.weather, debug.freeze);
    this.hero = new HeroSprite(this, 0, 0).setScale(HERO_SCALE);
    this.hero.loop(debug.freeze ? 'idle' : 'run');
    this.layout();
    updateTestState({
      ready: true,
      scene: 'backdrops',
      battle: null,
      scripture: null,
      backdrop: v.id,
      backdropPainted: this.backdrop.paintedLayers,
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
