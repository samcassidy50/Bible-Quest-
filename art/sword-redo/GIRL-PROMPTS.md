# Switching the girl hero's sword to the steel-blue design

Same sword as the boy. Do every strip in ONE ChatGPT chat. Upload from `art/hero-girl-raw/`
(they are already PNG). The boy's approved run strip (`00-reference-new-run.png`) defines the sword.

## Step 0: the girl's run strip first (becomes her reference)

Upload `00-reference-new-run.png` AND `art/hero-girl-raw/run.png`.

> Image 1 is my approved boy run strip: it shows the sword I want (steel-blue blade with a dark
> outline and a light highlight along the top edge, gold crossguard, brown leather grip, gold
> round pommel). Image 2 is my girl hero's run strip: 8 frames, left to right, facing right, on a
> flat magenta (#FF00FF) background. Redraw image 2 as the SAME strip: same poses, same girl, same
> braid, same cape, same colours, same pixel size, same number of frames and order. Change ONLY
> the sword: replace the sword with the steel-blue sword from image 1, a blade about 1.4 times
> her torso long and 1/6 as wide, the SAME length and width in every frame, with her hand still
> on the hilt and one sword only. Copy every other pixel from image 2. Hard pixel edges, no blur,
> no glow, no motion lines. Keep at least 40 px of empty magenta between frames and each frame's
> feet on the same ground line. Return one image with the same layout as image 2.

When it is good, this result is HER reference strip: upload it (instead of the boy's) with every
strip below, and save it as `art/hero-girl-raw/run.png`.

## Per-strip prompt (replace NAME, N and the notes)

> This is my pixel-art girl hero strip "NAME": N frames, left to right, facing right, on a flat
> magenta (#FF00FF) background. Redraw the SAME strip: same poses, same girl, same braid, same
> cape, same colours, same pixel size, same number of frames and the same order. Change ONLY the
> sword: replace it with the steel-blue sword from the reference strip (steel-blue blade with a
> dark outline and a light highlight along the top edge, gold crossguard, brown leather grip, gold
> round pommel), a blade about 1.4 times her torso long and 1/6 as wide, the SAME length and width
> in every frame, whatever the pose. ONE sword only per frame, the hand still gripping the hilt,
> the blade never hidden by the cape, hair or body. Copy every other pixel from my image. Hard
> pixel edges, no blur, no glow, no motion lines. Keep at least 40 px of empty magenta between
> frames and each frame's feet on the same ground line. Return one image with the same layout as
> the one I uploaded.

| Strip         | Upload              | Notes to add                                                                                                                                                        |
| ------------- | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| idle          | `idle.png`          | 4 frames. The sword hangs low in front of her legs                                                                                                                  |
| slash         | `slash.png`         | 6 frames. Keep the swing arc in frame 4 exactly as it is                                                                                                            |
| slash-powered | `slash-powered.png` | 6 frames. Sword raised overhead in frame 3: same length as the rest                                                                                                 |
| block         | `block.png`         | 4 frames. The blade is held across her face in frames 2 and 3: keep it fully visible                                                                                |
| cast          | `cast.png`          | 5 frames. Sword raised straight up in frames 3 and 4                                                                                                                |
| hurt          | `hurt.png`          | 3 frames. Sword held low, pointing down and forward                                                                                                                 |
| down          | `down.png`          | 5 frames. Sword held in frames 1 and 2, then lying flat and fully visible on the ground in frames 3 to 5 with the hand on the hilt. Say: steel BLUE blade, not grey |
| poses         | `poses.png`         | 2 frames: walk and thrust. In thrust the blade is horizontal at chest height and fully visible                                                                      |

## Victory (special: her current strip has two problems)

Her current victory strip has a second sword at her hip in frame 4, and the sword jumps from the
hand on the left of the image (frames 1 to 3) to the hand on the right (frames 4 and 5). Upload
`victory.png` with the shared prompt, then add:

> Strip "victory": 5 frames. The sword is in ONE hand in ALL 5 frames: the hand on the LEFT side
> of the image in frame 1. It must never appear in the hand on the right side of the image, and
> there must be only ONE sword in each frame, so remove the low sword at her hip in frame 4.
> Frames 3, 4 and 5: that same left-side hand raises the sword up, blade pointing up and slightly
> forward, not hidden by her hair. In frame 5 the other hand is a relaxed fist at her side or
> hip. This changes frames 4 and 5. Copy everything else from my image.

If frame 5 or 4 still flips (it did for the boy), do it as in the boy's fix: ask for frame 5 as a
single image with the good frame 3 uploaded as the arm reference ("keep the arms exactly as in my
image, change only the lower body, a proud confident smile, feet planted"), and send it to Claude
to paste into the strip.

## When a strip is good

Send each result to Claude (or save over `art/hero-girl-raw/<name>.png`). Claude runs
`process_hero.py --hero girl`, `detect_blades.py` (add the girl frames), and `paint_blade_glow.py`.
