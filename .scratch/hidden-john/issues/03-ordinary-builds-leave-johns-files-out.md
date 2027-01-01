# 03: Ordinary builds leave John's files out

**Spec:** `docs/specs/hidden-john.md` ("Leaving the files out")

**What to build:** An ordinary build contains none of John's own files, so players download a smaller app, and everything in Genesis still looks and sounds right. A build that includes John is unchanged. Hiding John while the game runs is not enough, because assets are gathered during the build: one pure function decides, for a file and the set of hidden books, whether it is left out, and the build uses it.

**Blocked by:** 02 (Ordinary builds play as Genesis only)

**Status:** resolved

- [x] An ordinary build has none of John's encounters, plan, verse text, verse recordings or maps, and would leave out his backgrounds and story cards once they exist
- [x] A question or answer recording is left out only when a hidden book uses it and nothing else does; one whose owner can't be found is kept
- [x] All monster art is kept: every monster John uses today is also in Genesis
- [x] Unit tests run the function over the project's real asset list: every recording that Genesis and its Cave Run need is kept, every John verse recording and map is left out, a recording used by both books is kept, and an unknown one is kept
- [x] A build that includes John still has all of his files
- [x] A Genesis passage has been played in an ordinary build, with its verses, questions and answers read by the recorded voice
- [x] Lint, typecheck, content validation and unit tests pass

## Comments

- 2027-01-01: merged into `john`. Web build output: 118.8 MB (113.3 MiB) without John, 182.1 MB with him.
- The narration index still held the full text of John's verses, questions and answers. Ticket 05 asks for none of it in an ordinary build, so it is removed with the fixes from the code review.
- Not run here: the browser tests, native builds and anything on Windows.
- After the code review: an ordinary build's JavaScript holds none of John's 879 verses, and the web build output is 118.5 MB without John, 182.1 MB with him. Only the John maps' names and places remain, as fixed data.
