# Bible Quest — instructions for AI agents

Mobile-first (iOS + Android) Bible RPG built with **Phaser 3 + TypeScript + Vite**, packaged with **Capacitor 7**.
The design doc is the source of truth: `docs/DESIGN.md`. Read the relevant section before starting a task.

## Commands

| Task                                       | Command                                                 |
| ------------------------------------------ | ------------------------------------------------------- |
| Dev server (phone on LAN can open it)      | `npm run dev`                                           |
| Unit tests / with coverage                 | `npm test` / `npm run test:coverage`                    |
| E2E (phone-landscape Chromium + WebKit)    | `npm run test:e2e`                                      |
| Lint / typecheck / format                  | `npm run lint` / `npm run typecheck` / `npm run format` |
| Validate encounter content                 | `npm run validate:content`                              |
| Balance bot's report (docs/DESIGN.md §8.4) | `npx vite-node scripts/balance/report.ts quick`         |
| Build web + copy into native projects      | `npm run cap:sync`                                      |
| Same, with the hidden Gospel of John       | `npm run cap:sync:john`                                 |
| Run on Android emulator / iOS simulator    | `npm run android` / `npm run ios`                       |
| Android debug APK                          | `cd android && ./gradlew assembleDebug`                 |

Python commands here use `python` (this Windows PC); on macOS use `python3`.

Before saying a task is done, run: `npm run lint && npm run typecheck && npm run test:coverage && npm run test:e2e`.

## Architecture rules (enforced by ESLint where possible)

- `src/core/` = **pure TypeScript game rules**. No Phaser, no `@capacitor/*`, no imports from `scenes/` or `services/`. Everything in `core/` must be unit-tested (coverage thresholds in `vite.config.ts`).
- `src/scenes/` only render and forward input. No game rules in scenes.
- `src/services/` wrap platform/native features behind small interfaces. Native calls must be guarded with `Capacitor.isNativePlatform()` so the web build and tests still work.
- All randomness goes through `core/rng.ts` (`createRng(seed)`). Never call `Math.random()` in gameplay code.
- Design resolution 1280×720, `Scale.EXPAND`. Lay out from `this.scale.gameSize` and respect safe-area insets (`services/safeArea.ts`). Never hard-code positions near screen edges.
- Landscape only. System bars are hidden natively (Android `MainActivity`, iOS `Info.plist`), never from JS.

## Scripture and content rules (non-negotiable)

- Verse text is a **kid-friendly retelling** in `content/source/retelling/` (one verse per line; see its README and `STYLE.md`). Retell with the `/retell` skill, from the World English Bible saved in `content/source/web/` (`scripts/content/fetch_web.py`), never from memory: simple words, same meaning, nothing added or left out that changes the passage. Each retold passage is a **draft** until a human reviews it; say so when you commit.
- After changing any retold verse, or any question prompt or answer choice, re-record the narration (questions and answers are recorded to `src/assets/narration/lines/`): `.venv-narration/Scripts/python scripts/audio/narrate.py` with the eSpeak variables set (full command in the `/retell` skill; on macOS `.venv-narration/bin/python` without them) (Bella voice, Kokoro, setup in the script's header). A unit test fails while a verse has no up-to-date clip.
- Passages follow a plan: Genesis's in `docs/genesis-encounters.md` (id = its number there, `gen-019`); later books' in `content/plans/<BOOK>.json` (`src/core/content/plan.ts`; ids like `exo-001`), written by `/retell` once the user approves each cut. Retold verses must be read by a built encounter or a planned passage. The map is a tree of paths (`after` in `src/core/map/worldMap.ts`): add a new encounter there too.
- A passage may leave verses out (family lists, hard-for-children verses), only as its plan approves: `"EXO 6:1-13,26-30"`, shown to the player as "Exodus 6:1–13, 26–30". Section `verses` take the same form. Genesis has no gaps.
- The Gospel of John is built (`jhn-001`–`jhn-102`, every verse, three maps `john-1`–`john-3` after Joseph): plan in `docs/john-plan.md`, its monsters and backgrounds described in `docs/john-encounters.md`, its wording rules in `STYLE.md`. What it still lacks (smooth backgrounds, story cards) is at the top of the plan, and its new monsters in `docs/john-new-monsters.md`. **Jesus is never drawn: no hands, shadow, back or outline.** Objects, light, and other people's faces and poses show that He is there. He is never a fighter; no foe stands for people in the story; no foe or win screen may suggest that the hero stops the cross.
- John is a **hidden book** (words in `GLOSSARY.md`; list in `src/core/content/hiddenBooks.ts`): ordinary builds (`npm run build`, `cap:sync`, CI) leave it and its files out. The environment variable `VITE_INCLUDE_BOOKS=JHN` (not a `.env` file) includes it; the dev server, review page, tests, `npm run cap:sync:john`, the `android:test` and `ios:test` runs and test builds sent through Firebase already do. Never include it in a store release until `docs/big-projects-plan.md` says it is switched on.
- Encounter files (`content/encounters/<book>/<id>.json`) store a passage reference like `"GEN 1:1-2"`, never verse text. The Zod schema rejects a `verses` field. `src/content/index.ts` resolves the text and validates every rule at startup.
- Run `npm run validate:content` after editing content. It checks the schema, that every `highlight` and orb `word` appears in the verse text, unique ids, and canonical order.
- Each encounter splits its passage into 1–4 `sections` (verse range, foe, orbs), read and fought in turn. Every question has a `section`: it must be answerable from the verses read by then, and its `highlight` must appear word for word in that section or an earlier one. At least 2 questions per section.
- Foes are personified obstacles, chaos, or temptations, never biblical people.
- AI-drafted questions are **drafts**: say so in the PR so a human reviews them.
- Content review page (dev only): `npm run dev`, open `/review.html`. Every verse, question and answer with its narration clip and an edit/note field per line. Edits save to `content/review/edits.json` (keys like `verse GEN 1:1`, `gen-002-q1 choice 0`; each keeps the `original` it was made against). `npx vite-node scripts/content/apply_review_edits.ts` applies those whose original still matches (`/retell` runs it first and acts on the notes).
- Online review page (a private Claude page with all of John, for two reviewers, notes only): built by `npx vite-node scripts/content/build_online_review.ts jhn` into `dist-review/` from `scripts/content/online-review/index.html`; its notes come back through `scripts/content/import_online_notes.ts`. Link and steps in `docs/big-projects-plan.md`.

## Testing and verification

- New `core/` logic ⇒ new Vitest tests in `tests/unit/`.
- New scene/UI behaviour ⇒ a Playwright test in `tests/e2e/` using the debug params and `window.__TEST__` (`services/testHooks.ts`). Add fields to `TestState` instead of scraping pixels.
- Debug URL params (dev and e2e builds only): `?scene= &encounter= &seed= &autoAnswer=correct|wrong &autoBlock=good|perfect &fast=1 &freeze=1 &fps=1 &specials= &hp= &faith= &narration=off &autoCollect=1 &unlockAll=1 &oneShot=1 &habits=off &map=egypt &name=Sam` (`hp`: the hero's starting health; `autoBlock`: every foe attack is met by a tapped block; `oneShot`: every damaging hit defeats the foe; `habits=off`: every foe just hits; `map`: which map `?scene=map` shows (genesis, egypt, john-1, john-2, john-3); `name`: the hero name shown, whatever the save says). Parsed in `core/debugParams.ts`.
- Hero animation viewer: `?scene=rig` (tap a clip to play it) or `?scene=rig&clip=slash` (contact sheet of frames). Check new or changed hero clips here before using them in scenes.
- Name your hero: `?scene=heroName` (after Choose your hero, before the intro; Settings → Name and the Character screen reopen it). The name is shown on screen only, never narrated; lines with `{name}` are drafts in `src/core/progress/heroName.ts`. The field is a real `<input>` (Phaser DOM container) so phones show their keyboard.
- Guardian angel intro: `?scene=intro` (first launch after Choose your hero; Settings → ▶ Intro replays it). Lines are drafts in `src/core/intro/introScript.ts`; `&autoAnswer=correct&autoCollect=1` plays it through by itself (without `autoCollect` it waits at the orbs).
- Revive prayer on its own: `?scene=revive` (the Lord's Prayer screen a fallen hero sees; tapping a line prays it and the angel reads it aloud, tapping a prayed line reads it again; clips `angel-prayer-N` from `src/core/content/prayer.ts`).
- Foe gallery: `?scene=foes` (one passage per screen with its three foes in its backdrop, each looping idle 5s → attack → 2s idle → hurt → 2s idle → death; tap or → for the next, `&encounter=gen-005` to start on one, `&freeze=1` for still screenshots; the buttons along the bottom, or keys 1–9, swap the loop for one animation on repeat: Idle, Move, Attack, Hurt, Death or Heavy (charge, a hit while charged, then the heavy attack), Guard or Trick). `&guide=all` (or a name) shows the foes that only have a pixel guide so far, listed in `src/scenes/debug/guideFoes.ts`; with `?scene=battle` it draws that guide in the fight. Local servers only: no build contains the guides.
- The Forge: `?scene=forge` (recipe book over a close-up of the forge's fire; recipes in `src/core/battle/recipes.ts`, forging rules in `core/progress/runes.ts`, which passages give recipes in each encounter's `recipe` field). See docs/DESIGN.md §2.5.
- Cave Run trial: `?scene=caverun` (`&encounter=cave-creation` picks the trial, `&autoAnswer=correct|wrong` plays it through, `&seed=` fixes questions and obstacles). Rules in `src/core/caveRun/`, numbers in `TUNING.caveRun`, trials in `content/trials/` (question ids only; long questions get a `short` form marked `draft`). See docs/DESIGN.md §2.7.

## Hero art

- The hero is original art (`src/scenes/hero/HeroSprite.ts`), drafted as strips in ChatGPT and kept in `art/hero-raw/` (see `art/README.md`). `python scripts/art/process_hero.py --preview` rebuilds the generated `src/core/anim/heroSheet.ts` and two sheets: `src/assets/hero/hero-smooth.png`, which the game draws (ChatGPT's own shading at 3× native size), and the guide `art/hero-guides/hero.png`, which sets the layout and which the blade glow is painted on. Never edit those by hand.
- A girl hero (`art/hero-girl-raw/`, built with `process_hero.py --hero girl`) shares every clip; the player picks on the Choose your hero screen (`?scene=heroSelect`, saved as `settings.hero`), `?hero=girl` forces one in dev.
- Clips are frame sequences in `src/core/anim/heroClips.ts` (frame name + ms). Some clips are placeholders that borrow other frames until their own art arrives (listed at the top of that file).
- A right answer lights the sword: a glow sheet per hero drawn over the same frame (`HeroSprite.setBladeGlow`), painted by `python scripts/art/paint_blade_glow.py --preview` from the blade lines in `art/hero-blades.json`; re-run it after `process_hero.py` and never edit the glow PNGs by hand.
- The power-up after a right answer (sparks to the sword, ignition, POWER UP!, trail, hit stop) is drawn by `src/scenes/fx/powerUpFx.ts`, timed in `src/core/anim/powerUp.ts`.
- Attack clips must have `swing` and `impact` events; the battle plays the whoosh on `swing` and lands damage and the hit sound on `impact`.

## App icon

- The app icon is `art/app-icon/heroes-bible.webp` (both heroes, drafted in ChatGPT). `python scripts/art/install_app_icon.py` (needs Pillow) fits it for iOS and Android and writes `art/app-icon/installed-preview.png` with the phone crops; never edit the native icon PNGs by hand.

## Foe art

- A foe shows sprite art by naming a sheet in `"sprite"` in its encounter JSON (ids in `FOE_SPRITES`, `src/core/content/schema.ts`; layouts in `src/scenes/battle/FoeSprite.ts`). Every sheet has one row per state: idle, attack, hurt, death, facing left. All share one death, bursting into bits of what they are made of: `python scripts/art/burst_death.py <name>` writes that row from the hurt row (the bits are in its `KINDS`), so run it after building a foe's smooth sheet.
- Every sheet the game loads is **smooth, hand-painted art** (`src/assets/foes/<name>-smooth.png`), drawn from a guide by local Qwen-Image-Edit and built in code; never edit one by hand. The guides are the older pixel sheets, kept in `art/foe-guides/` (and `art/foe-raw/` for the wisps) so a foe can be redrawn; the game never loads them. Most share one layout (`PAINTED` in `FoeSprite.ts`: 128px cells, 8 columns).
- Guides are painted by `python scripts/art/paint_foes.py <name…> [--preview]` (engine in `scripts/art/foe_engine.py`, needs Pillow) or cut from third-party packs by `scripts/art/process_foes.py` (credits in `art/README.md`). Always name the foe: some guides were changed after they were painted.
- **To redraw a foe smooth,** follow the `/smooth-foe` skill (`.claude/skills/smooth-foe/`). The user approves once: the finished foe moving in the gallery, about three at a time.
- **New foes** follow the `/new-foe` skill (`.claude/skills/new-foe/`): paint a guide, redraw it with `/smooth-foe`, register it in `FOE_SPRITES` and `FoeSprite.ts`, and list it in `PAINTED_FOES` (`src/core/content/foeArt.ts`) as `draft` (gallery tag DRAFT) until a human approves the art.
- Every foe look belongs to a family in `src/core/content/foeFamilies.ts`, which with its look decides its habit (charge and strike, burn, life drain) and guard (armor, thorns; rules in `src/core/battle/habits.ts`, spec in `docs/foe-habits-spec.md`). Add a new look there; typecheck fails until you do.
- A foe can have moves of its own on a third sheet (`extra` in `FoeSprite.ts`, rules in `src/core/anim/foeMoves.ts`): `move` (its walk), `guard` (up when its armor takes the whole blow) and `trick` (a second look for an ordinary hit, same damage). None has the smooth art for it yet.
- A foe that charges can have its own art for the charging turn and the heavy attack after it: a second sheet named in `heavy` in `FoeSprite.ts` (8 columns; a charge row, a heavy row, and a hurt row for a hit while it is charged; fifteen foes have one, listed in `HEAVY` there). Its key poses are drawn by `scripts/art/comfy/heavy_poses.py` (local Qwen-Image-Edit) and laid out by `build_heavy.py`; the thunder cloud's by `build_heavy_cloud.py`. Never edit the `-heavy.webp` files by hand. `Fighter.foePowerUp` and `foeHeavy` play them in one of six styles (bolt, gale, blast, ram, leap, crash; effects in `src/scenes/fx/heavyFx.ts`). A scene loads only the ones it needs, with `loadHeavySheets` in `preload`. Heavy foes outside the storm family charge through `HEAVY_HITTERS` and, as bosses only, `HEAVY_BOSSES` in `foeFamilies.ts`. Without one, a charging foe trembles in a golden light and strikes with its ordinary attack.

## Armor, energy and the angel

- Armor is earned along the map: an encounter's `unlocks` field awards a special (or `ultimate`) on its first win; `ownedArmor()` in `core/progress` derives what the hero owns. The angel (`src/scenes/angel/Angel.ts`, original character) presents it before the win screen. Her smooth sheet `src/assets/angel/angel-smooth.png` is cut from `art/angel-raw/` by `python scripts/art/process_angel.py --preview` (needs Pillow, numpy and scipy); never edit it by hand.
- Action-button and armor icons, the energy bolt and the foes' next-move icons are smooth paintings, redrawn from the guides in `art/icons-painted/guides/` by local Qwen-Image-Edit: `scripts/art/comfy/paint_smooth_icons.py --paint <id…>` (ComfyUI's Python, ComfyUI running) saves each in `art/icons-painted/`; without `--paint` it only rebuilds `src/assets/items/icons-smooth-<size>.webp` (`src/scenes/icons.ts` picks the size). Never edit those sheets by hand.
- The blessing gems and recipe scrolls are smooth too, painted in code by `python scripts/art/paint_runes.py --preview` (needs Pillow, numpy and scipy) into `src/assets/items/runes-smooth-<size>.webp` (`src/scenes/runeIcon.ts` picks the size). Never edit those sheets by hand.
- The Shepherd's Sling is a special too (`SPECIAL_IDS`) but not armor (`ARMOR_IDS`, the items that hold blessings). `gen-118` gives it; a right answer stuns a foe, or weakens a boss (docs/DESIGN.md §2.6). The sling and stone are drawn in code (`src/scenes/fx/slingFx.ts`) at the hand positions in `src/core/anim/slingHands.ts`; update those if the throw frames change.
- Reading orbs are energy (+1 each); the Sword, Shield and Sling cost energy (`TUNING.energy` in `core/battle/tuning.ts`). The Breastplate and Sandals are not battle actions: Sandals make each orb +1 extra energy, and the Breastplate adds a red heal orb to readings between fights (`core/scripture/reading.ts`). Blessings combine only at the Forge, by recipes found along the map (some passages and Cave Runs give a recipe instead of a blessing). Debug: `?specials=` grants armor and the ultimate, `?energy=N` sets starting energy.

## Backgrounds

- Each passage has its own smooth painted background in the reading and the battle, `src/assets/scenes/<id>-<layer>.webp`. `scripts/art/comfy/paint_scenes.py` (local Qwen-Image-Edit; commands in its header) repaints the passage's environment as `art/scenes-painted/scenes.json` describes it, keeps the painting in `art/scenes-painted/`, and cuts it into parallax layers that tile sideways (sky, or the back wall indoors; land; ground). Never edit either by hand; a unit test fails while a passage has none (John's 102 are still to be painted: the test skips `jhn-`, and those passages show a plain sky).
- The environment is the passage's `setting` in its encounter JSON (and `weather`, `storm` or `clearing`, for flood); passages may share one. It decides the effects drawn in code on top (mist, rays, rain…; `src/scenes/backdrop/Backdrop.ts`) and the guide the painting starts from. There are thirty-nine: deep, light, shore, wilds, garden, grove, wilderness, fields, shipyard, flood, babel, sodom, plain, brimstone, and for Joseph in Egypt canaan, dothan, caravan, estate, prison, nile, palace, granary, goshen, and for the Gospel of John jordan, cana, temple, well, galilee, lake-storm, jerusalem, sheepfold, bethany, upper-room, vineyard, gethsemane, courtyard, golgotha, garden-tomb.
- The guides are pixel art the game never loads: `python scripts/art/paint_backdrops.py [env…] [--preview]` (needs Pillow) paints them into `art/backdrop-guides/`, with `forge-hearth.png` for the Forge screen's painting. Never edit those PNGs by hand.
- No people in them, and nothing the passage has not reached yet (no animals before Gen 1:20, no rainbow before 9:12). They are drafts until a human approves them.
- Layer speeds are in `src/scenes/backdrop/sceneArt.ts` (`SCENE_LAYERS`; `NO_BIRDS` there lists passages where the code-drawn birds would be wrong). Only the current passage's picture is kept in memory (`loadSceneArt` in `preload`).
- Text-free viewer: `?scene=backdrops&encounter=gen-001` (tap or → for the next passage, `&freeze=1` for still screenshots).

### Smooth cave

- The Cave Run's cave and its obstacles (boulder, spikes, pit) are painted in code by `python scripts/art/paint_cave.py --preview` (needs Pillow, numpy and scipy; about a minute) into `src/assets/scenes/cave-<layer>.webp`, cut like the passages' backgrounds, and `src/assets/cave/`; loaded by `src/scenes/caveRun/caveArt.ts`. Never edit them by hand. Obstacles are warm stone with a dark outline so they stand out from the cool cave.

### Smooth menu screens

- Choose your hero, Name your hero, Equipment and Settings scroll a passage's smooth picture behind them, so they add no pictures of their own: `MENU_SCENES` in `src/scenes/menus/menuFrame.ts` says which (load it with `loadMenuScene` in `preload`).
- The Forge, Story Cards and Character screens stand in front of one smooth painting each, `src/assets/screens/<name>.webp`, painted by `scripts/art/comfy/paint_screens.py <name>` (local Qwen-Image-Edit) as `art/screens-painted/screens.json` describes it, and drawn with `screenPicture` in `src/scenes/menus/screenArt.ts`. The points of a painting that things stand on (the coals, the hero's step) are constants in its scene: check them after repainting. Never edit the pictures by hand.
- The Forge's fire is a ten second video loop of its painting, `forge-fire.mp4` and `.webm`, made by `scripts/art/comfy/animate_forge.py --preview` (local Wan 2.2; about 12 minutes). Run it again after repainting the Forge. The video sits over the painting, which shows by itself with `&freeze=1` or where the video will not play.

### Cards and menus

- The card and menu frame, the stars and the bouncing hint arrow are smooth pictures in `src/assets/ui/`, painted by `python scripts/art/paint_ui.py` (needs Pillow, numpy and scipy); never edit them by hand. Draw them with `panelBox` and `starImage` in `src/scenes/ui/pixelUi.ts`. Buttons (`src/scenes/ui/Button.ts`, or `buttonBox` for a plain plate) are drawn there in code: a glossy face of any colour in a gold rim.
- Headings and map buttons use Almendra (`FONT_HEADING` and `FONT_TITLE` in `src/scenes/util.ts`), body text the phone's own font.

### Title screen

- The title stands in front of a passage's smooth background (`TITLE_PICTURE` in `src/scenes/TitleScene.ts`), so it adds no picture of its own. Its logo is painted by `python scripts/art/paint_title_logo.py` (needs Pillow, numpy and scipy; `--font cinzel-decorative` for the other lettering) into `src/assets/title/logo.webp`; never edit that by hand. The fonts are OFL, kept with their licences in `art/title-logo/`.

## Map art

- Each passage map is a smooth old parchment map in ink and watercolour, painted in code by `python scripts/art/paint_map_smooth.py [map…] [--preview]` (needs Pillow, numpy and scipy; about half a minute; reads stop positions through `npx vite-node scripts/art/map_layout.ts`) into `src/assets/map/<map>-<part>.webp`, left to right, plus `cave.webp` for Cave Run entrances. Never edit those by hand; re-run the painter after moving stops in `worldMap.ts`. Only the map being shown is kept in memory (`loadMapArt` in `src/scenes/map/mapArt.ts`).
- Where the land, trees, peaks and buildings stand is set in `scripts/art/paint_map.py`, the older pixel-art painter (its own pictures go to `art/map-pixel/`, not the game). Change a layout there, then run the smooth painter, which only does the drawing.
- Stops have no art inside them for now (the emojis were removed); revisit later.

## Story cards

- Each passage gives an arched window of its story on its first win (`?scene=cards`, docs/DESIGN.md §2.5). Windows are storybook paintings (as is the stone hall behind them, `paint_screens.py cards`), each made from a **smooth** stained-glass scene, and written by `python scripts/art/paint_story_cards.py [id…] [--preview] [--list]` (needs Pillow and numpy) into `src/assets/cards/` as WebP; never edit those by hand. One scene file per passage in `scripts/art/story_cards/scenes/`; recurring people keep their colours from `CAST` in `people.py`.
- **New windows use the `/story-card` skill:** three glass options per passage (in `options/`, compared with `--options` on a sheet in `art/story-card-options/`; the chosen one moves to `scenes/`), and the user picks. John's passages get one idea each, shown finished about ten at a time; only those marked `hard` or `grown-up` get three options. God is shown only as light, never as a person, and Jesus is never drawn. Scenes stay `STATUS = 'draft'` until a human approves them. A passage without a scene shows the plain window, so nothing breaks while it waits.
- **Storybook cards:** all 68 passages have a painting in `art/story-cards-painted/<id>.webp`, which the game shows instead of the glass scene. Made with local Qwen-Image-Edit by `scripts/art/comfy/paint_storybook.py` (skill step 7).
- **Moving cards:** all 68 cards play one second of movement on the wall, on hover and when tapped before it opens (`playCardMove` in `src/scenes/menus/cardArt.ts`). Say what moves in `art/story-cards-animated/cards.json`, then run `scripts/art/comfy/animate_cards.py <id…> --preview` with ComfyUI's Python (local Wan 2.2 5B; models in its header). Look at every frame: words like "slowly" or "still" freeze the picture, "twinkle", "sparkle", "glitter" or "dust" scatter loose flecks over it, and try another `--seed` before another wording. Where the model will not move a card well (gen-002, gen-003), give it a `guide` in `scripts/art/comfy/card_guides.py`; where shapes must hold exactly (gen-004's wings and tail), move cut-out pieces there and set `"guide": 0`, which skips the model. Scenes without people (gen-128, gen-133, gen-145, gen-158) also look better moved that way. Say that people stay in their places and keep their hands where they are, or they jump about. It keeps the frames in `art/story-cards-animated/` and writes the sheets in `src/assets/cards/moving/`; never edit either by hand. They are drafts until a human approves them.

## Sound

- Sound effects are synthesized in code (`src/core/audio/synth.ts`, recipes in `sfxRecipes.ts`). The exceptions are recorded audio: verse narration in `src/assets/narration/` (generated by `scripts/audio/narrate.py`; never edit by hand) and foe voices in `src/assets/sfx/foes/` (CC0 clips from OpenGameArt, mapped per foe sprite in `src/scenes/battle/foeSounds.ts`, played with `sfx.playSample`; credits in `art/README.md`). Foes without a mapping keep the synthesized `foeAttack`.
- Play cues with `sfx.play(name)` from `src/services/sfx.ts`; it records every cue in `window.__TEST__.sounds` for tests.
- Sound board for listening: `?scene=sounds`. Keep wrong-answer feedback gentle (a unit test checks it is quieter than the powered-up cue).
- For UI changes, look at the screenshot yourself (Playwright `outputPath`, or `adb exec-out screencap -p` on the emulator) before claiming it works, and attach screenshots to the PR.

## Android emulator tips

- If the emulator crashes with `bad color buffer handle`, start it with `-gpu swiftshader_indirect`.
- Debug builds allow WebView devtools: `adb forward tcp:9333 localabstract:webview_devtools_remote_$(adb shell pidof com.biblequest.app)` then connect Playwright with `chromium.connectOverCDP('http://localhost:9333')`.
- The emulator window on the Mac also accepts clicks. If state changes unexpectedly, check whether someone was clicking in it.

## Writing skills

When creating or editing a skill (`SKILL.md`), follow Anthropic's authoring guide
(https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices); re-read it rather than rely on memory.

- `name`: lowercase, digits and hyphens, 64 characters at most, same as its folder, without "claude" or "anthropic".
- `description`: third person ("Paints…"), says what it does and when to use it, under 1,024 characters.
- Body under 500 lines: instructions only, not history or things Claude already knows.
- Put side routes in their own files, linked directly from `SKILL.md` with when to read them (one level deep; a table of contents if over 100 lines).
- Forward slashes in paths. Commands must run as written from the repo root (on this Windows PC `python`, not `python3`).
- Try a new skill on a real task before calling it done, and say if you did not.

## Agent skills

### Issue tracker

Tickets are markdown files in `.scratch/<feature>/issues/`; specs are in `docs/specs/`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default names (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Workflow

- Commit directly to `main` once all checks pass, then push (solo project, no PRs for now).
- Don't add dependencies without saying why in the PR. Pin to a major version.
- Don't commit generated native output (`ios/App/App/public`, `android/app/src/main/assets/public` are gitignored); do commit native project config changes.
