# The Gospel of John (plan)

Status (2026-12-25): **all 102 passages built as DRAFTS for human review** on branch `john`, cut
from `main`: text, questions, monsters (`docs/john-encounters.md`), fifteen backgrounds and three
maps. The user asked for the whole book in one go, so the pilot gate and the up-front approvals
below were skipped: every passage marked `hard` or `grown-up` still needs a person to read it. The
sections below are the plan as first written; where they differ from `docs/big-projects-plan.md`
(2027-01-01), that plan is right.

John goes into `main` now as a **hidden book** (`GLOSSARY.md`): ordinary builds leave it out, and it does
not wait for its backgrounds or story cards. It is switched on when two people have reviewed every verse,
question and answer, every passage has its background and story card, and the book download works on
Android (`docs/adr/0001-john-is-a-book-download-on-android.md`).

## Does it match the smooth-art game? (2027-01-01)

`main` was merged into `john` on 2027-01-01. Checked against how the game looks and works now:

| Area                         | State         | What is left                                                                                                                                                                                                                                                                                                                                   |
| ---------------------------- | ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Verses, questions, narration | Matches       | Human review. Nothing had to be recorded again                                                                                                                                                                                                                                                                                                 |
| Maps                         | Matches       | Repainted smooth, with a garden tomb and the same white temple on all three                                                                                                                                                                                                                                                                    |
| Monsters                     | Matches       | Every picture used is a smooth one, with its habits. New looks: `docs/john-new-monsters.md`                                                                                                                                                                                                                                                    |
| Fight balance                | Matches       | One foe eased (Missed-It Moth, `jhn-026`, attack 13 to 12) now that monsters have habits                                                                                                                                                                                                                                                       |
| **Passage backgrounds**      | **Described** | All 102 show a plain sky until they are painted. Each has its description in `art/scenes-painted/scenes.json` (draft, 2027-01-01): on the PC, `paint_scenes.py --paint missing`. Look first at 001, 022, 029, 047 and 094                                                                                                                      |
| **Story cards**              | **Half done** | All 102 have a glass scene in code (84 drafts; the 18 `hard` or `grown-up` ones picked by the user, 2027-01-01). Each has its description in `art/story-cards-painted/cards.json` (draft) and still needs its storybook painting (`/story-card` step 7), checked against `docs/john-card-notes.md`; until then the game shows the plain window |
| Birds in the sky             | Check         | Nicodemus comes at night (`jhn-011`, `jhn-012`), but `jerusalem` draws day birds: add them to `NO_BIRDS` when their pictures are painted                                                                                                                                                                                                       |
| App size                     | Watch         | Assets are about 183 MB, 117 of them narration. Backgrounds and cards at Genesis's sizes add about 33 MB. John's share is a book download on Android, so it is not in the app's 150 MB                                                                                                                                                         |

The sections below are from 2026-12-25 and describe the older pixel art.

## Decisions (2026-12-25)

1. **Scope: all of John**, 879 verses, built in order in small finished batches until the weekly
   usage limit stops the work, then carried on from the next batch.
2. **Opens after Joseph** (wins `gen-168`). The hero arrives with every armor piece.
3. **The cross is told gently, with fights.** Truthful, no graphic detail. The foes are fear,
   denial and darkness, never people.
4. **"The Jews"** (WEB) becomes "the Jewish leaders" only where the passage means the leaders;
   elsewhere "the Jewish people" or "the crowd". Every choice is listed for human review.

## Are we ready?

Mostly. The retelling, planning, narration, encounter and review tools all work for any book. On
2026-12-25 the typecheck, content validation and all 514 unit tests passed on `foe-art-smooth` with
its uncommitted foe work; the checks have not been run on the `john` branch itself, nor has e2e.

| Area                 | State       | What is needed                                                                                                                                                   |
| -------------------- | ----------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Source text          | **Blocked** | `fetch_web.py JHN` finds nothing: eBible's file calls John `JOH`, the game calls it `JHN`. Needs a code table (step 1). The text itself is there, all 879 verses |
| App size             | Settled     | Settled on 2027-01-01: narration is 32 kbps, and John is a book download on Android, outside the app's 150 MB (step 2)                                           |
| Retelling style      | Gap         | `STYLE.md` only covers Genesis words. John needs its own (step 3)                                                                                                |
| Passage plan         | Draft below | Checked against the WEB text, approved, then written to `content/plans/JHN.json`                                                                                 |
| Map code             | Gap         | Two maps today, with Joseph's road built in by name. John needs three more (step 4)                                                                              |
| Content tests        | Gap         | `content.test.ts` lists every encounter's passage and setting as if all were Genesis; the lists need splitting by book                                           |
| Backdrops            | Gap         | A few existing ones fit; about nine new ones (step 5)                                                                                                            |
| Foes                 | Enough      | Existing sprites can cover John. Purpose-made foes can come later. Smooth foe art is still in progress on `foe-art-smooth`                                       |
| Rewards              | Gap         | Every passage must award a blessing or recipe, and by the end of Joseph all 14 recipes are found and every slot can be full (step 4)                             |
| Narration, questions | Ready       | Same tools and rules as Genesis. The recording environment is in the main checkout, not in this worktree                                                         |

## Before the first passage

### 1. Source text

Map the game's book codes to eBible's in `scripts/content/fetch_web.py`. The two differ for 11
books: SNG→SOL, EZK→EZE, JOL→JOE, NAM→NAH, MRK→MAR, JHN→JOH, PHP→PHI, JAS→JAM, 1JN→1JO, 2JN→2JO,
3JN→3JO. Then save `content/source/web/JHN.txt`.

### 2. App size

**Settled on 2027-01-01:** narration is 32 kbps, John is a book download on Android and is built into the
iPhone app. Needing Wi-Fi once for a later book on Android is accepted
(`docs/adr/0001-john-is-a-book-download-on-android.md`). What follows is how it looked before.

Measured on 40 existing clips (now about 57 kbps); totals are estimates that count about 35 MB for
everything that isn't narration:

| Narration quality | Genesis | John  | Whole app |
| ----------------- | ------- | ----- | --------- |
| As now (57 kbps)  | 74 MB   | 105MB | ~214 MB   |
| About 35 kbps     | 45 MB   | 64 MB | ~144 MB   |
| About 24 kbps     | 31 MB   | 44 MB | ~110 MB   |

Make a short listening sample of the same verses at all three, and let the user pick by ear. Then
set it in `narrate.py` and record Genesis again at that setting from the model (not by squeezing
the MP3s a second time). If neither lower setting sounds good enough, John's audio has to become a
separate download, which is a new feature (since decided, see above).

### 3. Retelling rules for John

Add to `STYLE.md`, as drafts to approve:

- **Jesus's words stay his.** Keep the "I am" sayings, "Truly, truly" and the picture language
  (bread, light, shepherd, vine) as pictures. Never explain the picture inside the verse.
- **Keep, and explain once per passage:** the Word, Messiah, Rabbi, Pharisees, Passover, baptize,
  Son of Man, eternal life, sign, Counselor (the Holy Spirit), crucify.
- **"The Jews":** decision 4 above.
- **People:** the woman at the well, the woman in chapter 8 and Judas are told plainly, without
  adding blame the verse does not give.

Two standing rules for the art: **Jesus is never drawn and never a fighter**, and no foe stands for
the Jewish people, the leaders, Pilate, Judas or the soldiers.

### 4. Maps and rewards

102 stops are too many for one map. At Joseph's spacing the art would be about 5,450 px wide, past
the 4,096 px texture limit of many phones. So John is three maps, each about the size of Joseph's:

| Map id   | Title                 | Passages        | Opens after |
| -------- | --------------------- | --------------- | ----------- |
| `john-1` | John 1–6 · Signs      | jhn-001–jhn-034 | `gen-168`   |
| `john-2` | John 7–12 · The Light | jhn-035–jhn-067 | `jhn-034`   |
| `john-3` | John 13–21 · The Hour | jhn-068–jhn-102 | `jhn-067`   |

- `worldMap.ts`: turn Joseph's one-off road code into a road any map can have, then add the three
  maps. Stops with no passage yet already show as "coming soon", so a half-built John is playable.
- `MapScene`: the map button steps through maps one at a time, which is slow with five; add a
  small list to pick from.
- `paint_map.py`: three new layouts (Galilee and its lake, Judea and Jerusalem, the city and the
  garden tomb).
- Tests: opening after `gen-168`, each map's states, and an e2e that travels to John.
- **Rewards (recommended):** keep giving the eight existing blessings, so no engine change is
  needed. Many will be spares by then; add something new only if playtests say John feels
  unrewarding.
- **Difficulty (recommended):** same foe HP and attack as Joseph. The balance tests check a hero
  with no blessings, so they won't notice a fully forged hero finding John easy; playtest that.

### 5. Backdrops

Reuse `deep` and `light` for the opening verses. New, painted by `paint_backdrops.py`, each made in
the batch that first needs it: `jordan`, `cana`, `temple`, `well`, `galilee` (day, and a night
storm), `jerusalem`, `bethany`, `upper-room`, `gethsemane`, `golgotha` (a dark hill, seen from far
off), `garden-tomb`. That is eleven names; the aim is nine by sharing `cana` with `bethany` and
`jerusalem` with `upper-room` if they look right.

## How each batch runs

About five passages at a time, always finished before the next starts, so stopping at any point
leaves a working game:

1. Retell with `/retell` from `JHN.txt`, then its meaning check. The skill commits to `main` by
   default; here it commits to `john`.
2. Write the encounters: 1–4 sections, foes, orbs, at least 6 questions and 2 per section.
3. Paint a backdrop if the batch needs a new one, and look at it.
4. Record narration, run `npm run validate:content`, lint, typecheck, unit and e2e tests.
5. Commit as **DRAFT for human review**, and tick the batch off here.

To let batches run without stopping, the user approves the whole passage split and every flagged
passage **once, up front**. Merge `john` into `main` at the end of each map, after review. Merge
`foe-art-smooth` into `main` first: both branches touch `schema.ts` and the foe lists.

**Pilot gate:** stop after John 1 (jhn-001–jhn-007) for the user to play and read it. Fixing the
tone there is much cheaper than after 102 passages.

## Passages (draft split)

102 passages, 8.6 verses on average, no verse left out. Titles and splits are a draft from the
book's known outline, to be checked against the WEB text before approval.

Flags: `grown-up` = told gently, worth a careful read. `hard` = needs its own yes from the user.

### Map 1 · John 1–6

| Id      | Title                      | Passage     | Flag     |
| ------- | -------------------------- | ----------- | -------- |
| jhn-001 | In the Beginning, the Word | JHN 1:1-5   |          |
| jhn-002 | The True Light             | JHN 1:6-13  |          |
| jhn-003 | The Word Became Flesh      | JHN 1:14-18 |          |
| jhn-004 | A Voice in the Wilderness  | JHN 1:19-28 |          |
| jhn-005 | The Lamb of God            | JHN 1:29-34 |          |
| jhn-006 | Come and See               | JHN 1:35-42 |          |
| jhn-007 | Under the Fig Tree         | JHN 1:43-51 |          |
| jhn-008 | Water into Wine            | JHN 2:1-12  |          |
| jhn-009 | My Father's House          | JHN 2:13-17 |          |
| jhn-010 | Three Days                 | JHN 2:18-25 |          |
| jhn-011 | Born Again                 | JHN 3:1-8   |          |
| jhn-012 | Lifted Up                  | JHN 3:9-15  |          |
| jhn-013 | God So Loved the World     | JHN 3:16-21 |          |
| jhn-014 | He Must Grow Greater       | JHN 3:22-30 |          |
| jhn-015 | From Above                 | JHN 3:31-36 |          |
| jhn-016 | Living Water               | JHN 4:1-10  |          |
| jhn-017 | The Woman at the Well      | JHN 4:11-18 | grown-up |
| jhn-018 | Spirit and Truth           | JHN 4:19-26 |          |
| jhn-019 | Fields Ready for Harvest   | JHN 4:27-38 |          |
| jhn-020 | The Town Believes          | JHN 4:39-45 |          |
| jhn-021 | Your Son Lives             | JHN 4:46-54 |          |
| jhn-022 | Pick Up Your Mat           | JHN 5:1-9   |          |
| jhn-023 | Healed on the Sabbath      | JHN 5:10-18 |          |
| jhn-024 | The Father and the Son     | JHN 5:19-29 |          |
| jhn-025 | A Greater Witness          | JHN 5:30-38 |          |
| jhn-026 | The Scriptures Speak       | JHN 5:39-47 |          |
| jhn-027 | Five Loaves and Two Fish   | JHN 6:1-9   |          |
| jhn-028 | Twelve Baskets Left        | JHN 6:10-15 |          |
| jhn-029 | Walking on the Water       | JHN 6:16-21 |          |
| jhn-030 | Food That Lasts            | JHN 6:22-29 |          |
| jhn-031 | The Bread of Life          | JHN 6:30-40 |          |
| jhn-032 | Bread from Heaven          | JHN 6:41-51 |          |
| jhn-033 | A Hard Teaching            | JHN 6:52-59 | grown-up |
| jhn-034 | Words of Eternal Life      | JHN 6:60-71 |          |

### Map 2 · John 7–12

| Id      | Title                     | Passage      | Flag     |
| ------- | ------------------------- | ------------ | -------- |
| jhn-035 | Not Yet My Time           | JHN 7:1-9    |          |
| jhn-036 | Teaching at the Feast     | JHN 7:10-18  |          |
| jhn-037 | Judge What Is Right       | JHN 7:19-24  |          |
| jhn-038 | Where Is He From?         | JHN 7:25-31  |          |
| jhn-039 | Rivers of Living Water    | JHN 7:32-39  |          |
| jhn-040 | The Crowd Is Divided      | JHN 7:40-53  |          |
| jhn-041 | The First Stone           | JHN 8:1-11   | hard     |
| jhn-042 | The Light of the World    | JHN 8:12-20  |          |
| jhn-043 | From Above, Not Below     | JHN 8:21-30  |          |
| jhn-044 | The Truth Sets You Free   | JHN 8:31-38  |          |
| jhn-045 | Whose Children?           | JHN 8:39-47  | hard     |
| jhn-046 | Before Abraham, I Am      | JHN 8:48-59  | grown-up |
| jhn-047 | Mud on His Eyes           | JHN 9:1-7    |          |
| jhn-048 | Is This the Same Man?     | JHN 9:8-17   |          |
| jhn-049 | Now I See                 | JHN 9:18-25  |          |
| jhn-050 | Thrown Out                | JHN 9:26-34  |          |
| jhn-051 | Lord, I Believe           | JHN 9:35-41  |          |
| jhn-052 | The Gate for the Sheep    | JHN 10:1-10  |          |
| jhn-053 | The Good Shepherd         | JHN 10:11-18 |          |
| jhn-054 | My Sheep Hear My Voice    | JHN 10:19-30 |          |
| jhn-055 | Stones in Their Hands     | JHN 10:31-42 |          |
| jhn-056 | Lazarus Is Sick           | JHN 11:1-10  |          |
| jhn-057 | Let Us Go to Him          | JHN 11:11-16 |          |
| jhn-058 | The Resurrection and Life | JHN 11:17-27 |          |
| jhn-059 | Jesus Wept                | JHN 11:28-37 |          |
| jhn-060 | Lazarus, Come Out!        | JHN 11:38-44 |          |
| jhn-061 | The Plot                  | JHN 11:45-57 | grown-up |
| jhn-062 | Mary's Perfume            | JHN 12:1-8   |          |
| jhn-063 | The King on a Donkey      | JHN 12:9-19  |          |
| jhn-064 | A Grain of Wheat          | JHN 12:20-26 |          |
| jhn-065 | A Voice from Heaven       | JHN 12:27-36 |          |
| jhn-066 | Afraid to Say So          | JHN 12:37-43 |          |
| jhn-067 | I Came to Save            | JHN 12:44-50 |          |

### Map 3 · John 13–21

| Id      | Title                     | Passage      | Flag     |
| ------- | ------------------------- | ------------ | -------- |
| jhn-068 | Washing Their Feet        | JHN 13:1-11  |          |
| jhn-069 | Do As I Have Done         | JHN 13:12-20 |          |
| jhn-070 | And It Was Night          | JHN 13:21-30 | grown-up |
| jhn-071 | A New Commandment         | JHN 13:31-38 |          |
| jhn-072 | The Way, Truth and Life   | JHN 14:1-7   |          |
| jhn-073 | Show Us the Father        | JHN 14:8-14  |          |
| jhn-074 | Another Helper            | JHN 14:15-24 |          |
| jhn-075 | My Peace I Give You       | JHN 14:25-31 |          |
| jhn-076 | The True Vine             | JHN 15:1-8   |          |
| jhn-077 | Love One Another          | JHN 15:9-17  |          |
| jhn-078 | When the World Hates You  | JHN 15:18-27 | grown-up |
| jhn-079 | The Spirit of Truth       | JHN 16:1-11  | grown-up |
| jhn-080 | Sorrow Turned to Joy      | JHN 16:12-22 |          |
| jhn-081 | I Have Overcome the World | JHN 16:23-33 |          |
| jhn-082 | Jesus Prays               | JHN 17:1-8   |          |
| jhn-083 | Keep Them Safe            | JHN 17:9-19  |          |
| jhn-084 | That They May Be One      | JHN 17:20-26 |          |
| jhn-085 | Torches in the Garden     | JHN 18:1-11  | grown-up |
| jhn-086 | Peter by the Fire         | JHN 18:12-18 |          |
| jhn-087 | Before the Rooster Crows  | JHN 18:19-27 | grown-up |
| jhn-088 | What Is Truth?            | JHN 18:28-40 | grown-up |
| jhn-089 | A Crown of Thorns         | JHN 19:1-7   | hard     |
| jhn-090 | Pilate Decides            | JHN 19:8-16  | grown-up |
| jhn-091 | The Cross                 | JHN 19:17-24 | hard     |
| jhn-092 | It Is Finished            | JHN 19:25-30 | hard     |
| jhn-093 | Blood and Water           | JHN 19:31-37 | hard     |
| jhn-094 | Laid in the Tomb          | JHN 19:38-42 | grown-up |
| jhn-095 | The Empty Tomb            | JHN 20:1-10  |          |
| jhn-096 | Mary!                     | JHN 20:11-18 |          |
| jhn-097 | Peace Be with You         | JHN 20:19-23 |          |
| jhn-098 | Thomas Believes           | JHN 20:24-31 |          |
| jhn-099 | Nets Full of Fish         | JHN 21:1-6   |          |
| jhn-100 | Breakfast on the Shore    | JHN 21:7-14  |          |
| jhn-101 | Do You Love Me?           | JHN 21:15-19 |          |
| jhn-102 | Follow Me                 | JHN 21:20-25 |          |

Note on jhn-041: many of the oldest copies of John don't have 7:53–8:11, and most Bibles say so in
a footnote. Keeping it is recommended, but it is the user's call. (A passage can't cross chapters,
so 7:53 is read at the end of jhn-040.)

Note on jhn-089 to jhn-093: the fights are the hero's own fear, sorrow turning to despair, and the
dark. No win screen or foe name may suggest that the hero saves Jesus or stops the cross.

## Order of work

1. Merge `foe-art-smooth` when the foe work is done, then bring `main` into `john`.
2. Source text fix, narration quality choice, style rules (steps 1–3).
3. Check the split against the text, get it approved once, write `content/plans/JHN.json`.
4. Map code, the first John map, tests split by book (step 4).
5. Pilot: jhn-001 to jhn-007, then stop for review.
6. The rest in order, about five passages a batch, until the usage limit; carry on from there.
