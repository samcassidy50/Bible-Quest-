# Give the boy the girl's sword: ChatGPT kit

Start with the idle strip. Upload two pictures from `art/sling-chatgpt-kit/`, in this order:

1. `boy-reference.png` (his idle strip, the picture to edit)
2. `girl-reference.png` (her sword, the one to copy)

> Picture 1 is my boy hero's idle animation: 4 frames, left to right, facing right, on a flat
> magenta (#FF00FF) background. Picture 2 is my girl hero.
>
> Redraw picture 1 with ONE change: replace the boy's sword with the girl's sword from picture 2.
>
> Her sword:
>
> - A plain silver-grey steel blade. No blue tint at all, no glow.
> - Copy its shape, its light and dark greys, its dark outline and its pointed tip.
> - Copy its small gold crossguard, grip and pommel.
> - The same size compared with his body as hers is compared with her body.
>
> Keep the sword where his is now: in the same hand, at the same angle, pointing down and to the
> right in front of his legs. It must be the same length, width and colour in all 4 frames.
>
> Change nothing else. His face, hair, blue cape, tunic, belt, sandals, pose, size and position in
> each frame stay exactly as in picture 1. Do not copy anything from the girl except her sword.
>
> Return one image with the same layout as picture 1: 4 frames in one row, flat solid magenta
> background (#FF00FF), no shadows, ground line, text or effects, at least 40 px of empty magenta
> between frames, feet on the same baseline.

If something is off, say only what to fix, in the same chat:

- **Still bluish:** "The blade must be neutral grey steel like picture 2, with no blue. Change nothing else."
- **He changed:** "Keep the boy exactly as in picture 1. Only the sword changes."
- **The sword varies:** "Use the same sword, same length and width, in all 4 frames. Change nothing else."

## The other strips

His other animations still have the old blade, so the sword would change as he moves. Do these the
same way, in the same chat: upload the strip from `art/hero-raw/` with "Now make the same sword
change to this strip. Same number of frames, same poses, same layout, change only the sword."

`run` (8 frames), `slash` (6), `slash-powered` (6), `block` (4), `cast` (5), `hurt` (3),
`victory` (5), `down` (5), `thrust` (1), `poses` (5, only the walk is used), `sling` (6, only a
sliver of blade shows).

## Then

Give Claude the images. It rebuilds the sheet with grey steel in the palette (`STEEL` in
`process_hero.py`), re-marks the blades and repaints the sword glow.
