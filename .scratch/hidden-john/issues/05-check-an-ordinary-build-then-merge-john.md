# 05: Check an ordinary build, then merge `john` into `main`

**Spec:** `docs/specs/hidden-john.md` ("Testing Decisions", "Done when")

**What to build:** John is on `main` as a hidden book, and everyone works on one branch. Before the merge, a check by hand shows that an ordinary build really lacks John's files, which the unit tests can't prove.

**Blocked by:** 02 (Ordinary builds play as Genesis only), 03 (Ordinary builds leave John's files out), 04 (Update the project documents)

**Status:** ready-for-agent

- [x] One ordinary build has been made and its output searched: no John verse recordings, maps, verse text or questions
- [x] The size of that build's output is written under Comments below, and the user is told if the app would pass 150 MB (the plan expects about 113 MB)
- [x] Any new work on `main` has been merged into `john`, and lint, typecheck, content validation and unit tests pass there
- [x] The user has agreed to the merge
- [x] `john` is merged into `main` and pushed
- [ ] CI passes on `main`, including its browser tests

## Comments

- 2027-01-01, before this ticket was started: an ordinary build of `hidden-john/review-fixes` had no John recordings, maps or verse text, and its web output was 118.5 MB. Check again on the commit that is merged.
- 2027-01-01: checked again on `john` at 66c7382, before the merge. The ordinary web build is 118.5 MB, with no John
  recordings or maps, and none of his 879 verses or 628 questions; the same search finds all of Genesis's 571 verses and
  442 questions. Lint, typecheck, content validation and unit tests (with coverage) pass. The user agreed to the merge.
