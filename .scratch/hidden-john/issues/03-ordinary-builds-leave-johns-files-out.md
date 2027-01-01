# 03: Ordinary builds leave John's files out

**Spec:** `docs/specs/hidden-john.md` ("Leaving the files out")

**What to build:** An ordinary build contains none of John's own files, so players download a smaller app, and everything in Genesis still looks and sounds right. A build that includes John is unchanged. Hiding John while the game runs is not enough, because assets are gathered during the build: one pure function decides, for a file and the set of hidden books, whether it is left out, and the build uses it.

**Blocked by:** 02 (Ordinary builds play as Genesis only)

**Status:** ready-for-agent

- [ ] An ordinary build has none of John's encounters, plan, verse text, verse recordings or maps, and would leave out his backgrounds and story cards once they exist
- [ ] A question or answer recording is left out only when a hidden book uses it and nothing else does; one whose owner can't be found is kept
- [ ] All monster art is kept: every monster John uses today is also in Genesis
- [ ] Unit tests run the function over the project's real asset list: every recording that Genesis and its Cave Run need is kept, every John verse recording and map is left out, a recording used by both books is kept, and an unknown one is kept
- [ ] A build that includes John still has all of his files
- [ ] A Genesis passage has been played in an ordinary build, with its verses, questions and answers read by the recorded voice
- [ ] Lint, typecheck, content validation and unit tests pass
