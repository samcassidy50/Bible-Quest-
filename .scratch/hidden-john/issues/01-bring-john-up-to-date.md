# 01: Bring `john` up to date

**Spec:** `docs/specs/hidden-john.md` ("The merge")

**What to build:** The `john` branch holds everything from `main` and from the planning branch (`big-projects-plan`), and the whole game, Genesis and John, still works on it. The rhino and beetle have both improvements made to them: the new charge from the planning branch and the shared bursting death from `john`. Work happens on `john`; nothing reaches `main` from `john` in this ticket.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] The planning branch is merged into `main`, and `main` is then merged into `john`
- [x] The rhino and beetle sheets start from the version with the new charge, with the shared death step run on them again by its script; neither is edited by hand, and neither side's file is simply picked
- [x] Every animation of both monsters (idle, move, attack, hurt, death and heavy) has been looked at in the foe gallery, with screenshots for the user; both stay marked as drafts until the user approves them
- [x] The animation states recorded for tests include both `john`'s extra moves and the `run` state
- [x] Genesis uses the 32 kbps narration, and every verse, question and answer has an up-to-date recording
- [x] Lint, typecheck, content validation and unit tests pass on `john`

If the death step can't be run again without redrawing a picture, stop and tell the user: redrawing needs the image model on their PC.

## Comments

- 2027-01-01: merged into `john` (c1f67d6). The user approved the rhino and beetle, so both are marked approved.
