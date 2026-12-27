# Boss rules (DRAFT for review)

One special rule for each of the 68 passage bosses (the foe of each passage's last section). A design list only: nothing here is built or balance-tested, and every line is a draft until a human approves it. Boss names come from `content/encounters/genesis/`; rules were written from the retold verses.

**Why:** every boss has 80 health, hits for 12 to 14 out of the hero's 100, and falls to three right answers with Attack, so there is rarely a reason to do anything else.

## Rules that always hold

- Attack always works. A player who only knows the answers can win without using the boss's rule.
- A special rule never takes the hero's last bit of health. A missed rule costs a little health, a weaker hit or a turn.
- Nothing is timed. Tap to block (`claude/dreamy-brown-3qwchz`) may help but is never needed.
- Verses and question wording are never changed or hidden. In Spot the lie the player is clearly asked to judge a claim, and always sees the true verse afterwards.
- Story buttons (Rest, Build, Calm…) sit beside Attack and cost no energy unless the rule says so. They ask a question like any other action.

## The 12 rule types

| Type           | How it works                                                                                         | Bosses | To build                                          |
| -------------- | ---------------------------------------------------------------------------------------------------- | ------ | ------------------------------------------------- |
| Mix-up         | Buttons swap places once, then stay still                                                            | 6      | Easy                                              |
| Shell          | Layers soften your hits; right answers take them off, the Sword takes two                            | 5      | Easy                                              |
| Little helpers | A small foe joins in; choose which to hit (reuses foe pairs)                                         | 5      | Easy                                              |
| Hide and seek  | Tap the right spot from a clue; a wrong spot means a weaker hit                                      | 7      | Medium                                            |
| Rising         | A meter climbs each turn; right answers push it back; a small splash at the top, then it starts over | 7      | Medium                                            |
| Shiny button   | A tempting button gives a little now and costs more later                                            | 6      | Medium                                            |
| Build up       | Spend a turn on a story button to be stronger later                                                  | 8      | Medium                                            |
| Calm down      | Hitting at the wrong moment backfires; calm it first                                                 | 6      | Medium                                            |
| Remember       | See pictures or names, then tap from memory; peeking again is always allowed                         | 5      | Medium                                            |
| Promise        | Choose a promise card; keeping it earns a double hit, breaking it only loses the bonus               | 5      | Medium                                            |
| Big hit *      | A warning, then about double damage; the Shield stops it                                             | 3      | Medium                                            |
| Spot the lie   | Judge a claim about the story; a right call means a stronger hit                                     | 5      | Harder: each boss needs new, human-reviewed lines |

\* Depends on foes showing their next move, which is suggested but not built or approved.

**Suggested first five:** Shade of the Deep (1), The Serpent (9), The Deluge (23), Pride Brute (31), Great Famine (136). Their five types cover 33 of the 68 bosses.

**Before building:** boss fights last about three turns, so rules that spend a turn need tuning, and `tests/unit/balance.test.ts` must cover each rule. In passage 1 the hero has only Attack; the Sword comes after passage 1, the Shield after 5.

## All 68 bosses

Numbers are the game's own passage numbers, which skip passages not built yet.

### Beginnings

- **1. In the Beginning · Shade of the Deep** (Hide and seek): It hides in one of three dark spots. Tap the spot where light peeks through, then attack.
- **2. Sky, Sea and Land · Restless Deep** (Rising): The water creeps up the beach each turn. Right answers push it back; the Sword pushes it all the way.
- **3. Sun, Moon and Stars · Lingering Dark** (Shell): It is wrapped in three layers of dark. Each right answer lights the sun, then the moon, then the stars, and takes a layer off. The Sword takes off two.
- **4. Fish, Birds and Animals · Chaos Wave** (Mix-up): It swirls your answer buttons into new places. Read them again before you tap.
- **5. Made in God’s Image · Blot** (Little helpers): It drips a small blot that makes your hits weaker. Wipe up the small one first, or go straight for Blot.
- **6. God Rests · Dust Wraith** (Build up): Its dust makes your hits weak. Press Rest for one turn: the dust settles and your next hit is double.
- **7. The Garden of Eden · Whisper of Want** (Shiny button): It offers one shiny fruit button with free energy. Leave it alone: every other button is fine.
- **8. A Helper for Adam · Gloom Cloud** (Remember): You see three animals, then gloom covers them. Tap where the bird was to clear the gloom.
- **9. The Tricky Serpent · The Serpent** (Spot the lie): It twists what God said. Tap “God said it” or “Twisted!” before you attack.
- **10. Hiding from God · Shadow of Shame** (Hide and seek): It hides among the trees. Tap the tree with the shaking leaves, then attack.
- **11. Thorns and Thistles · Thornbeast** (Shell): It grows thorns. Cut them off with the Sword, or attack anyway and get a small prick.

### Noah

- **19. Build the Ark · Raging Shadow** (Build up): Press Build to add a deck to the ark: lower, middle, upper. Each deck makes its hits softer.
- **20. Two of Every Kind · Gathering Storm** (Big hit*): When the cloud turns black, a big hit comes next. Use your Shield.
- **21. Into the Ark · Thunderhead** (Remember): Clouds cover the animals. Find two that match, two by two, to blow the clouds away.
- **22. The Flood Begins · Flood Surge** (Hide and seek): It dives under the water. Tap where the bubbles come up, then attack.
- **23. Water Everywhere · The Deluge** (Rising): The water rises every turn. Right answers lift your boat above it, and the Shield lifts it twice as far.
- **24. The Raven and the Dove · Lingering Flood** (Build up): Press Send the Dove. First it brings back a leaf that heals you. Next time it flies free, and your next hit is double.
- **25. Out of the Ark · Fading Tempest** (Mix-up): Day and night take turns. On night turns your answer buttons swap places; on day turns they stay still.
- **26. A New Beginning · Anger Shade** (Calm down): When it glows red, hitting it makes it angrier. Press Calm first, then attack.
- **27. The Rainbow Promise · Tempest** (Promise): Pick a promise card, such as “I will use my Shield next”. Keep it, and a rainbow makes your next hit double.

### Babel

- **31. The Tower of Babel · Pride Brute** (Mix-up): It jumbles the words on your Attack, Sword and Shield buttons. Go by the pictures.

### Sodom

- **52. Angels in Sodom · Shadow of Sodom** (Hide and seek): It feels around for your door. See which of three doors it is heading for, and stand behind a different one.
- **53. Run to the Hills · Dread of the Hills** (Rising): It creeps up behind you each turn. Right answers run you closer to the little town; the Sword knocks it right back.
- **54. Fire from Heaven · Furnace Smoke** (Shiny button): A glowing Look Back button offers energy. Leave it alone and keep going.

### Joseph

- **118. Joseph’s Dreams · Jealous Glare** (Calm down): It turns red with jealousy. Hitting it then makes it stronger, so press Calm first.
- **119. Into the Pit · Hollow Dread** (Build up): You start down in a pit, where your hits are weak. Press Climb to get out, and your next hit is double.
- **120. Sold to Egypt · Hopeless Gloom** (Shell): It is wrapped in thick gloom. Each right answer lets in some light; the Sword clears two layers.
- **124. God Was with Joseph · Heavy Toil** (Little helpers): It drops a small chore in your way. Clear the chore, or its hits get heavier.
- **125. Joseph Says No · Clinging Lure** (Shiny button): Every turn it asks again with a shiny button. Say no by choosing anything else.
- **126. Joseph in Prison · Prison Gloom** (Build up): Press Help to be kind to another prisoner. Each one you help makes its hits softer.
- **127. Two Dreams in Prison · Gloomy Frown** (Calm down): When its frown droops, hits bounce off. Press “Why so sad?” first, then attack.
- **128. The Cupbearer’s Dream · Fading Hope** (Rising): Your candle of hope burns lower each turn. Right answers make it taller; the Shield keeps it from burning down that turn.
- **129. The Baker’s Dream · Forgetful Fog** (Remember): It shows you three pictures from the story, then fogs them over. Tap the one it asks for to clear the fog.
- **130. Pharaoh’s Dreams · Troubled Mind** (Mix-up): Like the dreams, the answers come twice. The second time they have swapped places, so look again.
- **131. Remember Joseph! · Puffed-Up Pride** (Shiny button): A button says “I can do it all by myself!” It skips the question, but it hits weakly and puffs Pride up.
- **132. Seven Fat Cows · Dry East Wind** (Little helpers): A thin stalk pops up beside it. Clear it, or it swallows one of your energy.
- **133. Seven Good Years · Coming Famine** (Big hit*): It counts down 3, 2, 1 to a big hit. You were warned, so save energy for your Shield.
- **134. A Wise Plan · Doubting Murmur** (Spot the lie): It mutters something about Joseph and Pharaoh. Tap True or Not True before you attack.
- **135. Ruler over Egypt · Dizzy Heights** (Mix-up): Everything tips sideways and your action buttons slide to new places. Look before you tap.
- **136. Grain Like the Sand · Great Famine** (Build up): Good turns come first, then hungry turns. Press Store in a good turn, and your grain heals you in the hungry ones.
- **137. Ten Brothers Go to Egypt · Stranger’s Mask** (Hide and seek): Three masks look nearly the same. Tap the one whose eyes you know from the start of the fight.
- **138. “You Are Spies!” · Locked Doubt** (Shell): It has three locks, one for each day in prison. Each right answer opens one; the Sword opens two.
- **139. Simeon Stays Behind · Trembling Fear** (Calm down): When it shakes, your hits mostly miss. Press Breathe to be steady, then attack.
- **140. Jacob’s Sorrow · Clinging Fear** (Little helpers): A small fear grabs hold of you and makes your hits weaker. Shake it off, or keep fighting.
- **141. Judah’s Promise · Wavering Heart** (Promise): Pick a promise card and stand by it. Keep it, and your next hit is double.
- **142. Back to Egypt · Dread of Chains** (Spot the lie): It tries to scare you about what happened. Tap True or Not True before you attack.
- **143. Don’t Be Afraid · Fleeing Fear** (Hide and seek): It runs off after every hit. Follow its footprints and tap where it stopped.
- **144. A Feast with Joseph · Jealous Glance** (Shiny button): A button says “I want more!” It gives you energy, but it makes the Glance stronger. Leave it alone.
- **145. The Silver Cup · Rash Vow** (Promise): It shows a big, hasty promise and a small, careful one. Pick the one you can really keep.
- **146. Found in Benjamin’s Sack · Crushing Blame** (Rising): A heavy weight sinks lower each turn. Right answers lift it; the Shield holds it still for a turn.
- **147. Judah Speaks Up · Wall of Fear** (Shell): It stands behind a wall. Each right answer knocks out a brick; the Sword knocks out two.
- **148. “Take Me Instead” · Selfish Pull** (Build up): It aims at a friend beside you. Press “Take me instead”: it costs a little health, but your next hit is double.
- **149. “I Am Joseph!” · Shame’s Shadow** (Calm down): When it hangs its head, do not hit it. Press “Come close” and it shrinks.
- **150. “Bring My Father Here” · Cold Distance** (Rising): It drifts further away each turn, and far-off hits are weaker. Right answers bring it closer; the Sword pulls it right in.
- **151. Carts from Pharaoh · Quarrel Spark** (Little helpers): It splits into two sparks. Hit one, then the other. Hit the same one twice and they flare up.
- **152. Joseph Is Alive! · Faint Heart** (Spot the lie): It cannot believe the good news. Tap True when what it hears really happened.
- **153. Don’t Be Afraid to Go · Clinging Home** (Shiny button): A cosy Stay Here button heals you a little, but its vines grow back. Keep going instead.
- **154. Seventy in All · Desert Storm** (Remember): You see three names from the family, then sand covers them. Tap where Dan was to clear the storm.
- **155. Together Again · Unwelcome Stare** (Big hit*): Its eyes open wider and wider before a big hit. Joseph’s family got ready ahead of time, so get your Shield ready too.
- **156. Jacob Blesses Pharaoh · Gnawing Famine** (Rising): It gnaws your loaf smaller each turn. Right answers make the loaf bigger; the Shield guards it for a turn.
- **157. The Hungry Years · Hollow Hunger** (Build up): Press Trade to swap one energy for bread. The bread heals you and makes your next hit stronger.
- **158. A Fifth for Pharaoh · Grumbling Doubt** (Spot the lie): It grumbles, “Pharaoh takes it all!” Tap True or Not True. (He took one part in five.)
- **159. Bury Me with My Fathers · Far-from-Home** (Promise): Pick a promise card, as Joseph promised his father. Keep it, and your next hit is double.
- **160. Jacob Meets Joseph’s Sons · Dim Eyes** (Hide and seek): It hides among blurry shapes. Each right answer brings them closer and clearer. Tap the right one.
- **161. Crossed Hands · Stubborn Pride** (Mix-up): It crosses its arms, and your left and right buttons swap places. Look before you tap.
- **166. Joseph Mourns His Father · Broken Promise** (Promise): It cracks your promise card a little each turn. Do what the card says before it breaks, and your next hit is double.
- **167. The Journey Home · Long Shadow** (Remember): You see three places on the road: Goshen, the Jordan, the burial cave. Then a shadow covers them. Tap them in order.
- **168. God Meant It for Good · Old Grudge** (Calm down): When it wants payback, hitting it makes it bigger. Press Forgive, and its next hit heals you instead.
