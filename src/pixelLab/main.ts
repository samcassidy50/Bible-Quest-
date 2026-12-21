/**
 * Pixel lab (dev only: `npm run dev`, then open /pixel-lab.html).
 *
 * Plays the hero's real clips (HERO_CLIPS) side by side at several pixel levels, from ChatGPT's
 * original resolution down to the 64 px the game uses, each drawn at the same on-screen height.
 * "Smooth" is how the game shrinks the art now (each pixel the average of its patch); "Pixel"
 * takes the most common colour per pixel and adds an outline. The sheets come from
 * scripts/art/pixel_levels.py [--hero boy] (art/pixel-lab/<hero>/, not committed); this page changes
 * nothing. ?hero=boy|girl &clip= &size= pick what it opens on.
 */
import { HERO_CLIPS, HERO_CLIP_NAMES, type HeroClipName } from '../core/anim/heroClips';

interface Level {
  key: string;
  height: number;
  method: 'original' | 'smooth' | 'pixel';
  url: string;
  frameWidth: number;
  frameHeight: number;
  originX: number;
  originY: number;
  columns: number;
  frames: string[];
}

interface Manifest {
  hero: string;
  gameHeight: number;
  levels: Level[];
}

interface Card {
  level: Level;
  img: HTMLImageElement;
  canvas: HTMLCanvasElement;
  root: HTMLElement;
}

const params = new URLSearchParams(location.search);
const hero = params.get('hero') === 'boy' ? 'boy' : 'girl';
/** Pause on the last frame of a one-shot clip before it plays again. */
const HOLD_MS = 700;
const GAME_SCALE = 3;

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

const clipParam = params.get('clip');
let clip: HeroClipName = HERO_CLIP_NAMES.find((n) => n === clipParam) ?? 'idle';
let method: 'both' | 'smooth' | 'pixel' = 'both';
let playing = true;
let speed = 1;
let elapsed = 0;
let last = performance.now();
let cards: Card[] = [];

function frameAt(name: HeroClipName, t: number): string {
  const c = HERO_CLIPS[name];
  const period = c.loop ? c.duration : c.duration + HOLD_MS;
  let at = t % period;
  for (const step of c.frames) {
    if (at < step.ms) return step.frame;
    at -= step.ms;
  }
  return c.frames[c.frames.length - 1]?.frame ?? 'idle_0';
}

function title(level: Level): string {
  if (level.method === 'original') return `Original (ChatGPT, ${level.height} px)`;
  const way = level.method === 'smooth' ? 'smooth' : 'pixel';
  return `${level.height} px · ${way}`;
}

function subtitle(level: Level, gameHeight: number): string {
  if (level.method === 'original') return 'No shrinking, all colours';
  const now = level.height === gameHeight && level.method === 'smooth' ? 'In the game now. ' : '';
  return `${now}${(level.height / gameHeight).toFixed(level.height % gameHeight ? 1 : 0)}× the game's pixels`;
}

function draw(card: Card, frame: string, displayHeight: number): void {
  const { level, canvas, img } = card;
  const scale = displayHeight / level.height;
  const w = Math.round(level.frameWidth * scale);
  const h = Math.round(level.frameHeight * scale);
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w;
    canvas.height = h;
  }
  const ctx = canvas.getContext('2d');
  if (!ctx || !img.complete) return;
  ctx.clearRect(0, 0, w, h);
  // Pixel art is scaled up with hard edges; the big original is scaled down smoothly.
  ctx.imageSmoothingEnabled = scale < 1;
  ctx.imageSmoothingQuality = 'high';
  const i = Math.max(0, level.frames.indexOf(frame));
  const sx = (i % level.columns) * level.frameWidth;
  const sy = Math.floor(i / level.columns) * level.frameHeight;
  ctx.drawImage(img, sx, sy, level.frameWidth, level.frameHeight, 0, 0, w, h);
}

function displayHeight(): number {
  return Number($<HTMLInputElement>('size').value);
}

function tick(now: number): void {
  if (playing) elapsed += (now - last) * speed;
  last = now;
  const frame = frameAt(clip, elapsed);
  const h = displayHeight();
  for (const card of cards) {
    if (card.root.hidden) continue;
    draw(card, frame, h);
  }
  requestAnimationFrame(tick);
}

function applyFilters(): void {
  for (const card of cards) {
    const m = card.level.method;
    card.root.hidden = m !== 'original' && method !== 'both' && m !== method;
  }
  for (const b of document.querySelectorAll<HTMLButtonElement>('#method button')) {
    b.classList.toggle('on', b.dataset.method === method);
  }
}

function setBackground(bg: string): void {
  for (const card of cards) card.canvas.className = `stage bg-${bg}`;
}

function buildControls(manifest: Manifest): void {
  for (const b of document.querySelectorAll<HTMLButtonElement>('#hero button')) {
    b.classList.toggle('on', b.dataset.hero === hero);
    b.addEventListener('click', () => {
      // Keep the chosen clip and size when switching hero.
      const next = new URLSearchParams(location.search);
      next.set('hero', b.dataset.hero ?? 'girl');
      next.set('clip', clip);
      next.set('size', $<HTMLInputElement>('size').value);
      location.search = next.toString();
    });
  }
  const clips = $('clips');
  for (const name of HERO_CLIP_NAMES) {
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = name;
    b.classList.toggle('on', name === clip);
    b.addEventListener('click', () => {
      clip = name;
      elapsed = 0;
      for (const other of clips.querySelectorAll('button'))
        other.classList.toggle('on', other === b);
    });
    clips.append(b);
  }
  const play = $<HTMLButtonElement>('play');
  play.addEventListener('click', () => {
    playing = !playing;
    play.textContent = playing ? 'Pause' : 'Play';
  });
  $<HTMLSelectElement>('speed').addEventListener('change', (e) => {
    speed = Number((e.target as HTMLSelectElement).value);
  });
  for (const b of document.querySelectorAll<HTMLButtonElement>('#method button')) {
    b.addEventListener('click', () => {
      method = b.dataset.method as typeof method;
      applyFilters();
    });
  }
  const size = $<HTMLInputElement>('size');
  const label = $('size-label');
  const showSize = () => (label.textContent = `${size.value} px`);
  size.addEventListener('input', showSize);
  showSize();
  $('game-size').addEventListener('click', () => {
    size.value = String(manifest.gameHeight * GAME_SCALE);
    showSize();
  });
  const bg = $<HTMLSelectElement>('bg');
  bg.addEventListener('change', () => setBackground(bg.value));
  // Step through frames while paused: ← and →.
  document.addEventListener('keydown', (e) => {
    if (e.key === ' ') {
      e.preventDefault();
      play.click();
    }
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    const steps = HERO_CLIPS[clip].frames;
    let at = 0;
    const t = elapsed % HERO_CLIPS[clip].duration;
    const index = steps.findIndex((s) => (at += s.ms) > t);
    const next = (index + (e.key === 'ArrowRight' ? 1 : steps.length - 1)) % steps.length;
    elapsed = steps.slice(0, next).reduce((sum, s) => sum + s.ms, 0);
  });
}

async function main(): Promise<void> {
  const res = await fetch(`/art/pixel-lab/${hero}/manifest.json`, { cache: 'no-store' });
  if (!res.ok) {
    $('note').textContent =
      `No sheets yet. Run: python scripts/art/pixel_levels.py${hero === 'boy' ? ' --hero boy' : ''}`;
    return;
  }
  const manifest = (await res.json()) as Manifest;
  $('note').textContent =
    `${hero === 'girl' ? 'Girl' : 'Boy'} hero. Every level is drawn at the same on-screen height; ` +
    `"Game size" shows them as big as the battle does (64 px × ${GAME_SCALE}). ` +
    'Space pauses, ← → step frames.';
  const root = $('levels');
  cards = manifest.levels.map((level) => {
    const card = document.createElement('section');
    card.className = 'level';
    if (level.height === manifest.gameHeight && level.method === 'smooth')
      card.classList.add('game');
    const h2 = document.createElement('h2');
    h2.textContent = title(level);
    const sub = document.createElement('div');
    sub.className = 'sub';
    sub.textContent = subtitle(level, manifest.gameHeight);
    const canvas = document.createElement('canvas');
    canvas.className = 'stage bg-night';
    const img = new Image();
    img.src = level.url;
    card.append(h2, sub, canvas);
    // One row per height, smooth beside pixel.
    let row = root.querySelector<HTMLElement>(`[data-height="${level.height}"]`);
    if (!row) {
      row = document.createElement('div');
      row.className = 'row';
      row.dataset.height = String(level.height);
      root.append(row);
    }
    row.append(card);
    return { level, img, canvas, root: card };
  });
  const size = params.get('size');
  if (size) $<HTMLInputElement>('size').value = size;
  buildControls(manifest);
  applyFilters();
  requestAnimationFrame(tick);
}

void main();
