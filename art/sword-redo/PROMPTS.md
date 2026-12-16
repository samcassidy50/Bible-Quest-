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

| Strip         | Upload              | Notes                                                                                |
| ------------- | ------------------- | ------------------------------------------------------------------------------------ |
| idle          | `idle.png`          | 4 frames. The sword hangs low in front of the legs                                   |
| slash         | `slash.png`         | 6 frames. Keep the white swing arc in frame 4 exactly as it is                       |
| slash-powered | `slash-powered.png` | 6 frames. In frame 3 the sword is raised overhead: same length as the rest           |
| block         | `block.png`         | 4 frames. The blade is held across the face in frames 2 and 3: keep it fully visible |
| cast          | `cast.png`          | 5 frames. Sword raised straight up in frames 3 and 4                                 |
| hurt          | `hurt.png`          | 3 frames                                                                             |
| victory       | `victory.png`       | 5 frames. Sword raised in frames 3 to 5                                              |
| down          | `down.png`          | 5 frames. The sword lies on the ground in frames 3 to 5                              |

Check each result for: same blade length in every frame, sword not hidden behind the cape or
body, hand on the hilt, and nothing else changed (face, hair, feet).

## When a strip is good

Save it as `art/hero-raw/<name>.webp` (same name as the old one) and tell Claude: the sheet is
rebuilt with `process_hero.py`, the glow lines in `art/hero-blades.json` are re-marked, and
`paint_blade_glow.py` repaints the glow.

## Ready-to-paste prompts: hurt, victory, down

Same chat as the other strips, with the run strip and sword sheet already uploaded. Upload the old
strip from `art/hero-raw/` (convert to PNG if needed), then paste the shared prompt above with
NAME and N filled in, followed by the strip's own paragraph below.

### hurt (3 frames)

> Strip "hurt": 3 frames. Flinch, recoil, shake it off. The hero keeps hold of the sword in every
> frame, with the hand on the hilt. The blade points down and forward or out to the side, never
> behind the body or hidden by the cape. Same blade length and width as the run strip in all 3
> frames. Do not change the face, hair, cape, or the hit-reaction poses.

### victory (5 frames)

> Strip "victory": 5 frames. Relief, crouch, jump, land, proud pose. The sword is held in the SAME
> hand in all 5 frames: the hand that holds it in frame 1. It must not move to the other hand and
> must not appear on the other side of the body at any point, including in the air during the jump
> (frames 3 and 4). In the air the blade stays on that same side, in front of the cape and body.
> Frames 3 to 5: raise the sword with that same hand, blade pointing up and slightly forward. The
> blade is the same length and width as the run strip in every frame. In frame 5 the hero holds the
> proud pose with the sword raised. Do not change the face, hair, cape or the poses.

### down (5 frames)

> Strip "down": 5 frames. Stagger, sway, kneel, slump, rest. The hero holds the sword in frames 1
> and 2. By frames 3 to 5 the sword lies on the ground beside the hero, flat and fully visible,
> not hidden by the body or cape, with its hilt near the hand. Same blade length and width as the
> run strip in every frame. Keep the gentle worn-out look, not hurt. Do not change the face, hair,
> cape or the poses.

### Check victory especially

Look at frames 2 to 4 side by side: the sword must stay in the same hand and on the same side of
the body throughout. If it flips, re-prompt with: "In frames 3 and 4 the sword is on the wrong
side. Keep it in the same hand and on the same side as in frame 1, and change nothing else."

### thrust (poses.webp, frame 3 only)

`thrust` is the 3rd frame of `poses.webp`; the other frames in that file are unused. It is the
hit frame of the `punch` clip (wrong-answer attack). Crop or upload `poses.webp` and ask for just
that frame, as a 1-frame strip named "thrust":

> Strip "thrust": 1 frame, facing right, on a flat magenta (#FF00FF) background. The hero lunges
> forward and thrusts the sword straight ahead at chest height, same hand as in the run strip, the
> blade horizontal and fully visible, not hidden by the cape or body. Same blade length and width
> as the run strip. Same character, cape, colours, pixel size and ground line as in my image; change
> only the sword.

Save as the 3rd frame of `art/hero-raw/poses.webp` (keep the other four frames in place), or send
it as a separate file and tell Claude, who will point `process_hero.py` at it.
