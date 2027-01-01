# 02: Ordinary builds play as Genesis only

**Spec:** `docs/specs/hidden-john.md` ("The setting", "Hiding John in the game", "Saves")

**What to build:** A player of an ordinary build sees a complete Genesis game with no sign of John, even after finishing Joseph. One build setting lists which hidden books to include; it is empty by default, works by book, and is separate from the test hooks setting. Developers, reviewers and testers still get John, because their builds ask for it. This ticket hides John in the game; his files may still be in the build until ticket 03.

**Blocked by:** 01 (Bring `john` up to date)

**Status:** ready-for-agent

- [ ] With nothing set, only the 68 Genesis passages exist, all content rules pass, and every recipe can be made from what Genesis gives
- [ ] With John hidden and Joseph finished, there is no John map, signpost, reveal, next passage or "coming soon" place, and the starting map is a Genesis one
- [ ] With John hidden, Story Cards group and count only Genesis passages
- [ ] A save with John wins loads, starts on a Genesis map and keeps those wins; asking for a John map or passage falls back to Genesis and never crashes
- [ ] The map rules are given the hidden books and never read the build setting themselves
- [ ] The dev server, content review page, unit tests, browser tests, native runs with test hooks and both Firebase scripts (Windows and cross-platform) include John
- [ ] The ordinary web build, native sync and CI's builds leave John out
- [ ] Unit tests cover the game with John hidden; the existing tests still run with John included
- [ ] Both versions have been looked at in the browser: after Joseph, the map and Story Cards with John hidden and with John included
- [ ] Lint, typecheck, content validation and unit tests pass
