# Intro: "Your Guardian Angel" (script draft)

Status: **built (2026-12-11)** as `IntroScene` (`src/scenes/intro/IntroScene.ts`); the lines live in `src/core/intro/introScript.ts`, which is the source of truth if this page and the code differ. All dialog and the retold verse are AI drafts until a human reviews them. Debug: `?scene=intro`. Every angel line is recorded in the Bella voice (2026-12-11; `scripts/audio/narrate.py`), with the device voice only as a fallback if a line's text changes before it is re-recorded.

- **When:** after the Choose your hero screen on first launch, before the map. Replayable from Settings.
- **Controls:** tap to advance each line; a **Next** button in the corner (there is no skip).
- **Where:** the `light` backdrop (First Light). The chosen hero on the left, the angel (`src/scenes/angel/Angel.ts`) on the right.
- **Length:** about 90 seconds when tapped through.

---

## Scene 1: The angel arrives

**On screen:** Black screen. A soft chime, then a beam of light comes down from the top. The backdrop fades in, and the angel floats down the beam and settles across from the hero, wings flapping. The hero looks up.

> **Angel:** "Peace be with you! Don't be afraid. I am your guardian angel. The Lord sent me to watch over you on your journey."
>
> **Angel:** "You are about to walk through the great stories of the Bible, from the very beginning of the world."

## Scene 2: The Word has power

**On screen:** The angel raises their hands and glowing words drift across the sky like stars. The verse appears and is read aloud: _"The word of God is living and powerful, sharper than any sword."_ (Hebrews 4:12, retelling draft)

> **Angel:** "Listen closely. God's Word is not just words on a page. It is alive, and it has _power_."
>
> **Angel:** "Every time you read and listen to His Word, you gather some of that power."

## Scene 3: Collecting energy (hands-on demo)

**On screen:** A short reading plays, the same as the real Scripture scene. Three glowing orbs float up one at a time; a pointing hand shows _"Tap the orb!"_ on the first. Each tapped orb flies into the hero's energy bar (⚡) with the chime and the bar fills. A missed orb is brought back by the angel, so the tutorial can't be failed.

> **Angel:** "See the glowing lights? That's the power of the Word. Tap them to gather it!"
>
> _(after the last orb)_ **Angel:** "Well done! Your energy is growing."

## Scene 4: The enemies ahead

**On screen:** The sky darkens. Foes rise one after another across the horizon (the Serpent, a Storm Cloud, a Flood Surge, a Pride Brute). The hero steps back; the angel floats up above the hero.

> **Angel:** "On your way you will face many enemies. Darkness takes many forms: temptation, chaos, fear and pride."

## Scene 5: The hero falls, and the Lord's Prayer

**On screen:** The nearest foe (the Serpent) glides up and strikes. The screen shakes, the hero is hurt and falls, the light dims and the foe slides back to the others.

> **Angel:** "Oh no, you fell! Don't be afraid. The Lord your God is watching over you, and He has the power to lift you up again."
>
> **Angel:** "Just pray the prayer Jesus taught us. Let's pray it together now."

**On screen:** Same staging as the real revive (`ReviveScene`): black except for one beam of light on the hero. The phrases from `src/core/content/prayer.ts` (Matthew 6:9-10) appear one at a time; the player taps each and the angel reads it:

> _Our Father in heaven, / may Your name be kept holy. / May Your kingdom come. / May Your will be done / on earth as it is in heaven._

**On screen:** On the last phrase the hero rises and the light returns. Three of the foes fade away; only the Serpent that struck is left.

> **Angel:** "Amen! The Lord lifted you up, and the darkness is fading. Only one enemy is left."
>
> **Angel:** "I will ask you questions about what you have read. Answer them rightly, and the Lord's strength will fill you!"
>
> **Angel:** "Let's try one together."

## Scene 6: One question, one blow

**On screen:** The question _"God's word is sharper than any…"_ with three answers (Feather, Sword, Pillow). A wrong tap shakes the button and the angel reminds the player of the verse. The right answer lights the hero's sword: a golden flash, the ultimate sound, and the hero runs in and lands one powered slash (the battle's ultimate, with its screen shake and burst). The Serpent is defeated in one blow.

> **Angel:** "That's it! Every right answer makes you stronger." _(the sky clears; the hero and the angel return to their places)_
>
> **Angel:** "Remember, you never walk alone. Now come, your journey begins _in the beginning_…"

**On screen:** The camera pans up into the sky and fades to the world map, where the first passage (Gen 1:1-2) pulses.

---

## Decisions and notes

- **Enemies** are described as "darkness that takes many forms", not "demons", to match the rule that foes are personified obstacles, chaos and temptations, and to keep it gentle for young players.
- **Source of power:** the angel says "the Lord's strength will fill you", not "I will empower you", so the power is God's and the angel is His messenger.
- **Prayer:** the same five phrases as the revive scene, so the intro doubles as practice. Using the full prayer (Matthew 6:9-13) would need a new retelling (draft for review).
- **Narration:** record the angel with `scripts/audio/narrate.py` using a different Kokoro voice from Bella, so the angel doesn't sound like the narrator.
- **Armor** is not shown in the intro (removed 2026-12-18); the hero first meets each piece when the angel brings it along the map (DESIGN.md §2.6).
