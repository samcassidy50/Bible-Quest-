# 05: Check an ordinary build, then merge `john` into `main`

**Spec:** `docs/specs/hidden-john.md` ("Testing Decisions", "Done when")

**What to build:** John is on `main` as a hidden book, and everyone works on one branch. Before the merge, a check by hand shows that an ordinary build really lacks John's files, which the unit tests can't prove.

**Blocked by:** 02 (Ordinary builds play as Genesis only), 03 (Ordinary builds leave John's files out), 04 (Update the project documents)

**Status:** ready-for-agent

- [ ] One ordinary build has been made and its output searched: no John verse recordings, maps, verse text or questions
- [ ] The size of that build's output is written under Comments below, and the user is told if the app would pass 150 MB (the plan expects about 113 MB)
- [ ] Any new work on `main` has been merged into `john`, and lint, typecheck, content validation and unit tests pass there
- [ ] The user has agreed to the merge
- [ ] `john` is merged into `main` and pushed
- [ ] CI passes on `main`, including its browser tests

## Comments

- 2027-01-01, before this ticket was started: an ordinary build of `hidden-john/review-fixes` had no John recordings, maps or verse text, and its web output was 118.5 MB. Check again on the commit that is merged.
