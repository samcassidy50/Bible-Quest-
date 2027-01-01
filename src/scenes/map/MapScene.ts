import Phaser from 'phaser';
import { buttonBox, panelBox } from '../ui/pixelUi';

/** Parchment tint for the name plates. */
const PLATE = 0xfff0c8;
import { LEFT_OUT_BOOKS } from '../../config';
import { ENCOUNTERS, getTrial, isBuilt, RUNE_SOURCES } from '../../content';
import type { DebugParams } from '../../core/debugParams';
import { unlockAllOn } from '../quickTest';
import {
  childrenOf,
  choosingPath,
  focusNode,
  mapNode,
  mapUnlocked,
  newlyRevealed,
  nodeStates,
  nodesOn,
  parentOf,
  revealsToAnimate,
  signpostsOn,
  startMap,
  trailPath,
  trialPath,
  trialStates,
  TRIAL_NODES,
  unlockedMaps,
  worldMap,
  WORLD_H,
  type MapId,
  type MapNode,
  type NodeState,
  type TrialNode,
  type WorldMap,
} from '../../core/map/worldMap';
import { markSeenOnMap, totalStars } from '../../core/progress/progress';
import { newRecipes, runesToSet } from '../../core/progress/runes';
import { newCards } from '../../core/progress/storyCards';
import { pulseGlow } from '../ui/pulseGlow';
import { onTap } from '../ui/tap';
import { progress } from '../../services/progress';
import { readSafeAreaInsets, toGameInsets, type Insets } from '../../services/safeArea';
import { sfx } from '../../services/sfx';
import { recordNameShown, updateTestState } from '../../services/testHooks';
import { HERO_SCALE, HeroSprite } from '../hero/HeroSprite';
import { currentHeroName } from '../hero/heroName';
import { Button } from '../ui/Button';
import { FONT_HEADING, FONT_READ, tweenAsync, wait } from '../util';
import { caveMouth, drawMapArt, loadMapArt } from './mapArt';
import { dashedPath, pointAlong } from '../../core/map/roads';

const INK = 0x3a2410;
const INK_TEXT = '#4a2e14';
/** Trails: dark brown ink dashes, like the rest of the parchment map. */
const TRAIL = 0x5a3a1a;
/** Below the painted map, on screens taller than it (the art is painted 1000px tall). */
const MAP_EDGE = 0x2c2118;
/** A location's medallion radius, and where its name plate sits below it. */
const MEDALLION = 17;
const PLATE_Y = 35;
/** The hero stands this far left of a location so its medallion stays visible. */
const HERO_OFFSET_X = 52;

/**
 * Pins an object and everything inside it to the screen. Phaser hit-tests each child with its
 * own scroll factor, so pinning only the container would leave buttons' tap areas sliding with
 * the map when it is panned.
 */
function pinToScreen(o: Phaser.GameObjects.GameObject): void {
  (o as Partial<Phaser.GameObjects.Components.ScrollFactor>).setScrollFactor?.(0);
  if (o instanceof Phaser.GameObjects.Container) o.list.forEach(pinToScreen);
}

/** Draws trail dashes in ink. */
function drawPath(
  g: Phaser.GameObjects.Graphics,
  dashes: [number, number, number, number][],
  width: number,
): void {
  g.lineStyle(width, TRAIL, 0.9);
  for (const [x1, y1, x2, y2] of dashes) g.lineBetween(x1, y1, x2, y2);
}

interface Marker {
  node: MapNode;
  state: NodeState;
  c: Phaser.GameObjects.Container;
}

/**
 * Passage select as an original parchment map (docs/DESIGN.md §2.5). Only won and playable
 * locations are shown; winning a passage reveals the next one with a trail that draws itself
 * and the hero walking along it. At a fork both paths appear and a sign asks the player to
 * choose one. Drag to pan; tap a location for its card.
 *
 * There is one map per part of the story (core/map/worldMap.ts). A later map opens when a
 * location on an earlier one is won: a signpost appears there, and a button at the top left
 * switches between the maps the player has opened (a list once there are three). The shown map is kept in the registry
 * (`mapId`), so coming back from a passage returns to its map.
 */
export class MapScene extends Phaser.Scene {
  /** The Equipment button glows: a Forge recipe was found and not yet seen at the Forge. */
  private equipmentGlow = false;
  private cardsGlow = false;
  private debug!: DebugParams;
  private mapId: MapId = 'genesis';
  private world!: WorldMap;
  private signposts = new Map<MapId, Phaser.GameObjects.Container>();
  private insets: Insets = { top: 0, right: 0, bottom: 0, left: 0 };
  private markers = new Map<string, Marker>();
  /** Side caves (Cave Run trials) shown on this map. */
  private caves = new Map<string, Phaser.GameObjects.Container>();
  private trails = new Map<string, Phaser.GameObjects.Graphics>();
  private choiceSign?: Phaser.GameObjects.Container;
  private hero!: HeroSprite;
  private card?: Phaser.GameObjects.Container;
  private cardId: string | null = null;
  private beginBtn?: Button;
  private hud: Phaser.GameObjects.GameObject[] = [];
  private menu = new Map<string, Button>();
  /** The open list of maps, with its tap targets for tests. */
  private mapList?: {
    panel: Phaser.GameObjects.Container;
    targets: Record<string, { x: number; y: number }>;
  };
  private revealing = false;
  private drag = { down: false, moved: false, x: 0, scroll: 0 };

  constructor() {
    super('map');
  }

  /** Settles which map to show, so that only its art is loaded. */
  preload(): void {
    this.debug = this.registry.get('debug') as DebugParams;
    const save = progress.save;
    const unlockAll = this.unlockAll();
    const want = (this.registry.get('mapId') as MapId | undefined) ?? this.debug.map;
    this.mapId =
      want && mapUnlocked(save, want, unlockAll, LEFT_OUT_BOOKS)
        ? want
        : startMap(save, unlockAll, isBuilt, LEFT_OUT_BOOKS);
    this.registry.set('mapId', this.mapId);
    this.world = worldMap(this.mapId);
    loadMapArt(this, this.mapId);
  }

  create(): void {
    const timeScale = (this.registry.get('timeScale') as number | undefined) ?? 1;
    this.tweens.timeScale = timeScale;
    this.time.timeScale = timeScale;
    this.markers = new Map();
    this.caves = new Map();
    this.trails = new Map();
    this.choiceSign = undefined;
    this.menu = new Map();
    this.hud = [];
    this.card = undefined;
    this.cardId = null;
    this.mapList = undefined;
    this.revealing = false;
    this.signposts = new Map();

    const save = progress.save;
    const unlockAll = this.unlockAll();
    const nodes = nodesOn(this.mapId);

    const { width: W, height: H } = this.scale.gameSize;
    this.insets = toGameInsets(readSafeAreaInsets(), W, this.scale.displaySize.width);
    const mapH = Math.max(WORLD_H, H);
    this.cameras.main.setBounds(0, 0, this.world.width, mapH);

    const states = new Map(
      nodeStates(save, unlockAll, isBuilt, LEFT_OUT_BOOKS).map((s) => [s.id, s.state]),
    );
    // Animate a single reveal or the paths of one fork; big jumps (like ?unlockAll) just appear.
    const here = new Set(nodes.map((n) => n.id));
    const fresh = newlyRevealed(save, unlockAll, isBuilt, LEFT_OUT_BOOKS).filter((id) =>
      here.has(id),
    );
    const animate = revealsToAnimate(fresh);
    if (animate.length === 0 && fresh.length > 0) progress.update((s) => markSeenOnMap(s, fresh));

    this.drawMapArt(mapH);
    this.drawRegions();

    for (const node of nodes) {
      if (!node.after || states.get(node.id) === 'hidden') continue;
      const g = this.add.graphics();
      this.trails.set(node.id, g);
      if (!animate.includes(node.id)) this.drawTrail(g, node, 1);
    }
    for (const node of nodes) {
      const state = states.get(node.id)!;
      if (state === 'hidden') continue;
      const m = this.makeMarker(node, state);
      if (animate.includes(node.id)) m.c.setScale(0).setAlpha(0);
      this.markers.set(node.id, m);
    }

    this.drawCaves(unlockAll);

    // Hero stands at the furthest location (or, before a reveal, at the one before it).
    const focus = focusNode(save, unlockAll, this.mapId, isBuilt);
    const firstNew = animate.length > 0 ? mapNode(animate[0]!) : undefined;
    // A signpost to a map the player hasn't visited yet: the hero waits beside it.
    const newPost = signpostsOn(save, this.mapId, unlockAll, LEFT_OUT_BOOKS).find(
      (m) => !save.seenOnMap.includes(nodesOn(m.id)[0]!.id),
    );
    const start =
      (firstNew && parentOf(firstNew)) ??
      (newPost && !unlockAll ? mapNode(newPost.opensAfter!) : undefined) ??
      focus;
    this.hero = new HeroSprite(this, start.x - HERO_OFFSET_X, start.y + 12)
      .setScale(HERO_SCALE * 0.55)
      .setDepth(20);
    this.hero.loop('idle');
    this.centerOn(start.x);

    this.choiceSign = this.makeChoiceSign();
    this.choiceSign?.setAlpha(animate.length > 1 ? 0 : 1);
    for (const m of signpostsOn(save, this.mapId, unlockAll, LEFT_OUT_BOOKS)) this.makeSignpost(m);
    this.buildHud(W, H);
    this.setupDrag();

    updateTestState({
      ready: true,
      scene: 'map',
      battle: null,
      scripture: null,
      mapId: this.mapId,
    });
    this.sync();
    if (animate.length > 0) void this.playReveals(animate);
  }

  // ── Drawing ────────────────────────────────────────────────────────────────

  /** The parchment map (scripts/art/paint_map_smooth.py). */
  private drawMapArt(mapH: number): void {
    this.add.rectangle(0, 0, this.world.width, mapH, MAP_EDGE).setOrigin(0);
    drawMapArt(this, this.mapId);
  }

  private drawRegions(): void {
    for (const r of this.world.regions) {
      this.add
        .text(r.x, r.y, r.name, {
          fontFamily: FONT_READ,
          fontSize: '32px',
          fontStyle: 'bold',
          color: INK_TEXT,
        })
        .setOrigin(0.5)
        .setAlpha(0.6)
        .setLetterSpacing(8);
    }
  }

  private drawTrail(g: Phaser.GameObjects.Graphics, node: MapNode, progressK: number): void {
    g.clear();
    drawPath(g, dashedPath(trailPath(node), progressK), 5);
  }

  /** A signpost at the fork while the player has not started either path yet. */
  private makeChoiceSign(): Phaser.GameObjects.Container | undefined {
    const unlockAll = this.unlockAll();
    if (!choosingPath(progress.save, unlockAll, this.mapId)) return undefined;
    const fork = focusNode(progress.save, unlockAll, this.mapId);
    const names = childrenOf(fork.id)
      .map((k) => this.world.paths.find((p) => p.ids[0] === k.id)?.name)
      .filter((n): n is string => !!n);
    const title = this.add
      .text(0, -14, 'Choose your path', {
        fontFamily: FONT_READ,
        fontSize: '24px',
        fontStyle: 'bold',
        color: INK_TEXT,
      })
      .setOrigin(0.5);
    const sub = this.add
      .text(0, 16, names.join('  or  '), {
        fontFamily: FONT_READ,
        fontSize: '17px',
        color: '#6b4a22',
      })
      .setOrigin(0.5);
    const w = Math.max(title.width, sub.width) + 40;
    const plate = buttonBox(this, 0, 0, w, 74, PLATE);
    const post = this.add.rectangle(0, 58, 10, 50, 0x6b4a22).setStrokeStyle(2, INK);
    // Above the fork, clear of the hero who waits there and of the neighbouring name plates.
    return this.add.container(fork.x + 20, fork.y - 230, [post, plate, title, sub]).setDepth(15);
  }

  /**
   * A signpost to the next map, standing past the location that opens it. It bobs until the
   * player has visited that map.
   */
  private makeSignpost(to: WorldMap): void {
    const p = to.signpost!;
    const title = this.add
      .text(0, -12, `To ${to.short}`, {
        fontFamily: FONT_READ,
        fontSize: '22px',
        fontStyle: 'bold',
        color: INK_TEXT,
      })
      .setOrigin(0.5);
    const sub = this.add
      .text(0, 14, 'Tap to travel ▶', { fontFamily: FONT_READ, fontSize: '16px', color: '#6b4a22' })
      .setOrigin(0.5);
    const w = Math.max(title.width, sub.width) + 36;
    const plate = buttonBox(this, 0, 0, w, 66, PLATE);
    const post = this.add.rectangle(0, 56, 10, 48, 0x6b4a22).setStrokeStyle(2, INK);
    const hit = this.add.rectangle(0, 10, w, 110, 0x000000, 0).setInteractive();
    onTap(hit, () => {
      if (this.drag.moved || this.revealing) return;
      sfx.play('uiTap');
      this.switchTo(to.id);
    });
    const c = this.add.container(p.x, p.y, [post, plate, title, sub, hit]).setDepth(15);
    const first = nodesOn(to.id)[0]!;
    if (!progress.save.seenOnMap.includes(first.id) && !this.debug.freeze)
      this.tweens.add({ targets: c, y: p.y - 10, duration: 600, yoyo: true, repeat: -1 });
    this.signposts.set(to.id, c);
  }

  /** The list of open maps under the map button (three or more are open); a second tap closes it. */
  private toggleMapList(maps: readonly MapId[]): void {
    if (this.mapList) {
      this.closeMapList();
      return;
    }
    this.closeCard();
    const rows = maps.filter((m) => m !== this.mapId);
    const [w, rowH] = [280, 66];
    const h = rows.length * rowH + 24;
    const x = this.insets.left + 24 + w / 2;
    const y = this.insets.top + 80 + h / 2;
    const buttons = rows.map(
      (id, i) =>
        new Button(this, 0, -h / 2 + 12 + rowH * (i + 0.5), {
          width: w - 30,
          height: 54,
          radius: 27,
          label: worldMap(id).short,
          fontSize: 19,
          fontFamily: FONT_HEADING,
          fill: 0x6b4a22,
          onTap: () => this.switchTo(id),
        }),
    );
    // The list takes its own taps, so none reach the locations under it.
    const bg = panelBox(this, 0, 0, w, h).setInteractive();
    const panel = this.add.container(x, y, [bg, ...buttons]).setDepth(60);
    pinToScreen(panel);
    this.mapList = {
      panel,
      targets: Object.fromEntries(
        rows.map((id, i) => [`map:${id}`, { x, y: Math.round(y + buttons[i]!.y) }]),
      ),
    };
    this.sync();
  }

  private closeMapList(): void {
    if (!this.mapList) return;
    this.mapList.panel.destroy();
    this.mapList = undefined;
    this.sync();
  }

  private switchTo(id: MapId): void {
    this.registry.set('mapId', id);
    this.cameras.main.fadeOut(200, 27, 21, 48);
    this.cameras.main.once('camerafadeoutcomplete', () => this.scene.restart());
  }

  private unlockAll(): boolean {
    return this.debug.unlockAll || unlockAllOn();
  }

  private makeMarker(node: MapNode, state: NodeState): Marker {
    if (state === 'soon') return this.makeSoonMarker(node);
    const enc = ENCOUNTERS.find((e) => e.id === node.id)!;
    const c = this.add.container(node.x, node.y).setDepth(10);
    const glow = this.add.circle(0, 0, 27, 0xf4c95d, state === 'open' ? 0.5 : 0);
    const shadow = this.add.ellipse(2, 19, 36, 9, 0x000000, 0.25);
    const ring = this.add.circle(0, 0, MEDALLION, 0x7a5a2e).setStrokeStyle(3, INK);
    const inner = this.add.circle(0, 0, MEDALLION - 5, 0xf1dfb0).setStrokeStyle(2, 0xb08a4a);
    // TODO: revisit art inside the stops (the emoji glyphs were removed with the painted map).
    const label = this.add
      .text(0, PLATE_Y - 1, enc.title, {
        fontFamily: FONT_READ,
        fontSize: '14px',
        fontStyle: 'bold',
        color: INK_TEXT,
      })
      .setOrigin(0.5);
    const plate = buttonBox(this, 0, PLATE_Y, label.width + 22, 26, PLATE);
    const stars = progress.save.completed[node.id]?.stars ?? 0;
    const starText = this.add
      .text(0, PLATE_Y + 21, state === 'done' ? '★'.repeat(stars) + '☆'.repeat(3 - stars) : '', {
        fontFamily: FONT_READ,
        fontSize: '15px',
        color: '#b07d00',
        stroke: '#f3e3bb',
        strokeThickness: 4,
      })
      .setOrigin(0.5);
    // Bigger than the medallion, so it stays easy to tap.
    const hit = this.add.circle(0, 10, 40, 0x000000, 0).setInteractive();
    onTap(hit, () => {
      if (this.drag.moved || this.revealing) return;
      sfx.play('uiTap');
      this.openCard(node.id);
    });
    c.add([glow, shadow, ring, inner, plate, label, starText, hit]);
    if (state === 'open' && !this.debug.freeze) {
      this.tweens.add({
        targets: glow,
        scale: 1.35,
        alpha: 0.1,
        duration: 900,
        yoyo: true,
        repeat: -1,
      });
    }
    return { node, state, c };
  }

  /** A location whose passage isn't written yet: a faded medallion that can't be opened. */
  private makeSoonMarker(node: MapNode): Marker {
    const c = this.add.container(node.x, node.y).setDepth(10).setAlpha(0.6);
    const shadow = this.add.ellipse(2, 19, 36, 9, 0x000000, 0.15);
    const ring = this.add.circle(0, 0, MEDALLION, 0xb89a68).setStrokeStyle(3, INK, 0.6);
    const inner = this.add.circle(0, 0, MEDALLION - 5, 0xe8d6a8).setStrokeStyle(2, 0xb08a4a, 0.6);
    const label = this.add
      .text(0, PLATE_Y - 1, 'Coming soon', {
        fontFamily: FONT_READ,
        fontSize: '13px',
        fontStyle: 'italic',
        color: INK_TEXT,
      })
      .setOrigin(0.5);
    c.add([shadow, ring, inner, label]);
    return { node, state: 'soon', c };
  }

  // ── HUD, card, panning ─────────────────────────────────────────────────────

  private buildHud(W: number, H: number): void {
    const ins = this.insets;
    const fixed = <
      T extends Phaser.GameObjects.GameObject & {
        setScrollFactor(x: number): T;
        setDepth(d: number): T;
      },
    >(
      o: T,
    ) => {
      pinToScreen(o);
      o.setDepth(50);
      this.hud.push(o);
      return o;
    };

    fixed(buttonBox(this, W / 2, ins.top + 41, 480, 63, PLATE));
    fixed(
      this.add
        .text(W / 2, ins.top + 41, this.world.title, {
          fontFamily: FONT_READ,
          fontSize: '30px',
          fontStyle: 'bold',
          color: INK_TEXT,
        })
        .setOrigin(0.5),
    );
    const stars = fixed(
      this.add
        .text(W - ins.right - 30, ins.top + 41, `★ ${totalStars(progress.save, ENCOUNTERS)}`, {
          fontFamily: FONT_READ,
          fontSize: '30px',
          fontStyle: 'bold',
          color: '#f4c95d',
          stroke: '#3a2410',
          strokeThickness: 6,
        })
        .setOrigin(1, 0.5),
    );
    // The hero's name, left of the stars (between them and the title plate).
    const name = currentHeroName(this);
    recordNameShown('map', name);
    fixed(
      this.add
        .text(stars.x - stars.width - 22, ins.top + 41, name, {
          fontFamily: FONT_HEADING,
          fontSize: '26px',
          fontStyle: 'bold',
          color: '#fdf6e3',
          stroke: '#3a2410',
          strokeThickness: 6,
        })
        .setOrigin(1, 0.5),
    );

    // With two maps open, a button at the top left goes to the other one; with more, it opens a list.
    const maps = unlockedMaps(progress.save, this.unlockAll(), LEFT_OUT_BOOKS);
    if (maps.length > 1) {
      const other = maps.length === 2 ? maps.find((m) => m !== this.mapId)! : undefined;
      const b = fixed(
        new Button(this, ins.left + 24 + 110, ins.top + 41, {
          width: 220,
          height: 56,
          radius: 28,
          label: `🗺️ ${other ? worldMap(other).short : 'Maps'}`,
          fontSize: 19,
          fontFamily: FONT_HEADING,
          fill: 0x6b4a22,
          onTap: () => {
            if (this.revealing) return;
            if (other) this.switchTo(other);
            else this.toggleMapList(maps);
          },
        }),
      );
      this.menu.set('mapSwitch', b);
    }

    const toSet = runesToSet(progress.save, RUNE_SOURCES);
    this.equipmentGlow = newRecipes(progress.save, RUNE_SOURCES).length > 0;
    const built = ENCOUNTERS.map((e) => e.id);
    this.cardsGlow = newCards(progress.save, built).length > 0;
    const items: [string, string, number][] = [
      ['runes', toSet > 0 ? `🛡️ Equipment (${toSet})` : '🛡️ Equipment', 0x8e44ad],
      ['cards', '📖 Story Cards', 0x2e86de],
      ['settings', '⚙️ Settings', 0x6b4a22],
    ];
    items.forEach(([key, label, fill], i) => {
      const b = fixed(
        new Button(this, ins.left + 24 + 100 + i * 214, H - ins.bottom - 40, {
          width: 200,
          height: 56,
          radius: 28,
          label,
          fontSize: 20,
          fontFamily: FONT_HEADING,
          fill,
          onTap: () => this.scene.start(key),
        }),
      );
      this.menu.set(key, b);
      // A new Forge recipe: Equipment glows until the player opens the Forge.
      if (key === 'runes' && this.equipmentGlow) fixed(pulseGlow(this, b, 200, 56)).setDepth(49.5);
      // A story card won but not seen yet: its window is waiting to light up.
      if (key === 'cards' && this.cardsGlow) fixed(pulseGlow(this, b, 200, 56)).setDepth(49.5);
    });
  }

  private setupDrag(): void {
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => {
      this.drag = { down: true, moved: false, x: p.x, scroll: this.cameras.main.scrollX };
    });
    this.input.on('pointermove', (p: Phaser.Input.Pointer) => {
      if (!this.drag.down || this.revealing) return;
      const dx = p.x - this.drag.x;
      if (Math.abs(dx) > 10) this.drag.moved = true;
      if (this.drag.moved) {
        this.cameras.main.scrollX = this.drag.scroll - dx;
        this.sync();
      }
    });
    this.input.on(
      'pointerup',
      (_p: Phaser.Input.Pointer, over: Phaser.GameObjects.GameObject[]) => {
        // Tapping empty map closes the card.
        if (!this.drag.moved && over.length === 0) {
          this.closeCard();
          this.closeMapList();
        }
        this.time.delayedCall(0, () => (this.drag.down = false));
      },
    );
  }

  private centerOn(x: number): void {
    const { width: W } = this.scale.gameSize;
    this.cameras.main.scrollX = Phaser.Math.Clamp(
      x - W * 0.5,
      0,
      Math.max(0, this.world.width - W),
    );
  }

  private openCard(id: string): void {
    if (this.caves.has(id)) {
      this.openCaveCard(id);
      return;
    }
    this.closeCard();
    const enc = ENCOUNTERS.find((e) => e.id === id)!;
    const done = progress.save.completed[id];
    const { width: W, height: H } = this.scale.gameSize;
    const cw = 560;
    const ch = 200;
    const y = H - this.insets.bottom - 100 - ch / 2;
    // The card takes its own taps, so none reach the locations under it.
    const bg = panelBox(this, 0, 0, cw, ch).setInteractive();
    const title = this.add.text(-cw / 2 + 24, -ch / 2 + 18, enc.title, {
      fontFamily: FONT_READ,
      fontSize: '30px',
      fontStyle: 'bold',
      color: INK_TEXT,
    });
    const sub = this.add.text(-cw / 2 + 24, -ch / 2 + 62, `📖 ${enc.reference}`, {
      fontFamily: FONT_READ,
      fontSize: '20px',
      color: '#6b4a22',
    });
    const stars = this.add.text(
      -cw / 2 + 24,
      -ch / 2 + 98,
      done ? '★'.repeat(done.stars) + '☆'.repeat(3 - done.stars) : 'Not yet completed',
      {
        fontFamily: FONT_READ,
        fontSize: done ? '28px' : '20px',
        color: done ? '#b07d00' : '#8a6a3a',
      },
    );
    this.beginBtn = new Button(this, cw / 2 - 110, 18, {
      width: 180,
      height: 72,
      radius: 36,
      label: done ? 'Play again' : 'Begin',
      fontSize: 26,
      fontFamily: FONT_HEADING,
      fill: 0x27ae60,
      onTap: () => this.begin(id),
    });
    this.card = this.add.container(W / 2, y, [bg, title, sub, stars, this.beginBtn]).setDepth(60);
    pinToScreen(this.card);
    this.cardId = id;
    this.sync();
  }

  // ── Side caves (Cave Run trials) ─────────────────────────────────────────

  /** Each open cave on this map: a short dotted spur off its passage, and a cave mouth. */
  private drawCaves(unlockAll: boolean): void {
    const states = new Map(
      trialStates(progress.save, unlockAll, LEFT_OUT_BOOKS).map((t) => [t.id, t.state]),
    );
    for (const node of TRIAL_NODES) {
      const state = states.get(node.id);
      if (node.map !== this.mapId || !state || state === 'hidden') continue;
      const g = this.add.graphics();
      drawPath(g, dashedPath(trialPath(node), 1, 6, 10), 3);
      this.caves.set(node.id, this.makeCaveMarker(node, state === 'done'));
    }
  }

  private makeCaveMarker(node: TrialNode, done: boolean): Phaser.GameObjects.Container {
    const trial = getTrial(node.id);
    const c = this.add.container(node.x, node.y).setDepth(10);
    const glow = this.add.circle(0, 8, 26, 0xf4c95d, done ? 0 : 0.4);
    const cave = caveMouth(this, 0, 2);
    const label = this.add
      .text(0, PLATE_Y + 5, trial.title, {
        fontFamily: FONT_READ,
        fontSize: '14px',
        fontStyle: 'bold',
        color: INK_TEXT,
      })
      .setOrigin(0.5);
    const plate = buttonBox(this, 0, PLATE_Y + 6, label.width + 22, 26, PLATE);
    const hit = this.add.circle(0, 10, 40, 0x000000, 0).setInteractive();
    onTap(hit, () => {
      if (this.drag.moved || this.revealing) return;
      sfx.play('uiTap');
      this.openCaveCard(node.id);
    });
    c.add([glow, cave, plate, label, hit]);
    if (!done && !this.debug.freeze) {
      this.tweens.add({
        targets: glow,
        scale: 1.3,
        alpha: 0.1,
        duration: 900,
        yoyo: true,
        repeat: -1,
      });
    }
    return c;
  }

  private openCaveCard(id: string): void {
    this.closeCard();
    const trial = getTrial(id);
    const wins = progress.save.trials[id]?.wins ?? 0;
    const { width: W, height: H } = this.scale.gameSize;
    const cw = 600;
    const ch = 200;
    const y = H - this.insets.bottom - 100 - ch / 2;
    // The card takes its own taps, so none reach the locations under it.
    const bg = panelBox(this, 0, 0, cw, ch).setInteractive();
    const title = this.add.text(-cw / 2 + 24, -ch / 2 + 18, trial.title, {
      fontFamily: FONT_READ,
      fontSize: '28px',
      fontStyle: 'bold',
      color: INK_TEXT,
    });
    const sub = this.add.text(-cw / 2 + 24, -ch / 2 + 60, `Optional trial · ${trial.reference}`, {
      fontFamily: FONT_READ,
      fontSize: '19px',
      color: '#6b4a22',
    });
    const info = this.add.text(
      -cw / 2 + 24,
      -ch / 2 + 94,
      wins > 0
        ? `${trial.reward.icon} ${trial.reward.name} found!`
        : 'Answer as you run.\nReach the treasure!',
      { fontFamily: FONT_READ, fontSize: '20px', color: '#8a6a3a', lineSpacing: 4 },
    );
    this.beginBtn = new Button(this, cw / 2 - 110, 18, {
      width: 180,
      height: 72,
      radius: 36,
      label: wins > 0 ? 'Run again' : 'Enter',
      fontSize: 26,
      fill: 0x8e6bd8,
      onTap: () => this.enterCave(id),
    });
    this.card = this.add.container(W / 2, y, [bg, title, sub, info, this.beginBtn]).setDepth(60);
    pinToScreen(this.card);
    this.cardId = id;
    this.sync();
  }

  private enterCave(id: string): void {
    this.registry.set('trialId', id);
    this.registry.set('mapId', this.mapId);
    this.cameras.main.fadeOut(200, 10, 6, 16);
    this.cameras.main.once('camerafadeoutcomplete', () => this.scene.start('caverun'));
  }

  private closeCard(): void {
    this.closeMapList();
    this.card?.destroy();
    this.card = undefined;
    this.cardId = null;
    this.beginBtn = undefined;
    this.sync();
  }

  private begin(id: string): void {
    this.registry.set('encounterId', id);
    this.registry.set('mapId', this.mapId);
    this.registry.remove('collectedEnergy');
    this.cameras.main.fadeOut(200, 27, 21, 48);
    this.cameras.main.once('camerafadeoutcomplete', () => this.scene.start('scripture'));
  }

  // ── Reveal ─────────────────────────────────────────────────────────────────

  /**
   * Trail draws itself, the hero walks it, and the new location pops onto the map. At a fork
   * every path's trail draws at once, the hero waits where they split, and the sign appears.
   */
  private async playReveals(ids: string[]): Promise<void> {
    this.revealing = true;
    this.sync();
    await wait(this, 400);
    const nodes = ids.map((id) => mapNode(id)!);
    const fork = nodes.length > 1;
    const { width: W } = this.scale.gameSize;
    const midX = nodes.reduce((sum, n) => sum + n.x, 0) / nodes.length;
    await tweenAsync(this, {
      targets: this.cameras.main,
      scrollX: Phaser.Math.Clamp(midX - W * 0.5, 0, Math.max(0, this.world.width - W)),
      duration: 600,
      ease: 'Sine.inOut',
    });

    const withTrail = nodes.filter((n) => this.trails.has(n.id) && parentOf(n));
    if (withTrail.length > 0) {
      const walker = fork ? undefined : withTrail[0];
      if (walker) {
        this.hero.loop('run');
        this.hero.face(walker.x >= parentOf(walker)!.x ? 1 : -1);
      }
      await new Promise<void>((resolve) => {
        this.tweens.addCounter({
          from: 0,
          to: 1,
          duration: 1400,
          ease: 'Sine.inOut',
          onUpdate: (t) => {
            const k = t.getValue() ?? 0;
            for (const n of withTrail) this.drawTrail(this.trails.get(n.id)!, n, k);
            if (walker) {
              const p = pointAlong(trailPath(walker), k);
              this.hero.setPosition(p.x - HERO_OFFSET_X * k, p.y + 12);
            }
          },
          onComplete: () => resolve(),
        });
      });
      this.hero.loop('idle');
      this.hero.face(1);
    }

    sfx.play('orbCollect');
    const pops = ids.map((id) => this.markers.get(id)?.c).filter((c) => !!c);
    if (pops.length > 0)
      await tweenAsync(this, {
        targets: pops,
        scale: 1,
        alpha: 1,
        duration: 420,
        ease: 'Back.out',
      });
    if (this.choiceSign)
      await tweenAsync(this, { targets: this.choiceSign, alpha: 1, duration: 350 });
    progress.update((s) => markSeenOnMap(s, ids));
    this.revealing = false;
    this.sync();
  }

  // ── Test hooks ─────────────────────────────────────────────────────────────

  private sync(): void {
    const { width, height } = this.scale.gameSize;
    const cam = this.cameras.main;
    const targets: Record<string, { x: number; y: number }> = {};
    for (const [id, m] of this.markers) {
      const x = Math.round(m.node.x - cam.scrollX);
      if (x > 30 && x < width - 30 && m.c.scale > 0.9)
        targets[`stage:${id}`] = { x, y: Math.round(m.node.y + 10) };
    }
    for (const [id, c] of this.caves) {
      const x = Math.round(c.x - cam.scrollX);
      if (x > 30 && x < width - 30) targets[`stage:${id}`] = { x, y: Math.round(c.y + 10) };
    }
    for (const [k, b] of this.menu) targets[k] = { x: Math.round(b.x), y: Math.round(b.y) };
    for (const [id, c] of this.signposts) {
      const x = Math.round(c.x - cam.scrollX);
      if (x > 30 && x < width - 30) targets[`signpost:${id}`] = { x, y: Math.round(c.y + 10) };
    }
    Object.assign(targets, this.mapList?.targets);
    if (this.card && this.beginBtn) {
      targets['begin'] = {
        x: Math.round(this.card.x + this.beginBtn.x),
        y: Math.round(this.card.y + this.beginBtn.y),
      };
    }
    const states = nodeStates(progress.save, this.unlockAll(), isBuilt, LEFT_OUT_BOOKS);
    updateTestState({
      mapId: this.mapId,
      gameWidth: width,
      gameHeight: height,
      targets,
      busy: this.revealing,
      map: states.map((s) => ({
        id: s.id,
        open: s.state !== 'hidden',
        state: s.state,
        stars: progress.save.completed[s.id]?.stars ?? 0,
      })),
      mapRevealing: this.revealing,
      mapCard: this.cardId,
      mapCardText: (this.card?.list ?? []).flatMap((o) =>
        o instanceof Phaser.GameObjects.Text ? [o.text] : [],
      ),
      mapChoosing: !!this.choiceSign,
      mapEquipmentGlow: this.equipmentGlow,
      mapCardsGlow: this.cardsGlow,
      mapTrials: trialStates(progress.save, this.unlockAll(), LEFT_OUT_BOOKS),
    });
  }
}
