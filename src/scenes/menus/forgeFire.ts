import Phaser from 'phaser';
import fireMp4Url from '../../assets/screens/forge-fire.mp4?url';
import fireWebmUrl from '../../assets/screens/forge-fire.webm?url';
import { glowTexture } from '../fx/light';
import { loadScreenArt, screenPicture } from './screenArt';

/** The Forge's painting (scripts/art/comfy/paint_screens.py): the middle of its coals, in its pixels. */
const COALS = { x: 806, y: 545, half: 330 };
/** The same picture burning, a ten second loop (scripts/art/comfy/animate_forge.py). */
const VIDEO = 'forge-fire';
const SPARK = 'forge-spark';
/** The shadow at the painting's left edge. */
const DARK = 0x0d0907;

/** The fire as laid out on screen, and a way to make it roar. */
export interface ForgeFire {
  /** The middle of the coals, at the top of the heap. */
  x: number;
  y: number;
  /** The fire roars up for a moment, throwing sparks. */
  flare(): void;
}

/** Loads the painting and its loop (call from the scene's preload). */
export function loadForgeFire(scene: Phaser.Scene): void {
  loadScreenArt(scene, 'forge');
  // The first one this browser can play; without sound it may start by itself.
  if (!scene.cache.video.exists(VIDEO)) scene.load.video(VIDEO, [fireMp4Url, fireWebmUrl], true);
}

function sparkTexture(scene: Phaser.Scene): void {
  if (scene.textures.exists(SPARK)) return;
  const tex = scene.textures.createCanvas(SPARK, 8, 8)!;
  const ctx = tex.getContext();
  const g = ctx.createRadialGradient(4, 4, 0, 4, 4, 4);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.4, 'rgba(255,255,255,0.9)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 8, 8);
  tex.refresh();
}

/**
 * Draws the Forge screen's background with the fire's middle at `fireX`: the painting, its burning
 * loop over it once that plays (`onBurning`), and rising sparks. A device that will not play the
 * loop (or `freeze`) keeps the painting, which has its own flames.
 */
export function forgeHearth(
  scene: Phaser.Scene,
  fireX: number,
  freeze: boolean,
  onBurning: () => void,
): ForgeFire {
  sparkTexture(scene);
  const { image, scale, at } = screenPicture(scene, 'forge', {
    px: COALS.x,
    x: fireX,
    bareLeft: true,
  });
  // On a wide screen the picture's dark left edge falls behind the recipe book: it fades out there.
  if (image.x > 0) {
    const H = scene.scale.gameSize.height;
    scene.add
      .rectangle(0, 0, image.x + 1, H, DARK)
      .setOrigin(0)
      .setDepth(-11.3);
    scene.add
      .graphics()
      .setDepth(-11.3)
      .fillGradientStyle(DARK, DARK, DARK, DARK, 1, 0, 1, 0)
      .fillRect(image.x, 0, 220 * scale, H);
  }
  const fire = at(COALS.x, COALS.y);

  if (!freeze && scene.cache.video.exists(VIDEO)) {
    const video = scene.add
      .video(image.x, image.y, VIDEO)
      .setOrigin(0)
      .setScale(scale)
      .setDepth(-11.5)
      .setAlpha(0);
    video.once(Phaser.GameObjects.Events.VIDEO_TEXTURE, () => {
      scene.tweens.add({ targets: video, alpha: 1, duration: 400 });
      onBurning();
    });
    video.play(true);
  }

  const glow = scene.add
    .image(fire.x, fire.y - 60 * scale, glowTexture(scene.textures))
    .setDisplaySize(1000 * scale, 760 * scale)
    .setTint(0xff7a20)
    .setAlpha(0)
    .setBlendMode(Phaser.BlendModes.ADD)
    .setDepth(-11);
  const sparks = scene.add
    .particles(0, 0, SPARK, {
      x: { min: fire.x - COALS.half * 0.7 * scale, max: fire.x + COALS.half * 0.7 * scale },
      y: { min: fire.y - 30 * scale, max: fire.y + 30 * scale },
      lifespan: { min: 1600, max: 3200 },
      speedY: { min: -240 * scale, max: -90 * scale },
      speedX: { min: -46 * scale, max: 46 * scale },
      scale: { start: 0.9 * scale, end: 0.2 * scale },
      alpha: { start: 1, end: 0 },
      color: [0xfff4b0, 0xffa030, 0xe84010],
      blendMode: 'ADD',
      frequency: 170,
    })
    .setDepth(-10);
  if (freeze) sparks.fastForward(2500).pause();

  return {
    ...fire,
    flare() {
      sparks.explode(34);
      scene.tweens.killTweensOf(glow);
      glow.setAlpha(0.75);
      scene.tweens.add({ targets: glow, alpha: 0, duration: 520, ease: 'Quad.out' });
    },
  };
}
