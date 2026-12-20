# Girl hero — ChatGPT kit

Use **one ChatGPT chat** for all of these, one animation per message.
In every message, upload **`00-girl-reference.png`** (who she is) plus the boy strip named for that
step (the poses and timing to copy). If ChatGPT starts drifting (hair, colours, size), start the
message with "Look at the girl reference again" and re-upload it.

## 1. First message (send once, with `00-girl-reference.png`)

> This is the girl hero of my pixel-art game: a young girl with auburn hair in a long braid, a red
> cape pinned with a gold brooch, a green tunic with a brown belt and pouch, brown leggings, sandals,
> and a short sword with a gold hilt. She always faces right.
> One change from the reference picture: her sword blade must be plain grey steel, not blue. No blue
> tint, no glow, just a simple silver-grey steel blade with the gold hilt.
> I will ask you for her animations one at a time, as sprite strips. Rules for every strip:
>
> - Same character design, same pixel-art style, same colours, every frame.
> - Frames in one horizontal row, left to right, facing right.
> - Flat solid magenta background (#FF00FF), no gradient, no shadows, no ground line, no text,
>   no effects (no speed lines, sparkles or impact marks).
> - At least 40 px of empty magenta between frames so they never touch.
> - She is the same size in every frame and in every strip, full body, feet on the same baseline.
>   Reply "ready" and wait for the first strip.

## 2. One message per strip

Upload `00-girl-reference.png` + the boy file listed, then paste the prompt. Save the result with
the name in the "Save as" column into `art/hero-girl-raw/` (replacing the old one).

| Boy file to upload         | Save as             | Prompt                                                                                                                                                                                                    |
| -------------------------- | ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `01-boy-idle.png`          | `idle.png`          | Draw the girl's **idle** animation as 4 frames, copying the boy's strip: a gentle breathing loop, standing ready with the sword held low in her back hand, her braid and cape swaying slightly.           |
| `02-boy-run.png`           | `run.png`           | Draw the girl's **run** cycle as 8 frames, copying the boy's strip: leaning forward, sword held back and low, braid and cape streaming behind her, a full loop of steps.                                  |
| `03-boy-slash.png`         | `slash.png`         | Draw the girl's **sword slash** as 6 frames, copying the boy's strip: 1 ready stance, 2 wind-up, 3 swing, 4 impact with the blade fully forward, 5 follow-through, 6 recover to ready.                    |
| `04-boy-slash-powered.png` | `slash-powered.png` | Draw the girl's **powered leap strike** as 6 frames, copying the boy's strip: 1 crouch, 2 leap up, 3 sword raised overhead at the top of the jump, 4 strike down, 5 land, 6 recover.                      |
| `05-boy-block.png`         | `block.png`         | Draw the girl's **block** as 4 frames, copying the boy's strip: 1 brace, 2 guard up with the sword across her body, 3 take the hit and slide back slightly, 4 recover. No impact marks.                   |
| `06-boy-cast.png`          | `cast.png`          | Draw the girl **praying for power** as 5 frames, copying the boy's strip: 1 ready, 2 bow her head, 3 raise the sword to the sky, 4 small powerful hop, 5 point the sword forward. No glow or effects.     |
| `07-boy-hurt.png`          | `hurt.png`          | Draw the girl **getting hurt** as 3 frames, copying the boy's strip: 1 flinch, 2 recoil backwards, 3 shake it off and stand ready again. Gentle, not violent.                                             |
| `08-boy-down.png`          | `down.png`          | Draw the girl **falling down tired** as 5 frames, copying the boy's strip: 1 stagger, 2 sway, 3 drop to one knee, 4 slump, 5 lying down resting. Gentle, not violent, no injuries.                        |
| `09-boy-victory.png`       | `victory.png`       | Draw the girl's **victory** as 5 frames, copying the boy's strip: 1 relief, 2 crouch, 3 happy jump, 4 land, 5 proud pose with the sword raised. No puffs or landing lines.                                |
| `10-boy-thrust.png`        | `poses.png`         | Draw **2 single poses** of the girl side by side: 1 a mid-step **walk** pose, sword held low; 2 a forward sword **thrust** copying the boy's thrust, arm fully extended, blade straight out to the right. |

## 3. Back in the game

Tell Claude which strips you saved. It rebuilds her sheet and sword glow
(`process_hero.py --hero girl --preview`, then `paint_blade_glow.py --preview`), fixes each strip's
size, and checks every clip in `?scene=rig&hero=girl`.
