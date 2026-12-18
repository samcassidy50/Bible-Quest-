import Phaser from 'phaser';
import type { Setting } from '../../core/content/schema';
import type { DebugParams } from '../../core/debugParams';
import { readSafeAreaInsets, toGameInsets, type Insets } from '../../services/safeArea';
import { Backdrop } from '../backdrop/Backdrop';
import { Button } from '../ui/Button';
import { FONT_TITLE } from '../util';

/** Fill of every menu's Back button: a warm brown that sits well on parchment and backdrops. */
export const BACK_FILL = 0x6b4a3a;

/**
 * Shared background, heading and back button for the menu screens. Returns the safe insets.
 * `backData` is passed to the scene Back opens (needed when it is this scene, which otherwise
 * restarts with its current data). With `backdrop`, a painted environment scrolls slowly behind
 * the screen instead of the plain gradient.
 */
export function menuFrame(
  scene: Phaser.Scene,
  heading: string,
  backTo = 'map',
  backData?: object,
  /** A painted environment, or a function that draws the screen's own background. */
  backdrop?: Setting | ((scene: Phaser.Scene) => void),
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

/** A painted environment behind a menu, dimmed a little so parchment panels stand out. */
function menuBackdrop(scene: Phaser.Scene, setting: Setting): void {
  const { width: W, height: H } = scene.scale.gameSize;
  const frozen = (scene.registry.get('debug') as DebugParams | undefined)?.freeze ?? false;
  const backdrop = new Backdrop(scene, setting, undefined, frozen);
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
