# Story card smoothness samples (drafts, not used by the game)

The five chosen cards (1A 2A 3C 4C 5C) in seven finishes. Sheets: `smooth-lion.png`, `smooth-all.png`.

`glass_smooth.py` is a stand-in for `scripts/art/story_cards/glass.py` on the `claude/story-cards`
branch: same shapes and scene files, `PX` pixels per unit (2, 3, 4 or 8), needs scipy. `run.py`
renders and `sheets.py` lays out the sheets. Faces drawn with whole-pixel marks in `people.py`,
`gen_004_c.py` and `gen_005_c.py` need curved versions before those scenes render smoothly.
