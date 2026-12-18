import Phaser from 'phaser';

/** A text clipped to a window, scrolled by moving it up and down inside. */
export interface ScrollingText {
  text: Phaser.GameObjects.Text;
  /** The text's y when it is scrolled to the top. */
  top: number;
  /** Height of the window the text shows through. */
  room: number;
  /** Where on screen a drag scrolls it. */
  area: { contains(x: number, y: number): boolean };
}

/** How far (px) the text has been scrolled down from its top. */
export function scrolled(s: ScrollingText): number {
  return Math.round(s.top - s.text.y);
}

/** Whether the text is taller than its window. */
export function scrolls(s: ScrollingText): boolean {
  return s.text.height > s.room;
}

/**
 * Lets the player drag (or turn the mouse wheel) to scroll whichever text `current` returns, never
 * past either end; `onScroll` hears each move. Call once from `create`: the scene's input
 * listeners go at shutdown.
 */
export function enableTextScroll(
  scene: Phaser.Scene,
  current: () => ScrollingText | undefined,
  onScroll?: (s: ScrollingText) => void,
): void {
  let drag: { y: number; start: number } | null = null;
  const scrollTo = (s: ScrollingText, y: number) => {
    s.text.y = Phaser.Math.Clamp(y, s.top - Math.max(0, s.text.height - s.room), s.top);
    onScroll?.(s);
  };
  scene.input.on('pointerdown', (p: Phaser.Input.Pointer) => {
    const s = current();
    drag = s?.area.contains(p.x, p.y) ? { y: p.y, start: s.text.y } : null;
  });
  scene.input.on('pointermove', (p: Phaser.Input.Pointer) => {
    const s = current();
    if (s && drag && p.isDown) scrollTo(s, drag.start + (p.y - drag.y));
  });
  scene.input.on('pointerup', () => (drag = null));
  scene.input.on('wheel', (_p: Phaser.Input.Pointer, _o: unknown, _dx: number, dy: number) => {
    const s = current();
    if (s) scrollTo(s, s.text.y - dy);
  });
}
