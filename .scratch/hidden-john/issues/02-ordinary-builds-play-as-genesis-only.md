# 02: Ordinary builds play as Genesis only

**Spec:** `docs/specs/hidden-john.md` ("The setting", "Hiding John in the game", "Saves")

**What to build:** A player of an ordinary build sees a complete Genesis game with no sign of John, even after finishing Joseph. One build setting lists which hidden books to include; it is empty by default, works by book, and is separate from the test hooks setting. Developers, reviewers and testers still get John, because their builds ask for it. This ticket hides John in the game; his files may still be in the build until ticket 03.

**Blocked by:** 01 (Bring `john` up to date)

**Status:** resolved

- [x] With nothing set, only the 68 Genesis passages exist, all content rules pass, and every recipe can be made from what Genesis gives
- [x] With John hidden and Joseph finished, there is no John map, signpost, reveal, next passage or "coming soon" place, and the starting map is a Genesis one
- [x] With John hidden, Story Cards group and count only Genesis passages
- [x] A save with John wins loads, starts on a Genesis map and keeps those wins; asking for a John map or passage falls back to Genesis and never crashes
- [x] The map rules are given the hidden books and never read the build setting themselves
- [x] The dev server, content review page, unit tests, browser tests, native runs with test hooks and both Firebase scripts (Windows and cross-platform) include John
- [x] The ordinary web build, native sync and CI's builds leave John out
- [x] Unit tests cover the game with John hidden; the existing tests still run with John included
- [x] Both versions have been looked at in the browser: after Joseph, the map and Story Cards with John hidden and with John included
- [x] Lint, typecheck, content validation and unit tests pass

## Comments

- 2027-01-01: merged into `john`. The setting is `VITE_INCLUDE_BOOKS` (hidden book codes separated by commas, such as `JHN`); a name that isn't a hidden book stops the build. `npm run cap:sync:john` is the native sync that includes John, and both Firebase scripts use it.
- Not run here: `cap sync`, the native builds and the Firebase scripts (read, not run), anything on Windows, and the browser tests (CI runs them).
- Corrected after the code review: playing while John is hidden changes none of his blessings. They keep their slots, and newly won blessings never take them by themselves. Only a slot the player fills themselves changes; the John blessing that was there goes back to the bag, and they still own it when John returns. A blessing forged with a John one stays forged and usable.
