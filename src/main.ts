import Phaser from 'phaser';
import '@fontsource/pixelify-sans/latin-400.css';
import '@fontsource/pixelify-sans/latin-700.css';
import { COLORS, DESIGN_HEIGHT, DESIGN_WIDTH, TEST_HOOKS_ENABLED } from './config';
import { parseDebugParams, type DebugParams } from './core/debugParams';
import { randomSeed } from './core/rng';
import { initPlatform, onAppActiveChange, platformName } from './services/platform';
import { updateTestState } from './services/testHooks';
import { music } from './services/music';
import { setNarrationSuspended } from './services/narration';
import { sfx } from './services/sfx';
import { progress } from './services/progress';
import { BootScene } from './scenes/BootScene';
import { TitleScene } from './scenes/TitleScene';
import { BattleScene } from './scenes/battle/BattleScene';
import { ReviveScene } from './scenes/battle/ReviveScene';
import { ScriptureScene } from './scenes/scripture/ScriptureScene';
import { MapScene } from './scenes/map/MapScene';
import { ForgeScene } from './scenes/menus/ForgeScene';
import { RunesScene } from './scenes/menus/RunesScene';
import { JournalScene } from './scenes/menus/JournalScene';
import { SettingsScene } from './scenes/menus/SettingsScene';
import { HeroSelectScene } from './scenes/menus/HeroSelectScene';
import { CharacterScene } from './scenes/menus/CharacterScene';
import { HeroNameScene } from './scenes/menus/HeroNameScene';
import { IntroScene } from './scenes/intro/IntroScene';
import { AnimViewerScene } from './scenes/hero/AnimViewerScene';
import { SoundBoardScene } from './scenes/debug/SoundBoardScene';
import { BackdropViewerScene } from './scenes/debug/BackdropViewerScene';
import { FoeGalleryScene } from './scenes/debug/FoeGalleryScene';
import { CaveRunScene } from './scenes/caveRun/CaveRunScene';
import { forgetStartData } from './scenes/sceneData';

async function start(): Promise<void> {
  await initPlatform();
  await progress.load();
  // Canvas text can't wait for a web font, so load the pixel font before any scene draws.
  await Promise.all([
    document.fonts.load('400 32px "Pixelify Sans"'),
    document.fonts.load('700 32px "Pixelify Sans"'),
  ]).catch(() => undefined);

  const debug: DebugParams = TEST_HOOKS_ENABLED
    ? parseDebugParams(window.location.search)
    : {
        fast: false,
        freeze: false,
        bakeoff: false,
        fps: false,
        narrationOff: false,
        autoCollect: false,
        unlockAll: false,
        oneShot: false,
      };
  const seed = debug.seed ?? randomSeed();

  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent: 'game',
    backgroundColor: COLORS.background,
    width: DESIGN_WIDTH,
    height: DESIGN_HEIGHT,
    scale: {
      mode: Phaser.Scale.EXPAND, // fills 19.5:9 phones without letterboxing
      autoCenter: Phaser.Scale.CENTER_BOTH,
    },
    render: { antialias: true, roundPixels: false },
    // panicMax 0: Phaser otherwise caps every frame at 1/60 s for the first 120 frames after launch
    // and after each return to the app. Below 60 fps that is slow motion: a reading at 15 fps ran at
    // a quarter of its speed while the voice kept real time.
    fps: { target: 60, panicMax: 0 },
    input: { activePointers: 2 },
    // HTML elements over the canvas (the hero name field needs a real <input> for the keyboard).
    dom: { createContainer: true },
    scene: [
      BootScene,
      TitleScene,
      MapScene,
      RunesScene,
      ForgeScene,
      JournalScene,
      SettingsScene,
      HeroSelectScene,
      HeroNameScene,
      CharacterScene,
      IntroScene,
      ScriptureScene,
      BattleScene,
      ReviveScene,
      CaveRunScene,
      AnimViewerScene,
      SoundBoardScene,
      BackdropViewerScene,
      FoeGalleryScene,
    ],
    callbacks: {
      preBoot: (g) => {
        g.registry.set('debug', debug);
        g.registry.set('seed', seed);
        if (debug.fast) g.registry.set('timeScale', 10);
      },
    },
  });

  // The sound manager exists once the game has booted.
  game.events.once(Phaser.Core.Events.READY, () => {
    sfx.attach(game);
    music.attach(game);
    forgetStartData(game);
  });
  updateTestState({ platform: platformName(), seed });
  if (import.meta.env.DEV) loadBugflow(game, seed);

  await onAppActiveChange((active) => {
    if (active) game.resume();
    else game.pause();
    music.setSuspended(!active);
    setNarrationSuspended(!active);
    updateTestState({ paused: !active });
  });
}

/**
 * Dev only: the 🐞 bug-report button from bugflow (run `bugflow start` beside `npm run dev`).
 * WebGL canvases can't be screenshotted from the DOM, so we hand it Phaser's own snapshot,
 * plus the state an agent needs to reproduce the bug with the debug URL params.
 */
function loadBugflow(game: Phaser.Game, seed: number): void {
  const w = window as Window & {
    bugflowCapture?: () => Promise<string>;
    bugflowContext?: () => unknown;
  };
  w.bugflowCapture = () =>
    new Promise((resolve) =>
      game.renderer.snapshot((img) => resolve((img as HTMLImageElement).src)),
    );
  w.bugflowContext = () => ({
    activeScenes: game.scene.getScenes(true).map((s) => s.scene.key),
    seed,
    url: window.location.pathname + window.location.search,
  });
  const script = document.createElement('script');
  script.src = 'http://localhost:7777/overlay.js';
  // Missing server is fine: the game runs without the button.
  script.onerror = () => script.remove();
  document.head.appendChild(script);
}

void start();
