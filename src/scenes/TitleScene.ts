import Phaser from 'phaser';
import { progress } from '../services/progress';
import logoUrl from '../assets/title/logo.webp';
import { readSafeAreaInsets, toGameInsets } from '../services/safeArea';
import { hideSplash } from '../services/platform';
import { updateTestState } from '../services/testHooks';
import { sfx } from '../services/sfx';
import type { DebugParams } from '../core/debugParams';
import { getEncounter } from '../content';
import { Backdrop } from './backdrop/Backdrop';
import { loadSceneArt } from './backdrop/sceneArt';
import { HERO_SCALE, HeroSprite } from './hero/HeroSprite';
import { heroNameLine, savedHeroName } from './hero/heroName';
import { FONT_READ, FONT_VERSE } from './util';

/** The passage whose smooth painted sunrise stands behind the title. */
const TITLE_PICTURE = 'gen-006';
/** Painted by scripts/art/paint_title_logo.py, at about twice the size it is shown. */
const LOGO = 'title-logo';
const LOGO_W = 760;
/** How far the picture is raised, as a part of the screen's height. */
const PICTURE_LIFT = 0.11;

/**
 * Title screen: the hero setting out across the first morning, the game's name, the opening
 * verse, and a prompt to begin. Any tap goes to the map.
 */
export class TitleScene extends Phaser.Scene {
  private backdrop?: Backdrop;
  private hero?: HeroSprite;
  private shade?: Phaser.GameObjects.Graphics;
  private title?: Phaser.GameObjects.Image;
  private tagline?: Phaser.GameObjects.Text;
  private verse?: Phaser.GameObjects.Text;
  private verseBack?: Phaser.GameObjects.Graphics;
  private prompt?: Phaser.GameObjects.Container;
  private frozen = false;

  constructor() {
    super('title');
  }

  preload(): void {
    loadSceneArt(this, TITLE_PICTURE);
    if (!this.textures.exists(LOGO)) this.load.image(LOGO, logoUrl);
  }

  create(): void {
    const debug = this.registry.get('debug') as DebugParams;
    this.frozen = debug.freeze;

    this.backdrop = new Backdrop(this, 'light', undefined, this.frozen, TITLE_PICTURE);
    this.shade = this.add.graphics().setDepth(-20);
    // The hero the player picked (the boy until they choose).
    this.hero = new HeroSprite(this, 0, 0).setScale(HERO_SCALE).setDepth(2);
    this.hero.loop(this.frozen ? 'idle' : 'run');

    this.title = this.add.image(0, 0, LOGO).setDepth(5);
    this.title.setScale(LOGO_W / this.title.width);
    this.tagline = this.add
      .text(0, 0, 'READ  ·  REMEMBER  ·  STAND FIRM', {
        fontFamily: FONT_READ,
        fontSize: '22px',
        fontStyle: 'bold',
        color: '#fdf6e3',
      })
      .setOrigin(0.5)
      .setDepth(5)
      .setLetterSpacing(4)
      .setStroke('#3a1d3a', 6)
      .setShadow(0, 2, '#1a0c04', 4, true, true);

    // The opening verse, from the retelling source text.
    const opening = getEncounter('gen-001');
    const first = opening.verses[0];
    this.verseBack = this.add.graphics().setDepth(4);
    this.verse = this.add
      .text(0, 0, first ? `“${first.text}”\nGenesis ${first.ref}` : '', {
        fontFamily: FONT_VERSE,
        fontSize: '28px',
        fontStyle: 'italic',
        color: '#fdf6e3',
        align: 'center',
        lineSpacing: 8,
      })
      .setOrigin(0.5)
      .setDepth(5);

    // A returning player whose hero has a name is greeted by it.
    const label =
      savedHeroName(this) !== null ? heroNameLine(this, 'continue', 'title') : 'Tap to begin';
    const begin = this.add
      .text(0, 0, label, {
        fontFamily: FONT_READ,
        fontSize: '30px',
        fontStyle: 'bold',
        color: '#ffffff',
      })
      .setOrigin(0.5)
      .setStroke('#5a120a', 6);
    const pill = this.smoothButton(Math.max(330, begin.width + 64), 72);
    this.prompt = this.add.container(0, 0, [pill, begin]).setDepth(6);

    if (!this.frozen) {
      this.tweens.add({
        targets: this.prompt,
        scale: 1.06,
        duration: 800,
        yoyo: true,
        repeat: -1,
        ease: 'Sine.inOut',
      });
    }

    this.input.once('pointerdown', () => {
      sfx.play('start');
      this.runOff(debug.fast);
    });

    this.layout();
    this.scale.on('resize', this.layout, this);
    this.events.once('shutdown', () => {
      this.scale.off('resize', this.layout, this);
      this.backdrop?.destroy();
    });

    updateTestState({ ready: true, scene: 'title' });
    // Hide the native splash only once the first real frame is drawn (no black flash).
    this.game.events.once(Phaser.Core.Events.POST_RENDER, () => void hideSplash());
  }

  /** A smooth red button with a gold rim, to match the painting. */
  private smoothButton(w: number, h: number): Phaser.GameObjects.Graphics {
    const r = h / 2;
    return this.add
      .graphics()
      .fillStyle(0x2a0c12, 0.4)
      .fillRoundedRect(-w / 2, -h / 2 + 7, w, h, r)
      .fillStyle(0x4a1410)
      .fillRoundedRect(-w / 2 - 3, -h / 2 - 3, w + 6, h + 6, r + 3)
      .fillStyle(0xffd076)
      .fillRoundedRect(-w / 2, -h / 2, w, h, r)
      .fillStyle(0xa82c22)
      .fillRoundedRect(-w / 2 + 4, -h / 2 + 4, w - 8, h - 8, r - 4)
      .fillStyle(0xd8483a)
      .fillRoundedRect(-w / 2 + 4, -h / 2 + 4, w - 8, h - 15, r - 8)
      .fillStyle(0xffffff, 0.16)
      .fillRoundedRect(-w / 2 + 20, -h / 2 + 9, w - 40, 16, 8);
  }

  update(_t: number, delta: number): void {
    if (!this.frozen) this.backdrop?.scroll(delta * 0.6);
  }

  /** The hero dashes off the right edge of the screen, then the map fades in. */
  private runOff(fast: boolean): void {
    const hero = this.hero;
    const go = (): void => {
      this.cameras.main.fadeOut(250, 27, 21, 48);
      this.cameras.main.once('camerafadeoutcomplete', () => {
        // New players choose their hero first.
        if (progress.save.settings.hero === null) {
          this.registry.set('heroSelectNext', 'map');
          this.scene.start('heroSelect');
        } else if (!progress.save.introSeen) {
          // The app was closed before the guardian angel's intro finished: name the hero (the
          // field keeps any name already given), then the intro plays again.
          this.registry.set('heroNameNext', 'map');
          this.scene.start('heroName');
        } else this.scene.start('map');
      });
    };
    if (!hero || fast) {
      go();
      return;
    }
    this.scale.off('resize', this.layout, this);
    hero.loop('run');
    this.tweens.add({
      targets: hero,
      x: this.scale.gameSize.width + 160,
      duration: 900,
      ease: 'Quad.in',
    });
    // Start fading while the hero is still leaving, so the screen never sits empty.
    this.time.delayedCall(700, go);
  }

  /** Re-positions everything for the current (expanded) game size and safe-area insets. */
  private layout(): void {
    const { width, height } = this.scale.gameSize;
    const insets = toGameInsets(readSafeAreaInsets(), width, this.scale.displaySize.width);
    const cx = (insets.left + width - insets.right) / 2;
    const groundY = height * 0.8;

    // The picture sits a little higher than usual, so the hero runs on the grass, not the lake.
    this.backdrop?.layout(width, height, groundY - height * PICTURE_LIFT);
    // The run frames lift the feet a couple of art pixels above the sprite origin, so plant
    // him 2 art pixels lower to keep the shoes on the dirt line rather than floating over it.
    this.hero?.setPosition(cx - Math.min(430, width * 0.3), groundY + 2 * HERO_SCALE);

    // Darker at the top so the name reads against the sky (the sunrise itself is painted).
    this.shade?.clear();
    this.shade
      ?.fillGradientStyle(0x1a1040, 0x1a1040, 0x1a1040, 0x1a1040, 0.2, 0.2, 0, 0)
      .fillRect(0, 0, width, height * 0.5);
    const titleY = insets.top + height * 0.2;

    this.tweens.killTweensOf(this.title ?? []);
    this.title?.setPosition(cx, titleY);
    if (!this.frozen && this.title) {
      this.tweens.add({
        targets: this.title,
        y: titleY - 8,
        duration: 2400,
        yoyo: true,
        repeat: -1,
        ease: 'Sine.inOut',
      });
    }
    this.tagline?.setPosition(cx, titleY + 112);

    const verseY = titleY + 192;
    this.verse?.setWordWrapWidth(Math.min(880, width - insets.left - insets.right - 80));
    this.verse?.setPosition(cx, verseY);
    const vw = (this.verse?.width ?? 0) + 56;
    const vh = (this.verse?.height ?? 0) + 28;
    this.verseBack?.clear();
    this.verseBack
      ?.fillStyle(0x1f1238, 0.62)
      .fillRoundedRect(cx - vw / 2, verseY - vh / 2, vw, vh, 18)
      .lineStyle(2, 0xffd76a, 0.45)
      .strokeRoundedRect(cx - vw / 2, verseY - vh / 2, vw, vh, 18);

    this.prompt?.setPosition(cx, height - insets.bottom - 70);
  }
}
