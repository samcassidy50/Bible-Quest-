import Phaser from 'phaser';
import { BattleEngine } from '../../core/battle/BattleEngine';
import { gradeBlock, timeRing, type BlockGrade } from '../../core/battle/block';
import {
  QUESTION_TIME_S,
  READING_SPEEDS,
  markBlockLearned,
  markHabitsSeen,
  recordAsked,
  recordVictory,
} from '../../core/progress/progress';
import { createNarration, lineClip, type Narration, angelClip } from '../../services/narration';
import { autoSetOnFirstWin, heroLoadout } from '../../core/progress/runes';
import { progress } from '../../services/progress';
import { habitsShown, type GuardId, type MoveId } from '../../core/battle/habits';
import { pickAction } from '../../core/battle/simulate';
import type {
  ActionId,
  EnemyTurnResult,
  HeroActionResult,
  SpecialId,
  StunState,
} from '../../core/battle/types';
import type { Encounter, EncounterFoe, Question } from '../../core/content/types';
import type { DebugParams } from '../../core/debugParams';
import { QuestionDeck } from '../../core/quiz/QuestionDeck';
import { createRng, type Rng } from '../../core/rng';
import { shuffleChoices } from '../../core/quiz/shuffleChoices';
import { ENCOUNTERS, getEncounter, nextEncounter, RUNE_SOURCES } from '../../content';
import { guardsAgainst, nextBlow } from '../../core/anim/foeMoves';
import type { FoeSpriteId } from '../../core/content/schema';
import { loadGuideFoe } from '../debug/guideFoes';
import { loadHeavySheets } from './FoeSprite';
import { childrenOf } from '../../core/map/worldMap';
import { sectionQuestions } from '../../core/content/types';
import { ownedArmor } from '../../core/progress/progress';
import { readSafeAreaInsets, toGameInsets, type Insets } from '../../services/safeArea';
import { updateTestState } from '../../services/testHooks';
import { FONT_TITLE, FONT_UI, stopTweensOnDestroy, tweenAsync, wait } from '../util';
import { ActionBar } from './ActionBar';
import { BlockRing } from './BlockRing';
import { drawWaveBar } from './waveBar';
import { ACTION_INFO, COLOR } from './actionInfo';
import { Fighter } from './Fighter';
import { HabitCard } from './HabitCard';
import { HpBar } from './HpBar';
import { BADGE_GAP, BADGE_STEP, MoveBadge } from './MoveBadge';
import { HABIT_CARD, moveCard, type MoveCard } from './moveInfo';
import { HeroHud, HUD_H } from './HeroHud';
import { QuestionCard, type CardVoice } from './QuestionCard';
import { BLESSING_CARD_MS, BlessingCard } from './BlessingCard';
import { BlessingStone, STONE_HINT_MS, type StoneContent } from './BlessingStone';
import { ResultPanel } from './ResultPanel';
import type { ReviveData } from './ReviveScene';
import { ArmorPage } from './ArmorPage';
import { panelBox } from '../ui/pixelUi';
import { quickTestOn } from '../quickTest';
import { Backdrop } from '../backdrop/Backdrop';
import { loadSceneArt } from '../backdrop/sceneArt';
import { addBeam, addGlow, GOLD_RGB } from '../fx/light';
import { Angel } from '../angel/Angel';
import { ANGEL_LINES } from '../../core/angel/angelLines';
import { heroNameLine } from '../hero/heroName';
import { itemSprite } from '../items';
import { Button } from '../ui/Button';
import { hapticTap } from '../../services/haptics';
import { sfx } from '../../services/sfx';
import { FOE_IDLE_SOUND_MS, FOE_SOUNDS } from './foeSounds';
import { foeVoice } from '../../core/content/foeArt';
import { flyStone, whirlSling, type Point } from '../fx/slingFx';
import { hitExplosion } from '../fx/hitExplosion';
import { darkenSky } from '../fx/heavyFx';
import { hitStop, igniteSword, powerUpText, streamSparks } from '../fx/powerUpFx';
import { HIT_STOP_MS, powerUpTiming, TRAIL_STEP } from '../../core/anim/powerUp';
import type { SfxName } from '../../core/audio/sfxRecipes';
import type { HeroClipName } from '../../core/anim/heroClips';

/** The sound of each swing landing. */
type StrikeClip = Extract<HeroClipName, 'jab' | 'slash' | 'slashPowered'>;

const IMPACT_SOUND: Record<StrikeClip, SfxName> = {
  jab: 'jab',
  slash: 'swordHit',
  slashPowered: 'slam',
};

/** Which swing the hero uses for a damaging action. */
function strikeClip(action: ActionId, powered: boolean): StrikeClip {
  if (action === 'ultimate' || (action === 'sword' && powered)) return 'slashPowered';
  if (action === 'attack') return powered ? 'slash' : 'jab';
  return 'slash';
}

/**
 * Battle scene (docs/DESIGN.md §2.2). Renders and sequences only: every rule lives in
 * BattleEngine. Flow per hero turn: action bar → question card → animate → enemy turn.
 */
export class BattleScene extends Phaser.Scene {
  private debug!: DebugParams;
  private encounter!: Encounter;
  private engine!: BattleEngine;
  private deck!: QuestionDeck<Question>;
  private rng!: Rng;
  /** Picks the look of foes' hits: apart from `rng`, so it never changes the questions drawn. */
  private lookRng!: Rng;
  /** The look of each foe's last ordinary hit. */
  private lastBlow = new WeakMap<Fighter, 'attack' | 'trick'>();
  /** `?guide=`: every foe is drawn from this pixel guide (dev and e2e builds). */
  private guide?: FoeSpriteId;
  private insets: Insets = { top: 0, right: 0, bottom: 0, left: 0 };

  private backdrop!: Backdrop;
  private hero!: Fighter;
  /** How far from the hero the last foe attack was made (for tests). */
  private foeStrikeGap: number | null = null;
  private foe!: Fighter;
  private heroHud!: HeroHud;
  private gift: string | null = null;
  private giftContinue?: Button;
  private armorPage?: ArmorPage;
  private foeBar!: HpBar;
  /** The second foe of a pair (wave with a partner) and its bar, while it stands. */
  private back?: Fighter;
  private backBar?: HpBar;
  /** Tap areas over a pair's two foes and the marker over the targeted one. */
  private targetZones: Phaser.GameObjects.Zone[] = [];
  private targetMarker?: Phaser.GameObjects.Text;
  /** Each foe's next move, beside its health bar on the hero's turn. */
  private moveBadge!: MoveBadge;
  private backMoveBadge!: MoveBadge;
  /** A second badge past the first, for a foe with thorns. */
  private thornBadge!: MoveBadge;
  private backThornBadge!: MoveBadge;
  /** The open card that explains a foe's habit, and its title. */
  private habitCard?: { card: HabitCard; title: string };
  private wavePips!: Phaser.GameObjects.Graphics;
  private actionBar!: ActionBar;
  /** The tap-to-block ring while a foe strikes, the grade its tap earned, and past grades. */
  private blockRing?: BlockRing;
  private guard: BlockGrade = 'none';
  private guards: BlockGrade[] = [];
  private card?: QuestionCard;
  /** Read-aloud mode (settings → Read questions aloud); undefined when it is off. */
  private voice?: CardVoice;
  /** Everything the question voice read this fight, oldest first. */
  private spoken: string[] = [];
  private result?: ResultPanel;
  /** The new-blessing card, opened by tapping the stone the last foe left on a first win. */
  private blessingCard?: BlessingCard;
  /** The blessing stone lying where the last foe fell, waiting for a tap. */
  private stone?: BlessingStone;
  private blessing: string | null = null;
  /** The win screen is done (after any blessing card), so its buttons take taps. */
  private winSettled = false;
  /** Top-right button that leaves the fight for the map, and its confirm prompt while open. */
  private leaveButton!: Button;
  private leaveConfirm?: { root: Phaser.GameObjects.Container; leave: Button; stay: Button };

  private busy = true;
  /** The hero has fallen and the prayer overlay (ReviveScene) is running. */
  private reviving = false;
  private question: Question | null = null;
  private feedback: 'correct' | 'wrong' | null = null;
  private asked = 0;
  /** Question ids asked in this battle, so a later fight's review questions come after new ones. */
  private askedHere: string[] = [];
  private correct = 0;
  private powerUps = 0;

  constructor() {
    super('battle');
  }

  private currentEncounter(): Encounter {
    return getEncounter(
      (this.registry.get('encounterId') as string | undefined) ??
        (this.registry.get('debug') as DebugParams).encounter,
    );
  }

  preload(): void {
    loadSceneArt(this, this.currentEncounter().id);
    this.guide = loadGuideFoe(this, (this.registry.get('debug') as DebugParams).guide);
    loadHeavySheets(
      this,
      this.guide
        ? [this.guide]
        : this.currentEncounter().waves.flatMap((w) => [w.sprite, w.partner?.sprite]),
    );
  }

  create(): void {
    // Scene instances are reused on restart, so reset all per-fight state here.
    this.gift = null;
    this.giftContinue = undefined;
    this.armorPage = undefined;
    this.card = undefined;
    this.result = undefined;
    this.blessingCard = undefined;
    this.stone = undefined;
    this.blessing = null;
    this.winSettled = false;
    this.leaveConfirm = undefined;
    this.habitCard = undefined;
    this.blockRing = undefined;
    this.guard = 'none';
    this.guards = [];
    this.busy = true;
    this.reviving = false;
    this.foeStrikeGap = null;
    this.question = null;
    this.feedback = null;
    this.asked = 0;
    this.askedHere = [];
    this.correct = 0;
    this.powerUps = 0;
    this.explosions = 0;
    this.spoken = [];

    this.debug = this.registry.get('debug') as DebugParams;
    this.encounter = this.currentEncounter();
    const attempt = (this.registry.get('attempt') as number | undefined) ?? 0;
    const seed = ((this.registry.get('seed') as number) + attempt) >>> 0;
    const rng = createRng(seed);
    this.rng = rng;
    this.lookRng = createRng((seed ^ 0x5f0e) >>> 0);

    const timeScale = (this.registry.get('timeScale') as number | undefined) ?? 1;
    this.tweens.timeScale = timeScale;
    this.time.timeScale = timeScale;
    // A fall zooms the camera onto the hero; start each fight from the full view.
    this.cameras.main.setZoom(1).setScroll(0, 0);

    this.engine = new BattleEngine(
      {
        ...heroLoadout(progress.save, RUNE_SOURCES),
        waves: this.encounter.waves,
        unlockedSpecials: this.armor().specials,
        ultimateUnlocked: this.armor().ultimate,
        startingEnergy:
          this.debug.energy ?? (this.registry.get('collectedEnergy') as number | undefined) ?? 0,
        startingFaith: this.debug.faith,
        startingHp: this.debug.hp,
        habitsOff: this.debug.habitsOff,
        oneShot: this.debug.oneShot || quickTestOn(),
      },
      rng,
    );

    this.buildScene();
    this.layout();
    this.scale.on('resize', this.layout, this);
    this.input.on('pointerdown', this.onBlockTap, this);
    // Phaser keeps a scene's own listeners across restarts, so take every one off at shutdown.
    this.events.on('card-continue-ready', this.sync, this);
    this.events.on('card-selected', this.sync, this);
    this.events.once('shutdown', () => {
      this.scale.off('resize', this.layout, this);
      this.input.off('pointerdown', this.onBlockTap, this);
      this.events.off('card-continue-ready', this.sync, this);
      this.events.off('card-selected', this.sync, this);
    });
    this.voice = this.createVoice();

    this.engine.start();
    this.dealDeck();
    updateTestState({ ready: true, scene: 'battle', scripture: null });
    void this.intro();
  }

  /**
   * Questions for the current fight: those of the section just read first, then earlier sections'
   * as review. Never anything from a section not read yet.
   */
  private dealDeck(): void {
    const { pool, current } = sectionQuestions(this.encounter, this.engine.waveIndex + 1);
    const seen = [...progress.save.asked, ...this.askedHere];
    this.deck = new QuestionDeck(pool, this.rng, undefined, seen, current);
  }

  /**
   * Armor the hero owns: earned by winning passages along the map (each passage's `unlocks`).
   * `?specials=` overrides it for testing and also unlocks the ultimate.
   */
  private armor(): { specials: SpecialId[]; ultimate: boolean } {
    if (this.debug.specials) return { specials: this.debug.specials, ultimate: true };
    return ownedArmor(progress.save, ENCOUNTERS);
  }

  // ── Build & layout ─────────────────────────────────────────────────────────

  private buildScene(): void {
    this.backdrop = new Backdrop(
      this,
      this.encounter.setting,
      this.encounter.weather,
      this.debug.freeze,
      this.encounter.id,
    );
    this.hero = new Fighter(this, 0, 0, 'hero');
    this.hero.setShield(this.engine.blocks); // a Blessing of Guarding starts the fight with blocks
    this.foe = this.makeFoe(this.engine.foe as EncounterFoe);

    this.foeBar = new HpBar(
      this,
      0,
      0,
      240,
      COLOR.foeHp,
      this.engine.foe.name,
      this.engine.foe.maxHp,
      this.engine.armorOf(this.engine.foe),
    );
    this.buildBack();
    const explain = (move: MoveId | GuardId) => void this.explainMove(move);
    this.moveBadge = new MoveBadge(this, this.debug.freeze, explain);
    this.backMoveBadge = new MoveBadge(this, this.debug.freeze, explain);
    this.thornBadge = new MoveBadge(this, this.debug.freeze, explain);
    this.backThornBadge = new MoveBadge(this, this.debug.freeze, explain);

    this.heroHud = new HeroHud(this, this.engine.heroMaxHp, this.debug.freeze);
    this.heroHud.setHp(this.engine.heroHp, false);

    this.wavePips = this.add.graphics();

    this.actionBar = new ActionBar(this, (a) => void this.onAction(a));

    this.leaveButton = new Button(this, 0, 0, {
      width: 130,
      height: 58,
      radius: 29,
      label: '✕ Leave',
      fontSize: 22,
      fill: 0x6b4a22,
      onTap: () => this.openLeaveConfirm(),
    }).setDepth(120);

    this.hero.setFrozen(this.debug.freeze);
    if (!this.debug.freeze) this.foe.idle();
    this.startFoeIdleSounds();
    this.drawFaith();
    this.drawWaves();
  }

  /** Foes with recorded voices make an idle sound every few seconds while they stand there. */
  private startFoeIdleSounds(): void {
    if (this.debug.freeze) return;
    let n = 0;
    this.time.addEvent({
      delay: FOE_IDLE_SOUND_MS,
      loop: true,
      callback: () => {
        const clips = this.foe.spriteId ? FOE_SOUNDS[this.foe.spriteId]?.idle : undefined;
        if (!clips?.length || this.engine.foeHp <= 0) return;
        const clip = clips[n++ % clips.length]!;
        sfx.playSample(clip.name, clip.url, { vary: true, volume: 0.7 });
      },
    });
  }

  private makeFoe(spec: EncounterFoe): Fighter {
    return new Fighter(this, 0, 0, 'foe', spec.color, spec.size, this.guide ?? spec.sprite);
  }

  /** The back foe of a pair, if this wave has one (its bar is narrower so both fit). */
  private buildBack(): void {
    const spec = this.engine.backFoe as EncounterFoe | null;
    this.back?.destroy();
    this.backBar?.destroy();
    this.back = undefined;
    this.backBar = undefined;
    if (!spec) return;
    this.back = this.makeFoe(spec);
    const armor = this.engine.armorOf(spec);
    this.backBar = new HpBar(this, 0, 0, 180, COLOR.foeHp, spec.name, spec.maxHp, armor);
    if (!this.debug.freeze) this.back.idle();
  }

  /** Where the front foe stands: a little nearer the hero when a pair shares the field. */
  private get frontX(): number {
    return this.scale.gameSize.width * (this.back ? 0.54 : 0.58);
  }

  private get backX(): number {
    return this.scale.gameSize.width * 0.72;
  }

  /**
   * With a pair on the field, each foe can be tapped to target it, and a gold marker bobs over
   * the targeted one. With a single foe there is nothing to choose, so neither is shown.
   */
  private refreshTargeting(): void {
    for (const z of this.targetZones) z.destroy();
    this.targetZones = [];
    this.targetMarker?.destroy();
    this.targetMarker = undefined;
    if (!this.back || !this.backBar) return;
    const sides: ['front' | 'back', Fighter][] = [
      ['front', this.foe],
      ['back', this.back],
    ];
    for (const [side, f] of sides) {
      const h = f.figureHeight + 40;
      const zone = this.add
        .zone(f.x, f.y - h / 2, 200, h)
        .setInteractive({ useHandCursor: true })
        .setDepth(5);
      zone.on('pointerdown', () => this.chooseTarget(side));
      this.targetZones.push(zone);
    }
    const bar = this.engine.target === 'back' ? this.backBar : this.foeBar;
    this.targetMarker = this.add
      .text(bar.x, bar.y - 56, '▼', {
        fontFamily: FONT_UI,
        fontSize: '44px',
        color: '#ffd34d',
        stroke: '#3a1d08',
        strokeThickness: 6,
      })
      .setOrigin(0.5)
      .setDepth(6)
      .setVisible(!this.busy);
    stopTweensOnDestroy(this.targetMarker, this.targetMarker);
    if (!this.debug.freeze) {
      this.tweens.add({
        targets: this.targetMarker,
        y: bar.y - 46,
        duration: 450,
        yoyo: true,
        repeat: -1,
        ease: 'Sine.inOut',
      });
    }
  }

  private chooseTarget(side: 'front' | 'back'): void {
    if (this.busy || this.engine.phase !== 'HERO_CHOOSE' || this.engine.target === side) return;
    this.engine.setTarget(side);
    sfx.play('uiTap');
    this.refreshTargeting();
    this.actionBar.refresh(this.engine, true); // the Sling may be ready for one foe, not the other
    this.sync();
  }

  /** Lowest y that stays clear of the wave pips and passage title along the top. */
  private static readonly HUD_CLEAR_Y = 120;

  /** The foe's health bar sits above its head, or under its feet when the foe is too tall for that. */
  private placeFoeBar(): void {
    const above = this.groundY - this.foe.figureHeight - 40;
    const y = above >= BattleScene.HUD_CLEAR_Y ? above : this.groundY + 62;
    this.foeBar.setPosition(this.foe.x, y);
    if (this.back && this.backBar) {
      const above2 = this.groundY - this.back.figureHeight - 40;
      this.backBar.setPosition(
        this.back.x,
        above2 >= BattleScene.HUD_CLEAR_Y ? above2 : this.groundY + 62,
      );
    }
    this.refreshTargeting();
    this.refreshMoves();
  }

  /**
   * Each foe's next move, on the hero's turn only. The front foe's badge sits left of its bar and
   * the back foe's right of its own, so a pair's never meet. Thorns get a badge one step further out.
   */
  private refreshMoves(): void {
    this.moveBadge.setPosition(
      this.foeBar.x - this.foeBar.widthPx / 2 - BADGE_GAP,
      this.foeBar.y - 4,
    );
    if (this.backBar)
      this.backMoveBadge.setPosition(
        this.backBar.x + this.backBar.widthPx / 2 + BADGE_GAP,
        this.backBar.y - 4,
      );
    const choosing = !this.busy && this.engine.phase === 'HERO_CHOOSE';
    if (choosing) this.moveBadge.show(this.engine.nextMove);
    else this.moveBadge.hide();
    const back = this.engine.backNextMove;
    if (choosing && back && this.backBar) this.backMoveBadge.show(back);
    else this.backMoveBadge.hide();
    this.thornBadge.setPosition(this.moveBadge.x - BADGE_STEP, this.moveBadge.y);
    this.backThornBadge.setPosition(this.backMoveBadge.x + BADGE_STEP, this.backMoveBadge.y);
    if (choosing && this.engine.foe.guard === 'thorns') this.thornBadge.show('thorns');
    else this.thornBadge.hide();
    if (choosing && this.backBar && this.engine.backFoe?.guard === 'thorns')
      this.backThornBadge.show('thorns');
    else this.backThornBadge.hide();
  }

  /** Explains the habits of the foes on the field that the player has not met before. */
  private async meetHabits(): Promise<void> {
    const foes = [this.engine.foe, this.engine.backFoe].filter((f) => f !== null);
    for (const habit of new Set(foes.flatMap(habitsShown))) {
      if (progress.save.habitsSeen.includes(habit)) continue;
      await this.showHabitCard(HABIT_CARD[habit]);
      progress.update((s) => markHabitsSeen(s, [habit]));
    }
  }

  /** The player tapped a next-move or thorns badge. */
  private async explainMove(move: MoveId | GuardId): Promise<void> {
    if (this.busy || this.engine.phase !== 'HERO_CHOOSE') return;
    this.setBusy(true);
    await this.showHabitCard(moveCard(move));
    this.setBusy(false);
  }

  /** Shows a habit card until the player closes it (by itself under ?autoAnswer). */
  private async showHabitCard(info: MoveCard): Promise<void> {
    let close = () => {};
    const closed = new Promise<void>((resolve) => (close = resolve));
    const card = new HabitCard(this, info, close);
    await card.appear();
    this.habitCard = { card, title: info.title };
    this.sync();
    if (this.debug.autoAnswer) this.time.delayedCall(300, close);
    await closed;
    this.habitCard = undefined;
    this.sync();
    await card.disappear();
  }

  /** Where numbers float up from over the foe, kept below the top HUD for tall foes. */
  private get foeTextY(): number {
    return Math.max(BattleScene.HUD_CLEAR_Y + 30, this.foe.y - this.foe.figureHeight - 70);
  }

  private get groundY(): number {
    return this.scale.gameSize.height * 0.7;
  }

  private layout(): void {
    const { width: W, height: H } = this.scale.gameSize;
    this.insets = toGameInsets(readSafeAreaInsets(), W, this.scale.displaySize.width);
    const ins = this.insets;

    this.backdrop.layout(W, H, this.groundY);
    this.hero.setPosition(ins.left + W * 0.22, this.groundY);
    this.foe.setPosition(this.frontX, this.groundY);
    this.back?.setPosition(this.backX, this.groundY);
    this.placeFoeBar();
    this.heroHud.setPosition(ins.left + 24, H - ins.bottom - HUD_H - 16);
    this.actionBar.setPosition(W - ins.right - 116, H - ins.bottom - 104);
    this.leaveButton.setPosition(W - ins.right - 24 - 65, ins.top + 41);
    this.leaveConfirm?.root.setPosition(W / 2, H / 2);
    this.card?.setPosition(W / 2, H / 2);
    this.habitCard?.card.setPosition(W / 2, H / 2);
    this.blockRing?.setPosition(this.hero.x, this.hero.y - 95);
    this.result?.setPosition(W / 2, H / 2);
    this.blessingCard?.setPosition(W / 2, H / 2);
    this.stone?.setPosition(this.frontX, this.groundY);
    this.drawWaves();
    this.sync();
  }

  /** The energy bar in the hero panel. */
  private drawFaith(): void {
    this.heroHud.setEnergy(this.engine.energy);
  }

  /** The fights in this battle as a progress bar along the top (battle/waveBar.ts). */
  private drawWaves(): void {
    if (!this.wavePips) return;
    const n = this.engine.waveCount;
    const won = this.engine.phase === 'VICTORY' ? n : Math.min(this.engine.waveIndex, n);
    const cx = this.scale.gameSize.width / 2;
    drawWaveBar(this.wavePips.clear(), cx, this.insets.top + 50, n, won);
  }

  // ── Leaving the fight ──────────────────────────────────────────────────────

  /** Asks before leaving; the fight is paused (timer, foes, turn flow) while the prompt is up. */
  private openLeaveConfirm(): void {
    if (this.leaveConfirm || this.result) return;
    this.tweens.pauseAll();
    this.time.paused = true;
    const { width: W, height: H } = this.scale.gameSize;
    // Full-screen blocker so nothing under the prompt can be tapped.
    const dim = this.add.rectangle(0, 0, W * 3, H * 3, 0x000000, 0.55).setInteractive();
    const panel = panelBox(this, 0, 0, 520, 260);
    const title = this.add
      .text(0, -70, 'Leave this battle?', {
        fontFamily: FONT_TITLE,
        fontSize: '38px',
        color: '#fdf6e3',
        stroke: '#1d1838',
        strokeThickness: 6,
      })
      .setOrigin(0.5);
    const note = this.add
      .text(0, -20, 'You will go back to the map.', {
        fontFamily: FONT_UI,
        fontSize: '22px',
        color: '#fdf6e3',
        stroke: '#1d1838',
        strokeThickness: 4,
      })
      .setOrigin(0.5);
    const stay = new Button(this, -120, 60, {
      width: 200,
      height: 64,
      label: 'Keep fighting',
      fontSize: 22,
      fill: 0x2e86de,
      onTap: () => this.closeLeaveConfirm(),
    });
    const leave = new Button(this, 120, 60, {
      width: 200,
      height: 64,
      label: 'Leave',
      fontSize: 24,
      fill: 0xc0392b,
      onTap: () => {
        this.tweens.resumeAll();
        this.time.paused = false;
        this.scene.start('map');
      },
    });
    const root = this.add
      .container(W / 2, H / 2, [dim, panel, title, note, stay, leave])
      .setDepth(300);
    this.leaveConfirm = { root, leave, stay };
    this.sync();
  }

  private closeLeaveConfirm(): void {
    if (!this.leaveConfirm) return;
    this.leaveConfirm.root.destroy();
    this.leaveConfirm = undefined;
    this.tweens.resumeAll();
    this.time.paused = false;
    this.sync();
  }

  // ── Turn flow ──────────────────────────────────────────────────────────────

  private async intro(): Promise<void> {
    sfx.play('wave');
    await this.banner(`Wave 1 · ${this.engine.foe.name}`);
    await this.meetHabits();
    this.setBusy(false);
  }

  private setBusy(busy: boolean): void {
    this.busy = busy;
    this.targetMarker?.setVisible(!busy);
    this.refreshMoves();
    this.actionBar.refresh(this.engine, !busy && this.engine.phase === 'HERO_CHOOSE');
    this.sync();
    if (!busy && this.debug.autoAnswer && this.engine.phase === 'HERO_CHOOSE') {
      this.time.delayedCall(200, () => void this.onAction(pickAction(this.engine)));
    }
  }

  /**
   * Read-aloud mode: questions and answers play their recorded clips (scripts/audio/narrate.py), or the device voice for a line without one. The
   * voice is silent under ?narration=off and ?fast=1, but the card still asks for Confirm.
   */
  private createVoice(): CardVoice | undefined {
    const settings = progress.save.settings;
    if (!settings.readQuestions) return undefined;
    const narration: Narration = createNarration({
      enabled: !this.debug.narrationOff && !this.debug.fast,
      wait: (ms) => wait(this, ms),
      rate: READING_SPEEDS[settings.readingSpeed],
    });
    this.events.once('shutdown', () => narration.stop());
    return {
      say: (text) => {
        this.spoken.push(text);
        narration.stop();
        void narration.speak(text, lineClip(text));
        this.sync();
      },
      stop: () => narration.stop(),
    };
  }

  private async onAction(action: ActionId): Promise<void> {
    if (this.busy || !this.engine.availableActions().includes(action)) return;
    this.setBusy(true);

    const ultimate = this.engine.choose(action);
    if (ultimate) {
      await this.playHero(ultimate);
      await this.afterHero(ultimate);
      return;
    }

    const drawn = this.deck.draw();
    this.askedHere.push(drawn.id);
    const passageIds = this.encounter.questions.map((x) => x.id);
    progress.update((s) => recordAsked(s, drawn.id, passageIds));
    const q = shuffleChoices(drawn, this.rng);
    this.question = q;
    this.feedback = null;
    this.asked++;
    this.card = new QuestionCard(this, q, (i) => void this.onAnswer(i), this.voice);
    await this.card.slideIn();
    this.card.readQuestion();
    if (progress.save.settings.timer && !this.debug.autoAnswer)
      this.card.startTimer(QUESTION_TIME_S * 1000);
    this.sync();

    if (this.debug.autoAnswer) {
      const wrong = (q.answerIndex + 1) % q.choices.length;
      this.time.delayedCall(250, () =>
        this.card?.choose(this.debug.autoAnswer === 'correct' ? q.answerIndex : wrong),
      );
    }
  }

  private async onAnswer(index: number): Promise<void> {
    const q = this.question;
    const card = this.card;
    if (!q || !card) return;
    const correct = index === q.answerIndex;
    sfx.play(correct ? 'poweredUp' : 'wrong');
    if (correct) this.correct++;
    this.feedback = correct ? 'correct' : 'wrong';
    this.sync();

    await card.showFeedback(index, Boolean(this.debug.autoAnswer));
    // A right answer: the card drops away as its light streams into the hero's sword, which then
    // glows until the blow it powers lands.
    const from = card.answerSpot(q.answerIndex);
    await Promise.all([card.slideOut(), correct ? this.powerUp(from) : Promise.resolve()]);
    this.card = undefined;
    this.question = null;
    this.feedback = null;

    const result = this.engine.answer(correct);
    this.sync();
    await this.playHero(result);
    await this.afterHero(result);
  }

  /**
   * The right answer becomes the hero's power: its light streams from the answer into the raised
   * sword under a beam from a dimmed sky, the sword catches, and POWER UP! lands over the hero
   * (scenes/fx/powerUpFx.ts). Shorter after the first one of the fight.
   */
  private async powerUp(from: { x: number; y: number; width: number }): Promise<void> {
    this.powerUps++;
    this.sync();
    const timing = powerUpTiming(this.powerUps);
    const rig = this.hero.rig!;
    const feet = { x: this.hero.x, y: this.groundY };
    const tip = rig.tipAt('cast_2');

    void this.hero.act('powerUp');
    const lightBack = darkenSky(this, timing.gatherMs, 0.45);
    // The beam sits behind the hero (fighters are at depth 0, the backdrop below -20). Soft-edged,
    // widening and brightening toward the ground, with a warm pool at the hero's feet.
    const beam = addBeam(this, tip.x, {
      height: feet.y,
      topHalf: 30,
      footHalf: 90,
      alphaTop: 0.2,
      alphaBottom: 0.6,
      fadeEnd: 0.04,
    });
    const pool = addGlow(this, feet.x, feet.y, 460, 1, { rgb: GOLD_RGB, height: 90 });
    const light = [beam, pool];
    for (const o of light) o.setDepth(-1).setAlpha(0);
    streamSparks(this, from, tip, timing.sparks, timing.gatherMs);
    // Timed by a tween like the sparks themselves: after a slow frame the scene's clock falls
    // behind the tweens, and the sword would light late.
    await tweenAsync(this, { targets: light, alpha: 0.5, duration: timing.gatherMs });

    rig.setBladeGlow(true);
    void hapticTap();
    igniteSword(this, tip, feet, this.powerUps === 1);
    void tweenAsync(this, { targets: light, alpha: 1, duration: 90 });
    const text = powerUpText(this, feet.x, tip.y - 62, timing.holdMs, this.insets.left + 24);
    await wait(this, timing.holdMs);

    lightBack();
    await tweenAsync(this, {
      targets: [text, ...light],
      alpha: 0,
      duration: timing.fadeMs,
      ease: 'Quad.in',
    });
    for (const o of [text, ...light]) o.destroy();
    this.hero.idle();
  }

  /** A burst where a powered blow lands (fx/hitExplosion.ts), counted for tests. */
  private explosions = 0;

  private hitExplosion(x: number, y: number, scale = 1): void {
    hitExplosion(this, x, y, scale);
    this.explosions++;
    updateTestState({ hitExplosions: this.explosions });
  }

  /** The hero is burning: a tick of damage after the action, and one turn fewer on the flame. */
  private async burnTick(damage: number): Promise<void> {
    this.heroHud.setBurn(this.engine.burnTicks);
    if (damage === 0) return;
    sfx.play('burn');
    this.floatText(this.hero.x, this.hero.y - 220, `-${damage}`, '#ff9a3d', 40);
    this.heroHud.setHp(this.engine.heroHp);
    this.sync();
    await wait(this, 350);
  }

  private async afterHero(res: HeroActionResult): Promise<void> {
    await this.burnTick(res.burned);
    if (res.backDefeated) await this.backDefeated();
    if (res.steppedUp) await this.stepUp();
    if (res.victory) {
      await Promise.all([this.foeDefeated(), this.backDefeated()]);
      this.drawWaves();
      // A first win's blessing drops where the last foe fell, while the hero celebrates.
      const reward = this.firstWinReward();
      await Promise.all([this.hero.act('victory'), reward ? this.dropStone(reward) : undefined]);
      await this.showResult();
      return;
    }
    if (res.defeat) {
      await this.heroFalls();
      return;
    }
    if (res.foeDefeated && res.nextWave !== null) {
      await Promise.all([this.foeDefeated(), this.backDefeated()]);
      await this.hero.act('victory');
      await this.readNextSection();
      await this.spawnNextFoe();
      await this.meetHabits();
      this.setBusy(false);
      return;
    }
    await wait(this, 300);
    const enemy = await this.playEnemy();
    if (enemy.defeat) {
      await this.heroFalls();
      return;
    }
    this.setBusy(false);
  }

  private async heroFalls(): Promise<void> {
    this.heroHud.setBurn(0);
    await this.hero.act('die');
    await this.fallAndPray();
  }

  // ── Animations ─────────────────────────────────────────────────────────────

  private async playHero(res: HeroActionResult): Promise<void> {
    const info = ACTION_INFO[res.action];
    const powered = res.correct !== false;
    if (res.action === 'ultimate') {
      this.cameras.main.flash(400, 244, 201, 93);
      void this.hero.act('cast');
      sfx.play('ultimate');
      await this.banner(`${info.icon} ${info.name}! ${info.icon}`, '#f4c95d');
    } else if (res.action !== 'attack') {
      void this.banner(`${info.icon} ${info.name}`, powered ? '#f4c95d' : '#ffffff', 700);
    }

    if (res.action === 'sling') await this.slingShot(res, powered);
    else if (res.damage > 0 || res.backDamage > 0) await this.heroStrike(res, powered);
    if (res.blocksAdded > 0) {
      sfx.play('shield');
      void this.hero.act('block');
      this.hero.setShield(this.engine.blocks);
      this.floatText(
        this.hero.x,
        this.hero.y - 230,
        `🛡️ Shield ×${res.blocksAdded}`,
        '#85c1e9',
        30,
      );
    }
    if (res.healed > 0) {
      this.floatText(this.hero.x, this.hero.y - 220, `+${res.healed}`, COLOR.heal, 44);
      this.heroHud.setHp(this.engine.heroHp);
    }
    this.drawFaith();
    this.sync();
    // Actions without a strike (shield, calm…) still spend the glow.
    this.hero.rig?.setBladeGlow(false);
    await wait(this, 350);
  }

  /**
   * Hero runs up, swings, and the hit lands on the clip's "impact" frame, then runs back.
   * Wrong-answer attacks are a short sword jab; right answers swing the sword (docs/DESIGN.md §2.2).
   */
  private async heroStrike(res: HeroActionResult, powered: boolean): Promise<void> {
    const startX = this.hero.x;
    // Armor that will take the whole blow: the foe has its guard up by the time it lands.
    if (guardsAgainst(res.damage, res.armorDamage, res.stun)) this.foe.foeGuard();
    if (guardsAgainst(res.backDamage, res.backArmorDamage)) this.back?.foeGuard();
    // A hit aimed only at the back foe of a pair runs to it; anything else to the front foe.
    const struck = res.damage === 0 && this.back ? this.back : this.foe;
    this.hero.run();
    let ghostX = startX;
    await tweenAsync(this, {
      targets: this.hero,
      onUpdate: () => {
        // A powered hero charges in ahead of a golden trail.
        if (!powered || this.hero.x - ghostX < TRAIL_STEP) return;
        ghostX = this.hero.x;
        this.hero.rig?.afterimage();
      },
      x: struck.x - struck.strikeDistance,
      duration: 260,
      ease: 'Quad.in',
    });

    let landed = false;
    const land = () => {
      if (landed) return;
      landed = true;
      this.landBlow(res, powered);
    };
    const clip = strikeClip(res.action, powered);
    await this.hero.act(clip, (e) => {
      if (e === 'swing') sfx.play(clip === 'jab' ? 'swingLight' : 'swing', { vary: true });
      if (e === 'impact') {
        sfx.play(IMPACT_SOUND[clip], { vary: true });
        land();
        this.hero.rig?.setBladeGlow(false);
      }
    });
    land(); // in case the clip had no impact event
    this.hero.rig?.setBladeGlow(false);
    await this.thornsHurt(res);

    this.hero.face(-1);
    this.hero.run();
    await tweenAsync(this, { targets: this.hero, x: startX, duration: 300, ease: 'Quad.out' });
    this.hero.face(1);
    this.hero.idle();
  }

  /** The Sword hit thorns: they hurt the hero where he stands, or a block takes them. */
  private async thornsHurt(res: HeroActionResult): Promise<void> {
    if (res.thornDamage === 0 && !res.thornsBlocked) return;
    if (res.thornsBlocked) {
      sfx.play('block');
      this.hero.setShield(this.engine.blocks);
      this.floatText(this.hero.x, this.hero.y - 260, 'Blocked!', '#85c1e9', 40);
    }
    if (res.thornDamage > 0) {
      sfx.play('hurt', { vary: true });
      this.cameras.main.shake(150, 0.006);
      this.floatText(this.hero.x, this.hero.y - 220, `-${res.thornDamage}`, '#ff6b6b', 48);
      // The burn that follows this action has its own tick, so it is not shown yet.
      this.heroHud.setHp(this.engine.heroHp + res.burned);
    }
    this.sync();
    await this.hero.act(res.thornDamage > 0 ? 'hurt' : 'block');
  }

  /** Life drained from the hero flies to the foe as green sparks, and its health bar fills. */
  private drainLife(foe: Fighter, healed: number): void {
    const from = { x: this.hero.x, y: this.hero.y - 90 };
    for (let i = 0; i < 7; i++) {
      const spark = this.add.circle(from.x, from.y + (i % 3) * 22 - 22, 9, 0x8ee86b).setDepth(55);
      spark.setStrokeStyle(3, 0xe2ffd0);
      this.tweens.add({
        targets: spark,
        x: foe.x,
        y: foe.y - foe.figureHeight / 2,
        scale: 0.5,
        delay: i * 45,
        duration: 420,
        ease: 'Sine.in',
        onComplete: () => spark.destroy(),
      });
    }
    sfx.play('heal');
    this.floatText(foe.x, this.foeTextY, `+${healed}`, COLOR.heal, 44);
    const back = foe === this.back;
    const bar = back && this.backBar ? this.backBar : this.foeBar;
    bar.setValue(back ? this.engine.backFoeHp : this.engine.foeHp);
  }

  /** The hero's blow lands: the shake and burst, the foe's flinch, the numbers and the bars. */
  private landBlow(res: HeroActionResult, powered: boolean): void {
    const ultimate = res.action === 'ultimate';
    if (powered) {
      this.cameras.main.shake(ultimate ? 400 : 180, ultimate ? 0.02 : 0.008);
      void hapticTap(true);
    }
    if (powered && (res.damage > 0 || res.backDamage > 0)) {
      const target = res.damage === 0 && this.back ? this.back : this.foe;
      this.hitExplosion(target.x, this.foeTextY + 40, ultimate ? 1.8 : 1);
      hitStop(this, ultimate ? HIT_STOP_MS.ultimate : HIT_STOP_MS.normal);
    }
    if (res.damage > 0) {
      // A powered blow stops the action instead, with the foe solid in the burst.
      if (!powered) {
        this.foe.figure.setAlpha(0.4);
        this.time.delayedCall(90, () => this.foe.figure.setAlpha(1));
      }
      void this.foe.foeStruck();
      // Steel-coloured, with a clang, while armor takes the whole hit.
      const onArmor = res.armorDamage === res.damage;
      if (res.armorDamage > 0) sfx.play('block');
      this.floatText(
        this.foe.x,
        this.foeTextY,
        `${res.damage}`,
        onArmor ? COLOR.armor : powered ? COLOR.powered : COLOR.damage,
        ultimate ? 84 : powered ? 60 : 44,
      );
      // After a finishing blow the engine already holds the next foe, so its HP is not this one's.
      this.foeBar.setValue(res.foeDefeated ? 0 : this.engine.foeHp);
      this.foeBar.setArmor(res.foeDefeated ? 0 : this.engine.foeArmor);
    }
    if (res.backDamage > 0 && this.back && this.backBar) {
      const back = this.back;
      if (!powered) {
        back.figure.setAlpha(0.4);
        this.time.delayedCall(90, () => back.figure.setAlpha(1));
      }
      void back.foeStruck();
      if (res.backArmorDamage > 0) sfx.play('block');
      this.floatText(
        back.x,
        this.foeTextY,
        `${res.backDamage}`,
        res.backArmorDamage === res.backDamage
          ? COLOR.armor
          : powered
            ? COLOR.powered
            : COLOR.damage,
        powered ? 52 : 40,
      );
      // A stepped-up back foe is now the engine's front foe.
      const left = res.steppedUp ? this.engine.foeHp : this.engine.backFoeHp;
      const fell = res.backDefeated || (res.foeDefeated && !res.steppedUp);
      this.backBar.setValue(fell ? 0 : left);
      const armor = res.steppedUp ? this.engine.foeArmor : this.engine.backFoeArmor;
      this.backBar.setArmor(fell ? 0 : armor);
    }
    this.sync();
    // Whoever was hit rocks back: a blow at the back foe of a pair leaves the front one standing still.
    if (res.damage > 0)
      void tweenAsync(this, { targets: this.foe, x: this.foe.x + 24, duration: 70, yoyo: true });
    if (res.backDamage > 0 && this.back)
      void tweenAsync(this, { targets: this.back, x: this.back.x + 24, duration: 70, yoyo: true });
  }

  /**
   * The Shepherd's Sling: the hero stays put, whirls it and lets fly at the targeted foe. A right
   * answer's stone trails light and leaves the foe seeing stars.
   */
  private async slingShot(res: HeroActionResult, powered: boolean): Promise<void> {
    const target = res.damage === 0 && this.back ? this.back : this.foe;
    const rig = this.hero.rig!;
    const from = (p: Point): Point => ({ x: this.hero.x + p.x, y: this.hero.y + p.y });
    rig.setBladeGlow(false); // the light goes into the stone
    const land = () => {
      sfx.play('slingHit', { vary: true });
      // A broken charge goes out before the foe flinches, so it flinches in its plain look.
      if (res.stun === 'stunned') target.breakCharge();
      this.landBlow(res, powered);
      if (!res.stun) return;
      sfx.play('stunned');
      target.setDizzy(true, this.debug.freeze);
      this.floatText(
        target.x,
        target.y - target.figureHeight * 0.45, // on its body, clear of its health bar and stars
        res.stun === 'stunned' ? 'Stunned!' : 'Weakened!',
        COLOR.powered,
        36,
      );
    };
    let stopWhirl: (() => void) | undefined;
    let flight: Promise<void> | undefined;
    const loose = () => {
      if (flight) return;
      stopWhirl?.();
      sfx.play('swing', { vary: true });
      // The hit lands as the stone arrives, while the hero is still following through.
      flight = flyStone(
        this,
        from(rig.slingRelease),
        { x: target.x, y: target.y - target.figureHeight * 0.55 },
        powered,
      ).then(land);
    };
    await this.hero.act('sling', (e) => {
      if (e === 'swing') {
        sfx.play('slingWhirl');
        stopWhirl = whirlSling(this, () => from(rig.slingHand), rig.slingLift);
      }
      if (e === 'release') loose();
    });
    loose(); // in case the clip had no release event
    await flight;
  }

  /** Stars circle the heads of the foes the Sling's stun is still on. */
  private refreshDizzy(): void {
    const dizzy = (s: StunState) => s === 'stunned' || s === 'weakened';
    this.foe.setDizzy(dizzy(this.engine.stun), this.debug.freeze);
    this.back?.setDizzy(dizzy(this.engine.backStun), this.debug.freeze);
  }

  /** An attack is `blowMs` from landing: shows the ring, unless the Shield will stop the blow. */
  private async raiseBlockRing(blowMs: number): Promise<void> {
    if (this.engine.blocks > 0) return;
    const learning = !progress.save.blockLearned;
    const { holdMs, delayMs, leadMs } = timeRing(blowMs, learning);
    const pause = (duration: number) =>
      new Promise<void>((resolve) =>
        this.tweens.addCounter({ duration, onComplete: () => resolve() }),
      );
    const show = () => {
      this.blockRing = new BlockRing(this, this.hero.x, this.hero.y - 95, leadMs, learning);
      if (this.debug.autoBlock) this.setGuard(this.debug.autoBlock);
      this.sync();
    };
    if (delayMs > 0) void pause(delayMs).then(show);
    else show();
    if (holdMs > 0) await pause(holdMs);
  }

  /** A tap anywhere while the ring is up is the one try at blocking this attack. */
  private onBlockTap(_p: Phaser.Input.Pointer, over: Phaser.GameObjects.GameObject[]): void {
    // Not taps on the Leave button or its prompt (whose buttons are already gone once tapped).
    if (!this.blockRing || this.leaveConfirm || over.some((o) => !o.active)) return;
    const offset = this.blockRing.tap();
    if (offset === null) return;
    const grade = gradeBlock(offset, progress.save.settings.easyBlock);
    if (grade === 'none')
      this.floatText(this.hero.x, this.hero.y - 230, 'Too soon!', '#ffffff', 36);
    this.setGuard(grade);
  }

  private setGuard(grade: BlockGrade): void {
    this.guard = grade;
    if (grade !== 'none') void hapticTap(grade === 'perfect');
    this.sync();
  }

  /**
   * Plays the foe's turn and returns what it did. The engine resolves an attack only as the blow
   * lands, once any tap is in.
   */
  private async playEnemy(): Promise<EnemyTurnResult> {
    // The foe walks up to the hero, attacks there (the blow lands on the attack's impact frame),
    // then walks back to its spot.
    const back = this.engine.nextAttacker === 'back';
    const attacker = back && this.back ? this.back : this.foe;
    const move = back ? this.engine.backNextMove : this.engine.nextMove;
    if (move === 'charge') {
      const res = this.engine.enemyTurn();
      sfx.play('foeCharge');
      await attacker.foePowerUp();
      this.placeFoeBar(); // clear of a body that has swelled up
      this.sync();
      return res;
    }
    if (move === 'stunned') {
      const res = this.engine.enemyTurn();
      sfx.play('stunned');
      const y = attacker.y - attacker.figureHeight * 0.45;
      this.floatText(attacker.x, y, 'Misses its turn!', COLOR.powered, 32);
      await attacker.sway();
      this.refreshDizzy();
      this.placeFoeBar(); // a broken charge may have left it smaller
      this.sync();
      return res;
    }
    const strike = move === 'strike';
    this.guard = 'none';
    let landed: EnemyTurnResult | undefined;
    const aim = (blowMs: number) => this.raiseBlockRing(blowMs);
    const startX = attacker.x;
    const strikeX = Math.min(startX, this.hero.x + attacker.attackDistance);
    this.foeStrikeGap = Math.round(strikeX - this.hero.x);
    const cry = () => {
      const voice = attacker.spriteId ? FOE_SOUNDS[attacker.spriteId]?.attack : undefined;
      if (voice) sfx.playSample(voice.name, voice.url, { vary: true });
      else sfx.play(foeVoice(attacker.spriteId), { vary: true });
    };
    const hit = () => {
      const res = this.engine.enemyTurn(this.guard);
      landed = res;
      const tapped = res.guard !== 'none';
      if (!res.blocked) this.guards.push(res.guard);
      void this.blockRing?.close(tapped);
      this.blockRing = undefined;
      if (tapped) progress.update(markBlockLearned);
      attacker.setCharged(false);
      this.refreshDizzy(); // a weakened boss's stars go with the hit they softened
      if (strike) sfx.play('foeStrike');
      if (res.blocked) {
        this.floatText(this.hero.x, this.hero.y - 230, 'Blocked!', '#85c1e9', 40);
        this.hero.setShield(this.engine.blocks);
        sfx.play('block');
        void this.hero.act('block');
      } else {
        if (tapped) {
          const perfect = res.guard === 'perfect';
          this.floatText(
            this.hero.x,
            this.hero.y - 290,
            perfect ? 'Perfect block!' : 'Good block!',
            perfect ? '#ffd34d' : '#85c1e9',
            perfect ? 48 : 40,
          );
        }
        sfx.play(tapped ? 'block' : 'hurt', { vary: true });
        void this.hero.act(tapped ? 'block' : 'hurt');
        this.cameras.main.shake(strike ? 300 : 150, strike ? 0.014 : 0.006);
        this.floatText(
          this.hero.x,
          this.hero.y - 220,
          `-${res.damage}`,
          '#ff6b6b',
          strike ? 72 : 48,
        );
        this.heroHud.setHp(this.engine.heroHp);
        if (res.burning) {
          sfx.play('burn');
          this.heroHud.setBurn(this.engine.burnTicks);
        }
        if (res.healed > 0) this.drainLife(attacker, res.healed);
      }
      this.sync();
    };
    if (strike && attacker.foeSprite?.hasHeavy) {
      // Its health bar steps aside, so nothing hides the attack.
      const bar = attacker === this.back && this.backBar ? this.backBar : this.foeBar;
      this.tweens.add({ targets: bar, alpha: 0, duration: 180 });
      cry();
      await attacker.foeHeavy({ x: this.hero.x + 10, y: this.hero.y - 90 }, hit, aim);
      this.placeFoeBar();
      this.tweens.add({ targets: bar, alpha: 1, duration: 180 });
    } else if (attacker.foeSprite?.beamOffset) {
      cry();
      await attacker.foeBeam({ x: this.hero.x + 10, y: this.hero.y - 90 }, hit, aim);
    } else {
      if (attacker.foeSprite?.charges) {
        cry();
        await attacker.foeCharge(strikeX, hit, aim);
      } else {
        attacker.foeMove(-1);
        await tweenAsync(this, {
          targets: attacker,
          x: strikeX,
          duration: Math.max(240, Math.abs(startX - strikeX) * 0.75),
          ease: 'Sine.inOut',
        });
        attacker.foeStop();
        // A charged blow is always its main attack; an ordinary one may be its second.
        const blow = strike ? 'attack' : nextBlow(this.lookRng, this.lastBlow.get(attacker));
        this.lastBlow.set(attacker, blow);
        await aim(attacker.strikeMs(blow));
        cry();
        await attacker.foeStrike(hit, blow);
      }
      attacker.foeMove(1);
      await tweenAsync(this, {
        targets: attacker,
        x: startX,
        duration: Math.max(260, Math.abs(startX - strikeX) * 0.85),
        ease: 'Sine.inOut',
      });
      attacker.foeStop();
    }
    this.sync();
    if (!landed) throw new Error('The attack ended without a blow');
    return landed;
  }

  private async foeDefeated(foe: Fighter = this.foe): Promise<void> {
    sfx.play('foeDefeat');
    foe.setCharged(false);
    this.tweens.killTweensOf(foe.figure);
    if (foe.foeSprite) {
      // Sprite foes have their own defeat frames; when they end nothing is left: the last frame
      // (a puddle, a wisp of smoke), the shadow and the health bar all go at once.
      await foe.foeAct('death');
      foe.setVisible(false);
    } else {
      await tweenAsync(this, { targets: foe, alpha: 0, y: foe.y - 40, duration: 450 });
    }
    if (foe === this.foe) this.foeBar.setVisible(false);
  }

  /** The back foe of a pair falls (a sweep got it); its bar goes with it. */
  private async backDefeated(): Promise<void> {
    const back = this.back;
    if (!back) return;
    this.back = undefined;
    await this.foeDefeated(back);
    back.destroy();
    this.backBar?.destroy();
    this.backBar = undefined;
    this.refreshTargeting();
  }

  /** The front foe of a pair falls and the other one steps up to take its place. */
  private async stepUp(): Promise<void> {
    const next = this.back;
    const nextBar = this.backBar;
    if (!next || !nextBar) return;
    await this.foeDefeated();
    this.foe.destroy();
    this.foeBar.destroy();
    this.foe = next;
    this.foeBar = nextBar;
    this.back = undefined;
    this.backBar = undefined;
    this.refreshDizzy();
    await tweenAsync(this, {
      targets: [this.foe, this.foeBar],
      x: this.frontX,
      duration: 380,
      ease: 'Sine.inOut',
    });
    this.placeFoeBar();
    this.sync();
  }

  /**
   * Between fights the next part of the passage is read: the battle sleeps while the reading
   * scene runs, then wakes with the energy from that reading's orbs. Health and faith carry on.
   */
  private async readNextSection(): Promise<void> {
    const cam = this.cameras.main;
    cam.fadeOut(300, 5, 3, 13);
    await new Promise<void>((r) => cam.once('camerafadeoutcomplete', () => r()));
    const gained = await new Promise<{ energy: number; heal: number }>((resolve) => {
      this.events.once('wake', (_sys: unknown, data?: { energy?: number; heal?: number }) =>
        resolve({ energy: data?.energy ?? 0, heal: data?.heal ?? 0 }),
      );
      this.registry.set('readingSection', this.engine.waveIndex);
      this.registry.set('carriedEnergy', this.engine.energy);
      this.scene.run('scripture');
      this.scene.sleep();
    });
    updateTestState({ ready: true, scene: 'battle', scripture: null });
    if (!this.debug.freeze) this.hero.idle(); // out of the cheer from the last fight
    cam.fadeIn(300, 5, 3, 13);
    this.engine.addEnergy(gained.energy);
    const healed = gained.heal > 0 ? this.engine.heal(gained.heal) : 0;
    if (healed > 0) {
      this.heroHud.setHp(this.engine.heroHp);
      this.floatText(this.hero.x, this.hero.y - 220, `+${healed}`, COLOR.heal, 44);
    }
    this.hero.setShield(this.engine.blocks); // Guarding may have raised one for this fight
    this.drawFaith();
    this.dealDeck();
    this.actionBar.refresh(this.engine, false);
  }

  private async spawnNextFoe(): Promise<void> {
    const spec = this.engine.foe as EncounterFoe;
    this.foe.destroy();
    this.foe = this.makeFoe(spec);
    this.buildBack();
    this.foe.setPosition(this.frontX, this.groundY).setAlpha(0);
    this.back?.setPosition(this.backX, this.groundY).setAlpha(0);
    this.children.moveBelow(this.foe, this.foeBar);
    this.foeBar.reset(spec.name, spec.maxHp, this.engine.armorOf(spec));
    this.foeBar.setVisible(true);
    this.placeFoeBar();
    if (!this.debug.freeze) this.foe.idle();
    this.drawWaves();
    sfx.play('wave');
    const back = this.engine.backFoe;
    const who = !back
      ? spec.name
      : back.name === spec.name
        ? `${spec.name} ×2`
        : `${spec.name} & ${back.name}`;
    await this.banner(`Wave ${this.engine.waveIndex + 1} · ${who}`);
    await tweenAsync(this, {
      targets: [this.foe, this.back].filter(Boolean),
      alpha: 1,
      duration: 300,
    });
  }

  /**
   * The angel descends, presents newly earned armor with a short word, and the item flies to the
   * hero. Tap Continue (auto-continues under ?autoAnswer).
   */
  private async presentArmor(unlock: SpecialId | 'ultimate'): Promise<void> {
    const { width: W, height: H } = this.scale.gameSize;
    this.gift = unlock;
    sfx.play('ultimate');

    const dim = this.add
      .rectangle(0, 0, W, H, 0x05030d, 0)
      .setOrigin(0)
      .setDepth(150)
      .setInteractive();
    const beam = addBeam(this, W * 0.5, {
      height: H,
      topHalf: 54,
      footHalf: 210,
      alphaTop: 0.6,
      alphaBottom: 0.1,
    })
      .setDepth(151)
      .setAlpha(0);
    const angel = new Angel(this, W * 0.5, -260, !this.debug.freeze).setDepth(152);
    // The angel holds the real item (smaller than life) with a soft glow behind it.
    const glow = addGlow(this, 0, 6, 190, 0.75, { rgb: GOLD_RGB });
    const item = this.add.container(0, 4, [glow, itemSprite(this, unlock)]).setScale(0.55);
    angel.hands.add(item);
    stopTweensOnDestroy(item, glow);
    if (!this.debug.freeze) {
      this.tweens.add({
        targets: glow,
        scale: glow.scale * 1.25,
        alpha: 0.3,
        duration: 700,
        yoyo: true,
        repeat: -1,
      });
    }

    await Promise.all([
      tweenAsync(this, { targets: dim, fillAlpha: 0.55, duration: 400 }),
      tweenAsync(this, { targets: beam, alpha: 1, duration: 500 }),
      tweenAsync(this, { targets: angel, y: H * 0.66, duration: 900, ease: 'Sine.out' }),
    ]);
    sfx.play('shield');

    // Speech bubble with the angel's word; the page after the gift explains the armor.
    const bw = Math.min(W - 80, 620);
    const line = this.add
      .text(0, 0, `“${ANGEL_LINES[unlock]}”`, {
        fontFamily: FONT_TITLE,
        fontSize: '26px',
        fontStyle: 'italic',
        color: COLOR.ink,
        align: 'center',
        wordWrap: { width: bw - 100, useAdvancedWrap: true },
      })
      .setOrigin(0.5, 0);
    // A heading with the hero's name over the angel's words (shown only: her line is recorded).
    const tag = this.add
      .text(0, 0, heroNameLine(this, 'armorFor', 'armor'), {
        fontFamily: FONT_TITLE,
        fontSize: '24px',
        fontStyle: 'bold',
        color: '#b07d00',
      })
      .setOrigin(0.5, 0);
    line.setY(tag.height + 6);
    const bh = line.y + line.height + 64;
    const bubbleBg = panelBox(this, 0, bh / 2 - 32, bw, bh);
    const bubble = this.add
      .container(W / 2, this.insets.top + 48, [bubbleBg, tag, line])
      .setDepth(153)
      .setAlpha(0);
    await tweenAsync(this, { targets: bubble, alpha: 1, duration: 300 });
    // The angel speaks her line aloud (recorded voice; the device voice if there is no clip).
    const settings = progress.save.settings;
    const voice = createNarration({
      enabled: settings.narration && !this.debug.narrationOff && !this.debug.fast,
      wait: (ms) => wait(this, ms),
      rate: READING_SPEEDS[settings.readingSpeed],
    });
    const spoken = ANGEL_LINES[unlock]!;
    void voice.speak(spoken, angelClip(spoken));

    await new Promise<void>((resolve) => {
      this.giftContinue = new Button(
        this,
        W - this.insets.right - 140,
        H - this.insets.bottom - 70,
        {
          width: 220,
          height: 80,
          radius: 40,
          label: 'Receive',
          fontSize: 28,
          fill: COLOR.correct,
          onTap: () => resolve(),
        },
      ).setDepth(154);
      this.sync();
      if (this.debug.autoAnswer) this.time.delayedCall(900, resolve);
    });
    this.giftContinue?.destroy();
    this.giftContinue = undefined;
    voice.stop();

    // The gift flies to the hero; the angel rises away.
    const m = item.getWorldTransformMatrix();
    angel.hands.remove(item);
    item.setPosition(m.tx, m.ty).setDepth(155);
    this.add.existing(item);
    sfx.play('poweredUp');
    void this.hero.act('cast');
    await tweenAsync(this, {
      targets: item,
      x: this.hero.x,
      y: this.hero.y - 120,
      scale: 0.2,
      duration: 600,
      ease: 'Cubic.in',
    });
    item.destroy();
    await Promise.all([
      tweenAsync(this, { targets: angel, y: -300, duration: 800, ease: 'Sine.in' }),
      tweenAsync(this, { targets: [bubble, beam], alpha: 0, duration: 500 }),
    ]);
    for (const o of [angel, bubble, beam]) o.destroy();

    // A page about the new armor, then back to the battle's end.
    const page = this.add.container(0, 0).setDepth(156).setAlpha(0);
    await new Promise<void>((resolve) => {
      this.armorPage = new ArmorPage(this, unlock, this.insets, () => resolve());
      page.add(this.armorPage);
      // Taps count only once the page has faded in (the Receive tap must not skip it).
      const button = this.armorPage.continueButton.setEnabled(false);
      void tweenAsync(this, { targets: page, alpha: 1, duration: 400 }).then(() =>
        button.setEnabled(true),
      );
      sfx.play('shield');
      this.sync();
      if (this.debug.autoAnswer) this.time.delayedCall(1500, resolve);
    });
    this.armorPage = undefined;
    await Promise.all([
      tweenAsync(this, { targets: page, alpha: 0, duration: 250 }),
      tweenAsync(this, { targets: dim, fillAlpha: 0, duration: 400 }),
    ]);
    for (const o of [page, dim]) o.destroy();
    this.gift = null;
    this.sync();
  }

  /**
   * The hero has fallen (docs/DESIGN.md §2.2): the HUD fades, the camera zooms in on the hero, and
   * ReviveScene darkens everything but a beam of light from the sky while the player prays. The
   * hero rises at full life and the game returns to the map. Nothing is lost.
   */
  private async fallAndPray(): Promise<void> {
    this.reviving = true;
    // The next try at this passage rolls differently.
    this.registry.set('attempt', ((this.registry.get('attempt') as number | undefined) ?? 0) + 1);
    this.actionBar.refresh(this.engine, false);
    this.closeLeaveConfirm();
    this.leaveButton.setVisible(false);
    sfx.play('defeat');
    this.sync();

    const hud = [
      this.heroHud,
      this.actionBar,
      this.foeBar,
      this.backBar,
      this.wavePips,
      this.targetMarker,
    ].filter((o) => o !== undefined);
    void tweenAsync(this, { targets: hud, alpha: 0, duration: 400 });

    // The standing hero fills about half the screen height, a little left of centre, so the
    // prayer has room on the right.
    const { width: W, height: H } = this.scale.gameSize;
    const figure = this.hero.figureHeight;
    const zoom = Phaser.Math.Clamp((H * 0.5) / figure, 1.3, 3);
    const heroScreenX = W * 0.3;
    const focusX = this.hero.x + (W / 2 - heroScreenX) / zoom;
    const focusY = this.groundY - figure / 2;
    await tweenAsync(this, {
      targets: this.cameras.main,
      zoom,
      scrollX: focusX - W / 2,
      scrollY: focusY - H / 2,
      duration: 1400,
      ease: 'Sine.inOut',
    });

    const data: ReviveData = {
      heroX: heroScreenX,
      heroTop: H / 2 - (figure * zoom) / 2,
      heroFeet: H / 2 + (figure * zoom) / 2,
      autoPray: this.debug.autoAnswer !== undefined,
      angel: {
        enabled: progress.save.settings.narration && !this.debug.narrationOff && !this.debug.fast,
        rate: READING_SPEEDS[progress.save.settings.readingSpeed],
      },
      onPrayed: async () => {
        this.engine.revive();
        this.heroHud.setHp(this.engine.heroHp);
        sfx.play('heal');
        this.sync();
        await this.hero.act('victory');
        this.sync();
      },
    };
    this.scene.launch('revive', data);
  }

  /** The win: any blessing stone and armor first, then the panel with stars and the way on. */
  private async showResult(): Promise<void> {
    this.actionBar.refresh(this.engine, false);
    this.closeLeaveConfirm();
    this.leaveButton.setVisible(false);
    const next = nextEncounter(this.encounter.id);
    // Where paths split, the player picks the next one on the map.
    const atFork = childrenOf(this.encounter.id).length > 1;
    const firstWin = !(this.encounter.id in progress.save.completed);
    let result!: ReturnType<typeof recordVictory>;
    progress.update(
      (s) => (result = recordVictory(s, this.encounter.id, this.correct, this.asked)).save,
    );
    // A first win awards the passage's blessing; it goes straight into a free slot of its item.
    if (firstWin) progress.update((s) => autoSetOnFirstWin(s, RUNE_SOURCES, this.encounter.id));
    const goNext = () => {
      if (next) {
        this.registry.set('encounterId', next.id);
        this.registry.remove('collectedEnergy');
      }
      this.scene.start('scripture');
    };
    // The blessing stone the last foe left: the player taps it to see the blessing.
    if (this.stone) await this.pickUpStone(this.stone);
    // First win of a passage that awards armor: the angel presents it.
    if (firstWin && this.encounter.unlocks) await this.presentArmor(this.encounter.unlocks);
    sfx.play('victory');
    this.result = new ResultPanel(
      this,
      true,
      {
        correct: this.correct,
        asked: this.asked,
        stars: result.stars,
        newBest: result.newBest,
      },
      atFork
        ? { label: 'Choose your path', onTap: () => this.scene.start('map') }
        : { label: next ? 'Next passage' : 'Play again', onTap: goNext },
      { label: 'Passages', onTap: () => this.scene.start('map') },
    );
    await this.result.appear();
    this.winSettled = true;
    this.sync();
  }

  /** The blessing or Forge recipe a win of this passage awards, if it is the first win; else null. */
  private firstWinReward(): StoneContent | null {
    if (this.encounter.id in progress.save.completed) return null;
    if (this.encounter.rune) return { kind: 'blessing', rune: this.encounter.rune };
    if (this.encounter.recipe) return { kind: 'recipe', recipe: this.encounter.recipe };
    return null;
  }

  /** The stone falls where the last foe stood; the battle controls step aside. */
  private async dropStone(reward: StoneContent): Promise<void> {
    this.actionBar.refresh(this.engine, false);
    this.closeLeaveConfirm();
    this.leaveButton.setVisible(false);
    this.stone = new BlessingStone(this, this.frontX, this.groundY, reward, !this.debug.freeze);
    this.sync();
    await this.stone.drop();
    sfx.play('orbSpawn');
    this.sync();
  }

  /**
   * Waits for the stone to be tapped (by itself 2.5 s after the hint under ?autoAnswer, so tests
   * can still tap it), lifts the gem to the middle of the screen and opens the blessing card
   * there; the card closes by itself after a few seconds.
   */
  private async pickUpStone(stone: BlessingStone): Promise<void> {
    stone.once('hint', () => this.sync());
    await stone.waitForTap(this.debug.autoAnswer ? STONE_HINT_MS + 2500 : undefined);
    void hapticTap();
    sfx.play('orbCollect');
    this.stone = undefined;
    this.sync();
    await stone.pickUp();
    sfx.play('poweredUp');
    this.blessing = stone.key;
    const c = stone.content;
    this.blessingCard = new BlessingCard(
      this,
      c.kind === 'recipe' ? { recipe: c.recipe } : stone.rune!,
    );
    this.sync();
    await this.blessingCard.appear();
    await wait(this, BLESSING_CARD_MS);
    const card = this.blessingCard;
    this.blessingCard = undefined;
    this.blessing = null;
    this.sync();
    await card?.disappear();
  }

  private async banner(text: string, color = '#ffffff', hold = 600): Promise<void> {
    const { width: W, height: H } = this.scale.gameSize;
    const t = this.add
      .text(W / 2, H * 0.3, text, {
        fontFamily: FONT_TITLE,
        fontSize: '52px',
        fontStyle: 'bold',
        color,
        stroke: '#000000',
        strokeThickness: 8,
      })
      .setOrigin(0.5)
      .setDepth(50)
      .setAlpha(0)
      .setScale(0.7);
    await tweenAsync(this, { targets: t, alpha: 1, scale: 1, duration: 220, ease: 'Back.out' });
    await wait(this, hold);
    await tweenAsync(this, { targets: t, alpha: 0, duration: 200 });
    t.destroy();
  }

  private floatText(x: number, y: number, text: string, color: string, size: number): void {
    const t = this.add
      .text(x, y, text, {
        fontFamily: FONT_UI,
        fontSize: `${size}px`,
        fontStyle: 'bold',
        color,
        stroke: '#000000',
        strokeThickness: 6,
      })
      .setOrigin(0.5)
      .setDepth(60);
    this.tweens.add({
      targets: t,
      y: y - 70,
      alpha: 0,
      duration: 1100,
      ease: 'Quad.out',
      onComplete: () => t.destroy(),
    });
  }

  // ── Test hooks ─────────────────────────────────────────────────────────────

  private sync(): void {
    const e = this.engine;
    if (!e) return;
    const targets: Record<string, { x: number; y: number }> = {};
    const center = (o: Phaser.GameObjects.Container) => {
      const b = o.getBounds();
      return { x: Math.round(b.centerX), y: Math.round(b.centerY) };
    };
    for (const [id, b] of this.actionBar.buttons) {
      if (b.visible) targets[`action:${id}`] = center(b);
    }
    this.card?.answerButtons.forEach((b, i) => (targets[`answer:${i}`] = center(b)));
    if (this.card?.continueButton) targets['continue'] = center(this.card.continueButton);
    if (this.card?.confirmButton) targets['confirm'] = center(this.card.confirmButton);
    if (this.habitCard) targets['habit-continue'] = center(this.habitCard.card.button);
    if (this.moveBadge.visible) targets['next-move'] = center(this.moveBadge);
    if (this.backMoveBadge.visible) targets['next-move-back'] = center(this.backMoveBadge);
    if (this.thornBadge.visible) targets['thorns'] = center(this.thornBadge);
    if (this.targetZones.length === 2) {
      targets['foe:front'] = {
        x: Math.round(this.targetZones[0]!.x),
        y: Math.round(this.targetZones[0]!.y),
      };
      targets['foe:back'] = {
        x: Math.round(this.targetZones[1]!.x),
        y: Math.round(this.targetZones[1]!.y),
      };
    }
    if (this.giftContinue) targets['gift-continue'] = center(this.giftContinue);
    if (this.armorPage) targets['armor-continue'] = center(this.armorPage.continueButton);
    if (this.blockRing?.waiting) targets['block'] = center(this.blockRing);
    if (this.leaveButton.visible) targets['leave'] = center(this.leaveButton);
    if (this.leaveConfirm) {
      targets['leave-confirm'] = center(this.leaveConfirm.leave);
      targets['leave-stay'] = center(this.leaveConfirm.stay);
    }
    if (this.stone) {
      const b = this.stone.hit.getBounds();
      targets['blessing-stone'] = { x: Math.round(b.centerX), y: Math.round(b.centerY) };
    }
    if (this.result?.visible) {
      targets['primary'] = center(this.result.primaryButton);
      targets['secondary'] = center(this.result.secondaryButton);
    }

    const { width, height } = this.scale.gameSize;
    updateTestState({
      busy: this.busy,
      gameWidth: width,
      gameHeight: height,
      // While the prayer runs, its scene owns the tap targets.
      ...(this.reviving ? {} : { targets }),
      battle: {
        encounter: this.encounter.id,
        phase: e.phase,
        wave: e.waveIndex,
        waveCount: e.waveCount,
        heroHp: e.heroHp,
        heroMaxHp: e.heroMaxHp,
        foeId: e.foe.id,
        foeSprite: (e.foe as EncounterFoe).sprite ?? null,
        foeAnims: this.foe.foeAnimHistory,
        foeStrikeGap: this.foeStrikeGap,
        foeHp: e.foeHp,
        foeBarHp: this.foeBar.value,
        backFoeId: e.backFoe?.id ?? null,
        backFoeHp: e.backFoeHp,
        nextMove: e.nextMove,
        backNextMove: e.backNextMove,
        foeArmor: e.foeArmor,
        backFoeArmor: e.backFoeArmor,
        thornWarning: this.actionBar.warnsOfThorns,
        moveBadges: [this.moveBadge, this.backMoveBadge].filter((b) => b.visible).length,
        burnTicks: e.burnTicks,
        stun: e.stun,
        backStun: e.backStun,
        habitCard: this.habitCard?.title ?? null,
        target: e.target,
        faith: e.faith,
        blocks: e.blocks,
        blockRing: this.blockRing?.waiting ?? false,
        guards: this.guards.concat(),
        available: this.busy ? [] : e.availableActions(),
        unlocked: e.specialsAvailable.concat(),
        energy: e.energy,
        gift: this.gift,
        blessing: this.blessing,
        stone: this.stone ? { rune: this.stone.key, hint: this.stone.hintShown } : null,
        winSettled: this.winSettled,
        ultimateUnlocked: e.ultimateUnlocked,
        question: this.question
          ? {
              id: this.question.id,
              answerIndex: this.question.answerIndex,
              choices: this.question.choices.length,
              selected: this.card?.selected ?? null,
            }
          : null,
        feedback: this.feedback,
        result: e.phase === 'VICTORY' || e.phase === 'DEFEAT' ? e.phase : null,
        asked: this.asked,
        correct: this.correct,
        heroAnims: this.hero.animHistory,
        powerUps: this.powerUps,
        spoken: this.spoken.concat(),
      },
    });
  }
}
