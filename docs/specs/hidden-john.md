# Spec: John joins `main` as a hidden book

Status: **ready-for-agent** (2027-01-01). Covers step 1 of `docs/big-projects-plan.md` only. Words in bold
are in `GLOSSARY.md`. Follows `docs/adr/0001-john-is-a-book-download-on-android.md`.

## Problem Statement

The Gospel of John lives on its own branch, 89 commits ahead of `main`. Its 102 passages are drafts: nobody
has reviewed them all, and they have no backgrounds or story cards. The first **store release** is Genesis
only, so John can't go out yet. But the longer the two branches stay apart, the more they clash: both have
already changed the same monsters, and every shared improvement has to be merged by hand.

Merging as things stand would give every player an unfinished John after Joseph, and add its recordings and
maps to an app that has to stay under 150 MB.

## Solution

John merges into `main` as a **hidden book**. Everyone works on one branch. Developers, reviewers and testers
can play John; players of a store release see a complete Genesis game with no sign of John, and John's files
are not in the app they download. Including John is a deliberate choice made when building; forgetting to
choose gives the safe result, a build without John.

## User Stories

### Players of a store release

1. As a player, I want Genesis to play exactly as it did before the merge, so that John's arrival breaks
   nothing for me.
2. As a player who finishes Joseph, I want the story to end cleanly, so that I am not sent to something
   unfinished.
3. As a player who finishes Joseph, I want no signpost to John on the map, so that I don't tap something that
   leads nowhere.
4. As a player, I want the list of maps to show only Beginnings and Joseph in Egypt, so that every map I see
   can be played.
5. As a player, I want no "coming soon" places for John, so that the game feels finished.
6. As a player, I want Story Cards to show and count only Genesis passages, so that I can complete the wall.
7. As a player, I want the blessings and recipes that I can find to come only from passages I can play, so
   that nothing is out of reach.
8. As a player, I want every Genesis verse, question and answer still read aloud by the recorded voice, so
   that leaving John out doesn't silence anything.
9. As a player, I want every Genesis monster to look and sound right, including those John also uses, so that
   fights are not missing their art.
10. As a player on a slow or limited connection, I want John's files left out, so that the download stays small.
11. As a parent, I want my child to see only passages that are meant to be released, so that unreviewed
    Scripture text never reaches them.

### Testers and reviewers

12. As a tester, I want **test builds** to contain John, so that I can play it before it is released.
13. As a tester, I want John to open after Joseph in a test build, so that I see it as players later will.
14. As a tester, I want John's passages to work offline in a test build, so that I don't depend on the book
    download, which does not exist yet.
15. As a tester who moves from a build with John to one without, I want the app to open normally and keep my
    saved progress, so that switching builds costs me nothing.
16. As a tester who moves back to a build with John, I want my John wins still there, so that I can carry on.
17. As a reviewer, I want the content review page to list John's verses, questions, answers and recordings, so
    that I can review them from `main`.

### Developers

18. As a developer, I want John on `main`, so that I stop merging two long-lived branches.
19. As a developer, I want the dev server to include John without extra steps, so that I can work on it.
20. As a developer, I want an ordinary build to leave John out, so that forgetting a setting can't release it.
21. As a developer, I want one setting to decide whether John is included, so that the map, content and files
    can't disagree.
22. As a developer, I want John's content checked on every change even though it is hidden, so that it doesn't
    quietly break while it waits.
23. As a developer, I want the tests to run with John included by default, so that its existing tests keep
    their value.
24. As a developer, I want unit tests that run with John hidden, so that I know the Genesis-only game works.
25. As a developer, I want a recording used by both books to stay in every build, so that hiding John can't
    remove a Genesis recording.
26. As a developer, I want the rhino and beetle to keep both branches' improvements, so that the merge doesn't
    undo finished art.
27. As a developer, I want switching John on later to be a small change, so that its release isn't another
    project.
28. As a developer, I want another book to be hidden the same way, so that the next one needs no new system.
29. As a developer or agent, I want the project documents to describe the new rules, so that nobody follows
    the old ones.

## Implementation Decisions

### The merge

- Order: bring the planning branch into `main`, merge `main` into `john`, fix and check everything there, and
  only then merge `john` into `main`. The planning branch also holds the rhino and beetle charge fix, which
  `main` does not have yet.
- **John must already be hidden when it reaches `main`.** The hiding work is done on `john`, before the last
  merge, so that `main` is never in a state that would release John.
- A trial merge on 2027-01-01 found three conflicts:
  - **The rhino and beetle sheets.** Each side changed different parts: `john` gave all monsters a shared
    bursting death, and the planning branch gave these two a new charge. Choosing either file loses work.
    Start from the sheets with the new charge and run the shared death step on them again; don't edit them by
    hand. They stay drafts until a person approves them.
  - **The list of animation states that the monster code records for tests.** Keep both: `john`'s extra moves
    and the new `run` state.
- Genesis keeps the 32 kbps narration, which comes with `john`.

### The setting

- One build setting lists which hidden books to include. It is empty by default, so an ordinary build is
  Genesis only. It works by book, not by a John-only switch.
- It is separate from the setting that turns on test hooks: a build can have either without the other.
- Who includes John:

  | Build                                      | John     |
  | ------------------------------------------ | -------- |
  | Ordinary web build, native sync, CI builds | Left out |
  | Dev server and content review page         | Included |
  | Unit tests and browser tests               | Included |
  | Test builds sent through Firebase          | Included |
  | Native runs with test hooks                | Included |

- Both Firebase scripts (Windows and cross-platform) use the ordinary native sync today, so both must ask for
  John. Otherwise testers would silently lose it.
- iPhone follows the same default. Building John into the iPhone app happens when John is switched on.

### Hiding John in the game

- The content service is where a book is included or left out. With John left out, its encounters, plan, verse
  text and rewards don't exist for the rest of the game. Most screens, Story Cards among them, already work
  from that list and need no rule of their own.
- **The maps need their own rule.** They are fixed data, not built from the content, and a place whose passage
  is missing shows as "coming soon". A hidden book's maps and places must be absent from the list of maps,
  signposts, reveals, the choice of starting map and "next passage".
- The map rules stay pure: they are given which books are hidden and never read the build setting themselves.
- Asking for a John map or passage in a build without John, such as through a saved value, falls back to the
  nearest normal Genesis behaviour and never crashes.

### Leaving the files out

- Assets are gathered when the app is built, so hiding John while the game runs does not make the app smaller.
  The files must be left out during the build.
- One pure function decides, for a file and the set of hidden books, whether it is left out. The build uses it;
  tests call it directly.
- Left out: John's encounters, plan, verse text, verse recordings and maps, and any backgrounds and story cards
  it has by then.
- **Question and answer recordings need care.** They are named by a code made from their words, not by book, and
  all books share one folder. Leave one out only when a hidden book uses it and nothing else does. If its
  owner can't be found, keep it.
- **Monster art is not left out.** Every monster John uses today is also in Genesis. A monster used only by a
  hidden book becomes a case for this function when John gets its own.
- The indexes of recordings hold the text that each one reads, so John's entries are removed from them too, by
  the same rule as the recordings: shared and unknown ones are kept.

### Saves

- The save format doesn't change. John's progress stays in the save when John is hidden, and is ignored by
  the map and Story Cards.

### Documents to update in the same work

- The design document: "work fully offline", the Genesis passages listed as "not built yet" (Genesis stays at
  68), and the later phase about Genesis 12–50 and Exodus.
- John's own plan: drop the rule that it waits for its backgrounds before merging.
- The project instructions: the new setting, which builds include John, and how Jesus is shown (never drawn).
- The smooth-foe and story-card skills: the new approval steps.
- The test build guide: test builds include John.

## Testing Decisions

- **Unit tests only**, as agreed. A good test here gives the rules a set of hidden books and checks what the
  player would get. It doesn't check how the setting is read or which helper was called.
- Tested with John hidden:
  - **Content:** only the 68 Genesis passages exist; all content rules still pass; every recipe can still be
    made from what Genesis gives.
  - **Maps:** after Joseph is won, only the two Genesis maps are available, with no signpost to John, no John
    place in any state, and no next passage.
  - **Story Cards:** the groups and the total are Genesis only.
  - **Saves:** a save with John wins loads, starts on a Genesis map and keeps those wins.
  - **Files:** run the leave-out function over the project's real asset list. Every verse, question and answer
    recording that Genesis and its Cave Run need is kept; every John verse recording and map is left out; a
    recording used by both books is kept; an unknown recording is kept.
- Tested with John included: the existing tests, unchanged in meaning. Also that with nothing set, the books
  included are Genesis only.
- Prior art: the unit tests for content, world maps, story cards, narration clips and map art. Several already
  compare the content with the real files on disk.
- Existing browser tests keep running, with John included. No new ones are added.
- **What this does not prove:** that the finished app really lacks John's files. Before calling the work done,
  make one ordinary build by hand, look for John's recordings and maps in its output, and write down its size.
  The plan expects about 113 MB; the limit is 150 MB.

## Out of Scope

- The book download for Android, and anything that fetches John after installing.
- Switching John on, for Android or iPhone.
- Reviewing or changing John's verses, questions and answers.
- John's backgrounds, story cards and moving cards; new or redrawn monsters, beyond rebuilding the two sheets.
- The online review page.
- The Android store release itself: signing, store page and upload.
- New Genesis passages, and Exodus.
- Telling players that John is coming.

## Further Notes

- **Done when:** `john` is merged into `main`; lint, typecheck, unit tests and content checks pass; CI passes on
  `main`, including its browser tests; the hand check above is written down; and the documents are updated.
- Sizes are estimates from the plan. On `john` today, verse recordings for John are about 27 MB and its maps
  under 1 MB. Question and answer recordings for both books together are about 61 MB; John's share has not been
  measured.
- John's text, questions and art remain AI drafts. Merging them does not mean they were reviewed.
