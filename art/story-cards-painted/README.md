# Storybook story cards

Full-size pictures (832 x 1200) of the passages' windows. `paint_story_cards.py` cuts them to the
arch and writes `src/assets/cards/<id>.webp`; a passage without a picture here keeps its glass scene.

Each was made from its glass scene (`scripts/art/story_cards/scenes/`) by local Qwen-Image-Edit-2511.
How to make one: the `/story-card` skill, step 7 (`scripts/art/comfy/paint_storybook.py`, which holds
the shared instruction).

`cards.json` has each card's own description and the changes made to the finished picture, except
for gen-001 to gen-005, whose descriptions are below. It is a record: the pictures here are the
originals, and repainting from it does not give the same picture for every card.

## gen-001 to gen-005

- **gen-001:** A great burst of pure golden-white light, shaped like a long four-pointed flare with rays spreading outwards, shines over dark, deep, stormy blue waters. The darkness at the edges is deep indigo. The light falls on the waves as a shimmering golden path. The waves are rolling and richly painted. There is only light, dark and water: no land, no sun face, no stars, no living things.
- **gen-002:** At the very top is a band of rolling blue water high above the sky, with waves. Below it, wide pale open sky. Then green grassy land with one large leafy fruit tree with bark, detailed leaves and four red fruits, small flowers and young plants, a bank of brown earth, and at the bottom the blue sea with rolling waves. No animals, no people, no sun.
- **gen-003:** A huge glowing golden sun with flame-shaped rays rises behind green hills. The sky around it goes from gold and orange through pink to deep violet and midnight blue at the top, where a silver crescent moon with softly painted craters and exactly the same seven bright stars shine. Rich grassy hills in front. The sun and the moon have no faces. No animals, no people.
- **gen-004:** The big animal is a real wild lion sitting upright on its haunches like a cat, seen from the front: bare golden-tan fur over its whole chest, belly and legs, two straight furry front legs standing on the grass with big paws, a full flowing orange-brown mane, calm friendly face. It is an animal and wears no clothes at all. Beside it a small natural grey-brown hare with bare fur, a small teal lizard with four little legs and a curled tail, and a blue bird flying above. Behind them a real open sky with soft clouds and warm light.
- **gen-005:** Portrait of the first man and woman, two happy adults with warm brown skin and kind, natural faces, standing behind tall leafy green bushes that cover them from the shoulders down. The man on the right has short dark brown curly hair and a short beard. The woman on the left has very long thick dark brown hair falling over her shoulders. A red parrot with a hooked yellow beak sits on the man's shoulder. In front of the bushes stands one fluffy cream-white lamb with a gentle brown face, looking at us, and small flowers. At the bottom a blue stream with one orange fish on the left and one red fish on the right. Soft blue and gold rays of light in the sky.

gen-001 had two more passes over its own result: "Remove the thin circular ring and the faint straight
window lines from the sky" (seed 7), then "Remove the dark hills on the horizon on both sides" (seed 41).
