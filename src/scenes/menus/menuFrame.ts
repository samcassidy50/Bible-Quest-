import Phaser from 'phaser';
import type { DebugParams } from '../../core/debugParams';
import { readSafeAreaInsets, toGameInsets, type Insets } from '../../services/safeArea';
import { Backdrop } from '../backdrop/Backdrop';
import { loadSceneArt } from '../backdrop/sceneArt';
import { Button } from '../ui/Button';
import { FONT_TITLE } from '../util';

/** Fill of every menu's Back button: a warm brown that sits well on parchment and backdrops. */
export const BACK_FILL = 0x6b4a3a;

/**
 * The landscapes behind menu screens, and the passage whose smooth picture shows each
 * (backdrop/sceneArt.ts), so the menus add no pictures of their own.
 */
const MENU_SCENES = { garden: 'gen-008', granary: 'gen-136', fields: 'gen-026' } as const;
export type MenuScene = keyof typeof MENU_SCENES;

/** Loads a menu landscape's picture. Call from the scene's `preload`. */
export const loadMenuScene = (scene: Phaser.Scene, name: MenuScene): void =>
  loadSceneArt(scene, MENU_SCENES[name]);

export const menuSceneBackdrop = (scene: Phaser.Scene, name: MenuScene, frozen: boolean) =>
  new Backdrop(scene, name, undefined, frozen, MENU_SCENES[name]);

/**
 * Shared background, heading and back button for the menu screens. Returns the safe insets.
 * `backData` is passed to the scene Back opens (needed when it is this scene, which otherwise
 * restarts with its current data). With `backdrop`, a painted landscape scrolls slowly behind
 * the screen instead of the plain gradient (load it first with `loadMenuScene`).
 */
export function menuFrame(
  scene: Phaser.Scene,
  heading: string,
  backTo = 'map',
  backData?: object,
  /** A painted landscape, or a function that draws the screen's own background. */
  backdrop?: MenuScene | ((scene: Phaser.Scene) => void),
): { insets: Insets; back: Button } {
  const { width: W, height: H } = scene.scale.gameSize;
  const insets = toGameInsets(readSafeAreaInsets(), W, scene.scale.displaySize.width);
  if (typeof backdrop === 'function') backdrop(scene);
  else if (backdrop) menuBackdrop(scene, backdrop);
  else
    scene.add
      .graphics()
      .fillGradientStyle(0x1b1340, 0x1b1340, 0x3d2a5c, 0x3d2a5c, 1)
      .fillRect(0, 0, W, H);
  scene.add
    .text(W / 2, insets.top + 22, heading, {
      fontFamily: FONT_TITLE,
      fontSize: '40px',
      fontStyle: 'bold',
      color: '#f4c95d',
      stroke: '#3a2a10',
      strokeThickness: 6,
    })
    .setOrigin(0.5, 0);
  const back = new Button(scene, insets.left + 24 + 65, insets.top + 50, {
    width: 130,
    height: 60,
    radius: 30,
    label: '‹ Back',
    fontSize: 22,
    fill: BACK_FILL,
    onTap: () => scene.scene.start(backTo, backData),
  });
  return { insets, back };
}

/** A painted landscape behind a menu, dimmed a little so parchment panels stand out. */
function menuBackdrop(scene: Phaser.Scene, name: MenuScene): void {
  const { width: W, height: H } = scene.scale.gameSize;
  const frozen = (scene.registry.get('debug') as DebugParams | undefined)?.freeze ?? false;
  const backdrop = menuSceneBackdrop(scene, name, frozen);
  backdrop.layout(W, H, H * 0.9);
  scene.add.rectangle(0, 0, W, H, 0x120a06, 0.3).setOrigin(0).setDepth(-5);
  const scroll = (_t: number, delta: number) => backdrop.scroll(delta * 0.15);
  if (!frozen) scene.events.on('update', scroll);
  scene.events.once('shutdown', () => {
    scene.events.off('update', scroll);
    backdrop.destroy();
  });
}

export const center = (o: { x: number; y: number }) => ({ x: Math.round(o.x), y: Math.round(o.y) });
