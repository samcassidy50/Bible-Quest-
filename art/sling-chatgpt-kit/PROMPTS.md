# Sling throw: ChatGPT kit

Two strips to draw: the boy's sling throw and the girl's. Use a **new ChatGPT chat for each hero**.
Upload the hero's reference picture from this folder and paste the prompt. The sling and stone are
**not** drawn: the game adds them in code, so they can whirl smoothly.

## Boy: upload `boy-reference.png`

> This is the hero of my game, drawn as a sprite strip. Draw a NEW animation strip of the same boy
> throwing a stone with a shepherd's sling: 6 frames in one horizontal row, left to right, always
> facing right.
>
> 1. Ready: feet apart, knees slightly bent, front arm pointing forward to aim, throwing hand low
>    at his side in a closed fist.
> 2. Whirl: throwing arm raised straight up, closed fist high above his head, weight on his back foot.
> 3. Whirl: the same pose, fist still high above his head, body leaning back a little more.
> 4. Release: a big step forward, throwing arm stretched out straight ahead at shoulder height,
>    hand open.
> 5. Follow-through: throwing arm swung down across his body, leaning forward, cape flying behind.
> 6. Recover: standing up again, relaxed and ready.
>
> Rules:
>
> - Copy his face, hair, clothes, cape, colours and drawing style exactly from my picture.
> - His sword is tucked through his belt at his hip in all 6 frames, in the same place. He never
>   holds it.
> - Do NOT draw a sling, a cord or a stone. His throwing hand is empty in every frame.
> - The same arm throws in every frame, and that hand is never hidden by his hair, body or cape.
> - Flat solid magenta background (#FF00FF): no gradient, shadows, ground line, text or effects.
> - At least 40 px of empty magenta between frames, and above the raised fist.
> - He is the same size in every frame, full body, feet on the same baseline.

Save the image as `art/hero-raw/sling.png`.

## Girl: upload `girl-reference.png`

> This is the hero of my game, drawn as a sprite strip. Draw a NEW animation strip of the same girl
> throwing a stone with a shepherd's sling: 6 frames in one horizontal row, left to right, always
> facing right.
>
> 1. Ready: feet apart, knees slightly bent, front arm pointing forward to aim, throwing hand low
>    at her side in a closed fist.
> 2. Whirl: throwing arm raised straight up, closed fist high above her head, weight on her back foot.
> 3. Whirl: the same pose, fist still high above her head, body leaning back a little more.
> 4. Release: a big step forward, throwing arm stretched out straight ahead at shoulder height,
>    hand open.
> 5. Follow-through: throwing arm swung down across her body, leaning forward, braid and cape flying
>    behind.
> 6. Recover: standing up again, relaxed and ready.
>
> Rules:
>
> - Copy her face, hair, braid, clothes, cape, colours and drawing style exactly from my picture.
> - Her sword has a plain grey steel blade and is tucked through her belt at her hip in all 6 frames,
>   in the same place. She never holds it.
> - Do NOT draw a sling, a cord or a stone. Her throwing hand is empty in every frame.
> - The same arm throws in every frame, and that hand is never hidden by her hair, body or cape.
> - Flat solid magenta background (#FF00FF): no gradient, shadows, ground line, text or effects.
> - At least 40 px of empty magenta between frames, and above the raised fist.
> - She is the same size in every frame, full body, feet on the same baseline.

Save the image as `art/hero-girl-raw/sling.png`.

## If something is off

Say only what to fix, in the same chat:

- **A sling or stone was drawn:** "Remove the sling and stone. The hand is empty. Change nothing else."
- **The sword is in the hand:** "The sword stays tucked in the belt in all 6 frames. Change nothing else."
- **The throwing arm swaps:** "The same arm must throw in every frame, as in frame 2. Change nothing else."
- **Frames touch:** "Leave at least 40 px of empty magenta between frames. Change nothing else."

## Then

Give Claude both images. It adds them to `process_hero.py`, rebuilds the sheets and sword glow, swaps
the placeholder `sling` clip for the real frames and lines the drawn sling and stone up with the hand.
