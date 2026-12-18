import Phaser from 'phaser';

/**
 * The painted close-up of the forge's hearth (`forge-hearth` in scripts/art/paint_backdrops.py),
 * in its native units: its size, the middle of its coal bed and the shape of the heap.
 */
const HEARTH = { w: 448, h: 256, fireX: 270, bedHalf: 150, ledge: 230, rise: 52 };
const IMAGE = 'bdimg-forge-hearth';
const FLAME = 'forge-flame';
const SPARK = 'forge-spark';
const GLOW = 'forge-glow';

/** The fire as laid out on screen, and a way to make it roar. */
export interface ForgeFire {
  /** The middle of the coal bed, at the top of the heap. */
  x: number;
  y: number;
  /** Screen pixels per native unit of the painting (sizes things to match it). */
  unit: number;
  /** The fire roars up for a moment, throwing sparks. */
  flare(): void;
}

/** Soft tongues for the flames, chunky when scaled up (pixel-art fire); one pixel for sparks. */
function makeTextures(scene: Phaser.Scene): void {
  if (!scene.textures.exists(FLAME)) {
    // A tall soft tongue: twice as high as wide, so rising flames read as flames, not smoke.
    const tex = scene.textures.createCanvas(FLAME, 12, 24)!;
    const ctx = tex.getContext();
    ctx.scale(1, 2);
    const g = ctx.createRadialGradient(6, 6.5, 0, 6, 6, 6);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.45, 'rgba(255,255,255,0.6)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 12, 12);
    tex.refresh();
    tex.setFilter(Phaser.Textures.FilterMode.NEAREST);
  }
  if (!scene.textures.exists(GLOW)) {
    const tex = scene.textures.createCanvas(GLOW, 64, 64)!;
    const ctx = tex.getContext();
    const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.4, 'rgba(255,255,255,0.45)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 64, 64);
    tex.refresh();
  }
  if (!scene.textures.exists(SPARK)) {
    const tex = scene.textures.createCanvas(SPARK, 2, 2)!;
    tex.getContext().fillStyle = '#ffffff';
    tex.getContext().fillRect(0, 0, 2, 2);
    tex.refresh();
  }
}

/**
 * Draws the Forge screen's background: the painted hearth, scaled to cover the screen with the
 * fire's middle at `fireX`, and live flames, glow and sparks over its coals (frozen with `freeze`).
 */
export function forgeHearth(scene: Phaser.Scene, fireX: number, freeze: boolean): ForgeFire {
  const { width: W, height: H } = scene.scale.gameSize;
  makeTextures(scene);
  const img = scene.add.image(0, 0, IMAGE).setDepth(-12);
  const k = img.width / HEARTH.w; // image pixels per native unit
  const fx = HEARTH.fireX * k;
  // Cover the screen right of the fire; on the left the recipe book hides any bare edge.
  const s = Math.max(W / img.width, H / img.height, (W - fireX) / (img.width - fx));
  scene.add.rectangle(0, 0, W, H, 0x140c09).setOrigin(0).setDepth(-13);
  img
    .setOrigin(fx / img.width, 1)
    .setScale(s)
    .setPosition(Math.round(fireX), H);
  const unit = k * s;
  const sx = (u: number) => fireX + (u - HEARTH.fireX) * unit;
  const sy = (v: number) => H - (HEARTH.h - v) * unit;
  /** The top of the coal heap at native x offset dx (-1..1 across the bed). */
  const heapTop = (dx: number) =>
    sy(HEARTH.ledge + 2 - HEARTH.rise * Math.pow(Math.max(0, 1 - dx * dx), 0.7));
  const fire = { x: fireX, y: heapTop(0), unit };

  // Flames rise from anywhere along the heap, thickest in the middle.
  const zone = (spread: number) => ({
    getRandomPoint(p: Phaser.Types.Math.Vector2Like) {
      const r = Phaser.Math.RND.frac() * 2 - 1;
      const dx = r * Math.abs(r) * spread;
      p.x = sx(HEARTH.fireX + dx * HEARTH.bedHalf);
      p.y = heapTop(dx) + 6 * unit;
      return p;
    },
  });
  const u = unit / 3; // 1 at the game's usual scale (3 screen pixels per native unit)

  const glow = scene.add
    .image(fire.x, fire.y, GLOW)
    .setDisplaySize(620 * u, 380 * u)
    .setTint(0xff7a20)
    .setAlpha(0.35)
    .setBlendMode(Phaser.BlendModes.ADD)
    .setDepth(-11);
  const outer = scene.add
    .particles(0, 0, FLAME, {
      emitZone: { type: 'random', source: zone(0.9) },
      lifespan: { min: 800, max: 1300 },
      speedY: { min: -200 * u, max: -100 * u },
      speedX: { min: -14 * u, max: 14 * u },
      accelerationY: -70 * u,
      scale: { start: 4 * u, end: 0.5 * u },
      alpha: { start: 0.42, end: 0 },
      color: [0xff8a24, 0xe0481a, 0x9a1e10, 0x400808],
      colorEase: 'Quad.out',
      blendMode: 'ADD',
      frequency: 12,
      quantity: 2,
    })
    .setDepth(-10);
  const core = scene.add
    .particles(0, 0, FLAME, {
      emitZone: { type: 'random', source: zone(0.6) },
      lifespan: { min: 400, max: 750 },
      speedY: { min: -160 * u, max: -80 * u },
      speedX: { min: -8 * u, max: 8 * u },
      scale: { start: 2.2 * u, end: 0.3 * u },
      alpha: { start: 0.55, end: 0 },
      color: [0xffe6a0, 0xffb040, 0xf0641c, 0xa02412],
      colorEase: 'Sine.in',
      blendMode: 'ADD',
      frequency: 24,
      quantity: 1,
    })
    .setDepth(-9);
  const sparks = scene.add
    .particles(0, 0, SPARK, {
      emitZone: { type: 'random', source: zone(0.7) },
      lifespan: { min: 1800, max: 3400 },
      speedY: { min: -170 * u, max: -60 * u },
      speedX: { min: -40 * u, max: 40 * u },
      scale: { start: 1.6 * u, end: 0.6 * u },
      alpha: { start: 1, end: 0 },
      color: [0xfff4b0, 0xffa030, 0xe84010],
      blendMode: 'ADD',
      frequency: 140,
    })
    .setDepth(-9);

  if (freeze) {
    for (const e of [outer, core, sparks]) {
      e.fastForward(2500);
      e.pause();
    }
  } else {
    // Firelight breathing on the hearth, at two rates so it never looks regular.
    scene.tweens.add({
      targets: glow,
      alpha: 0.5,
      duration: 520,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
    scene.tweens.add({
      targets: glow,
      scaleX: glow.scaleX * 1.06,
      scaleY: glow.scaleY * 1.1,
      duration: 830,
      yoyo: true,
      repeat: -1,
      ease: 'Sine.inOut',
    });
  }

  return {
    ...fire,
    flare() {
      outer.setFrequency(5, 4);
      core.setFrequency(8, 3);
      sparks.explode(26);
      glow.setAlpha(0.8);
      scene.time.delayedCall(450, () => {
        outer.setFrequency(12, 2);
        core.setFrequency(24, 1);
      });
    },
  };
}
