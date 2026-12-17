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

## Scene 4: The Armor of God

**On screen:** Faint gold outlines of the Sword, Shield, Breastplate and Sandals appear around the hero one by one, each with its name, and glow brighter as the energy bar pulses into them. Then they fade.

> **Angel:** "This power strengthens the armor of the Lord: the Sword of the Spirit, the Shield of Faith, the Breastplate of Righteousness, and the Sandals of Peace."
>
> **Angel:** "You don't have them yet. I will bring you each piece as you grow. And the power you gather from His Word lets you use them in battle."

## Scene 5: The enemies ahead

**On screen:** The sky darkens. Silhouettes of the game's foes rise one after another across the horizon (the Serpent, a Storm Cloud, a Flood Surge, a Pride Brute), hissing and rumbling. The hero steps back; the angel moves in front of the hero, glowing brighter.

> **Angel:** "On your way you will face many enemies. Darkness takes many forms: temptation, chaos, fear and pride."
>
> **Angel:** "But don't worry. I'll be watching. I will ask you questions about what you've read. Answer them rightly, and the Lord's strength will fill you!"

> **Angel:** "Let's try one together."

**On screen:** The question _"God's word is sharper than any…"_ with three answers (Feather, Sword, Pillow). A wrong tap shakes the button and the angel reminds the player of the verse. The right answer: the hero raises their hands, a bolt of light hits the nearest foe and it falls.

> **Angel:** "That's it! Every right answer makes you stronger." _(the other foes vanish and the sky clears)_

## Scene 6: If you fall, the Lord's Prayer

**On screen:** The light dims gently and the hero kneels. Same staging as the real revive (`ReviveScene`): black except for one beam of light on the hero.

> **Angel:** "And if you ever fall along the way, don't be afraid. The Lord your God is watching over you too, and He has the power to lift you up again."
>
> **Angel:** "Just pray the prayer Jesus taught us. Let's pray it together now."

**On screen:** The phrases from `src/core/content/prayer.ts` (Matthew 6:9-10) appear one at a time; the player taps for each and the beam brightens with every tap:

> _Our Father in heaven, / may Your name be kept holy. / May Your kingdom come. / May Your will be done / on earth as it is in heaven._

**On screen:** On the last phrase the screen floods with warm light and the hero rises, glowing. The angel smiles.

> **Angel:** "Amen! Remember, you never walk alone. Now come, your journey begins _in the beginning_…"

**On screen:** The camera pans up into the sky and fades to the world map, where the first passage (Gen 1:1-2) pulses.

---

## Decisions and notes

- **Enemies** are described as "darkness that takes many forms", not "demons", to match the rule that foes are personified obstacles, chaos and temptations, and to keep it gentle for young players.
- **Source of power:** the angel says "the Lord's strength will fill you", not "I will empower you", so the power is God's and the angel is His messenger.
- **Prayer:** the same five phrases as the revive scene, so the intro doubles as practice. Using the full prayer (Matthew 6:9-13) would need a new retelling (draft for review).
- **Narration:** record the angel with `scripts/audio/narrate.py` using a different Kokoro voice from Bella, so the angel doesn't sound like the narrator.
- **Armor** is only previewed here; the hero still earns each piece along the map (DESIGN.md §2.6).
