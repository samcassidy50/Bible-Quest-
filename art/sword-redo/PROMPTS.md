# Switching the hero's sword to the steel-blue design

Do every strip in ONE ChatGPT chat. The approved run strip (`00-reference-new-run.png`)
is the style reference: it defines the sword, the size and the pixel style. Upload it first.

## Step 0: the sword sheet (once)

> Using the sword in this run strip, draw a reference sheet of that exact sword on a flat magenta
> (#FF00FF) background: front view, side view and a 45-degree view, plus a close-up of the hilt.
> Same pixel size as the strip. Do not add anything else.

The sword (use these words in every prompt):

- Straight steel-blue and silver blade with a 1-pixel dark outline all the way round and a light
  highlight along the top edge. A pointed tip.
- Length: about 1.4 times the hero's torso. Width: about 1/6 of its length. The SAME length and
  width in every frame, whatever the pose.
- Gold crossguard, brown leather grip, small gold round pommel.

## Per-strip prompt (replace NAME and the pose notes)

Upload the strip from this folder with the prompt:

> This is my pixel-art hero strip "NAME": N frames, left to right, facing right, on a flat magenta
> (#FF00FF) background. Redraw the SAME strip: same poses, same character, same cape, same
> colours, same pixel size, same number of frames and the same order. Change ONLY the sword:
> replace it with the steel-blue sword from the reference sheet, same length and width in every
> frame, with the hand still gripping the hilt. Copy every other pixel from my image.
> Hard pixel edges, no blur, no glow, no motion lines. Keep at least 40 px of empty magenta
> between frames and each frame's feet on the same ground line. Return one image with the same
> layout as the one I uploaded.

Extra notes for specific strips:

| Strip | Upload | Notes |
| --- | --- | --- |
| idle | `idle.png` | 4 frames. The sword hangs low in front of the legs |
| slash | `slash.png` | 6 frames. Keep the white swing arc in frame 4 exactly as it is |
| slash-powered | `slash-powered.png` | 6 frames. In frame 3 the sword is raised overhead: same length as the rest |
| block | `block.png` | 4 frames. The blade is held across the face in frames 2 and 3: keep it fully visible |
| cast | `cast.png` | 5 frames. Sword raised straight up in frames 3 and 4 |
| hurt | `hurt.png` | 3 frames |
| victory | `victory.png` | 5 frames. Sword raised in frames 3 to 5 |
| down | `down.png` | 5 frames. The sword lies on the ground in frames 3 to 5 |

Check each result for: same blade length in every frame, sword not hidden behind the cape or
body, hand on the hilt, and nothing else changed (face, hair, feet).

## When a strip is good

Save it as `art/hero-raw/<name>.webp` (same name as the old one) and tell Claude: the sheet is
rebuilt with `process_hero.py`, the glow lines in `art/hero-blades.json` are re-marked, and
`paint_blade_glow.py` repaints the glow.
