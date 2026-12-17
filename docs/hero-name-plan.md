# Plan: the player names their hero

Status: **built (2026-12-17).** Decisions: the name shows in every place below; Skip is allowed ("Pilgrim"); the angel never says the name. Differences from the plan: the Settings button sits beside Reset (the top row was full), and "For Sam" is a heading in the angel's speech bubble (over the gift it covered her face).

## Flow

New player: Title → Choose your hero → **Name your hero** (new) → Guardian angel intro → Map.

- `HeroSelectScene.choose()` currently goes straight to `intro` on first pick. It will go to a new
  `heroName` scene instead, which then goes on to `intro` (or to `introNext`), the same way.
- `TitleScene.runOff()` resume logic gets one more step: hero chosen but no name yet → `heroName`
  (the app was closed on that screen), then the intro as today.
- Settings gets a "Name: Sam ›" button beside "Hero: Boy ›" that opens the same screen with a Back
  button (registry `heroNameNext = 'settings'`, mirroring `heroSelectNext`). The Character screen
  ("Your Hero") gets the same "Change name" link.

## Save data (`src/core/progress/progress.ts`)

- Add `settings.heroName: z.string().nullable().catch(null)`, default `null`. Settings survive
  `resetProgress`, so the name does too (same as the hero choice). No save version bump: `.catch`
  fills it in for existing saves.
- New pure module `src/core/progress/heroName.ts`:
  - `cleanHeroName(raw): string | null`: trims, collapses spaces, keeps letters (any language),
    spaces, `-` and `'`, max 12 characters; `null` if nothing is left.
  - `displayName(settings): string`: the name, or a fallback (`"Pilgrim"`, matching the angel's
    "little pilgrim") for saves made before this feature and for skipped names.
  - `withName(text, name)`: fills a `{name}` placeholder in a line.
- Unit tests in `tests/unit/heroName.test.ts` (cleaning, length, emoji/digits rejected, fallback,
  placeholder fill) and a `progress.test.ts` case that an old save loads with `heroName: null`.
- The name stays on the device only (local save), never sent anywhere.

## The new screen (`src/scenes/menus/HeroNameScene.ts`)

- Same look as Choose your hero: garden backdrop, title "What is your name?", the chosen hero idling
  on a parchment card, the name in large letters under it, and a big **Start ›** button (disabled
  until the name is valid). A small "Skip" keeps the "Pilgrim" fallback, so a child who can't type
  yet is never stuck.
- Text input: Phaser has no text field, so the screen places a real HTML `<input>` over the game
  (needed to bring up the phone's keyboard, including on iOS). Options:
  1. Turn on Phaser's DOM container (`dom: { createContainer: true }` in `src/main.ts`) and use
     `this.add.dom()`. It scales with the game automatically.
  2. A plain absolutely-positioned `<input>` added to `#game` and removed on scene shutdown.
     Recommended: option 1, it handles scaling and is built into Phaser (no new dependency).
- Input attributes: `maxlength=12`, `autocapitalize="words"`, `autocomplete="off"`,
  `autocorrect="off"`, `enterkeyhint="done"`; Enter submits. In landscape the keyboard covers
  the lower half, so the input and Start button sit in the top half while it is open.
- Back button only when opened from Settings or Character (a new player must name or skip).
- Debug: `?scene=heroName`, and a `?name=Sam` debug param (in `core/debugParams.ts`) so e2e and
  screenshots don't need typing. `autoAnswer=correct` fills "Pilgrim" and continues, like the intro.
- `TestState`: `scene: 'heroName'`, `targets` for `input`, `start`, `skip`, `back`.

## Where the name shows

The angel's lines are recorded clips (`introClip`, "ANGEL <id>" keys), so the narrator cannot say
a typed name. The name is therefore shown on screen only, in places that aren't read aloud, and the
recorded lines stay as they are:

| Place                               | Change                                                                                                             |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Guardian angel intro (`IntroScene`) | A short on-screen greeting card before the first line: "Welcome, Sam!" (no voice). The spoken lines are unchanged. |
| Angel presents armor (`Angel.ts`)   | A caption over the gift: "For Sam" above the armor piece. Spoken line unchanged.                                   |
| Character screen (`CharacterScene`) | Title "Your Hero" → "Sam" (fallback "Your Hero"), plus "Change name".                                              |
| Map HUD (`src/scenes/map/`)         | Name on a small parchment tag by the hero's portrait or stars counter.                                             |
| Battle result (`ResultPanel.ts`)    | "Victory!" stays; a line under it: "Well done, Sam!" / "Keep going, Sam!"                                          |
| Cave Run end panel                  | Same line as the battle result.                                                                                    |
| Title screen                        | "Continue" → "Continue, Sam" once a name exists.                                                                   |
| Settings                            | "Name: Sam ›" button.                                                                                              |

Lines that use the name live in `core/` as templates with `{name}` (drafts until reviewed), filled
by `withName`, so scenes hold no wording rules.

## Tests and checks

- Unit: `heroName.test.ts`, progress load/default cases, `debugParams.test.ts` for `name`.
- E2E (`tests/e2e/heroName.spec.ts`): fresh save → choose hero → type a name → intro starts and
  `__TEST__.save.settings.heroName` is set; Skip gives the fallback; Settings → change name → back
  to Settings; the result panel shows the name (`?name=Sam&scene=battle&autoAnswer=correct`).
- Update `intro.spec.ts` / `hero.spec.ts` where they expect hero select to go straight to the intro.
- Screenshots of the new screen with the keyboard closed, plus on the Android emulator with the
  keyboard open (check it doesn't cover the input).
- `docs/DESIGN.md` and `CLAUDE.md` debug-param list get the new scene and `name` param.

## Open questions

Decided 2026-12-17 (see Status): the name shows everywhere above, Skip is allowed ("Pilgrim"), and
the angel never says it.

1. ~~Name everywhere in the table above, or fewer places to start?~~ Everywhere.
2. ~~Allow Skip (fallback "Pilgrim"), or require a name?~~ Skip allowed.
3. ~~Should the angel ever _say_ the name?~~ No.
