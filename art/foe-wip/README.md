# Foe art work in progress

## slime-blue high-resolution redraw (not in the game yet)

`slime-blue-hires.png` is the blue slime (Smudge / Blot, gen-005) redrawn at 4x resolution, frame by
frame, keeping the original animation (idle 6, attack 11, hurt 5, death 10; 256px cells, 11 columns).
`slime-blue-hires-attack-row.png` is a preview of its attack row. The game still uses the original
`src/assets/foes/slime-blue.png`.

Made the same way as the lava slime (see `art/README.md`):

```
python scripts/art/comfy/upscale_sheet.py <original slime-blue.png> art/foe-wip/slime-blue-hires.png \
  <comfy input dir> <comfy output dir> 6,11,5,10 11 0.4 \
  "pixel art, small smooth round blue slime blob with dark navy back and light blue belly, one glowing pink eye, tiny bubbles, high detail, flat grey background"
```

(The original sheet is in git history: `git show 3a06de4:src/assets/foes/slime-blue.png`.)

To use it, copy it over `src/assets/foes/slime-blue.png` and set the `slime-blue` entry in
`src/scenes/battle/FoeSprite.ts` like `slime-lava`: `cell: 256`, `feet: { x: 134, y: 160 }`,
`bodyHeight: 112`, `scale: 1.5`, `shadow: 104`, `smooth: true`, `cols: 11`, frames unchanged.

### TODO

- [ ] Finish the blue slime: the artwork inside still looks blocky (about 2px chunks) and its
      edges were jagged until smooth filtering was turned on. Try a higher redraw strength or finer
      detail, and re-check for frame-to-frame flicker (each frame is redrawn separately).
- [ ] Watch the attack (splash), hurt and death animations in a real fight (`?scene=battle&encounter=gen-005`).
- [ ] Move it into `src/assets/foes/` as above, update `art/README.md` (list it as AI-drafted, needs
      human review) and delete this section.
- [ ] Fire spirit (restyle tried with `restyle_sheet.py`, then reverted to the original; the 2x sheet is in git history, commit bc4eaab): the new flames were
      richer but its face is weaker than the original's (crisp white eyes and sharp zigzag grin
      became dim eyes and a soft wavy mouth; hard to read in the comet attack frames). Redo it with the
      original's eyes and mouth copied back on (like the wave and squall `EYE_BOX` fix); the sheet is
      256px cells, so `FoeSprite.ts` needs doubled measures and half the scale again. Side-by-side: `art/foe-previews/compare-fire-spirit.png`.
