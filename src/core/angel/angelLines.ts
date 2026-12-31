/**
 * What the guardian angel says when presenting each piece of armor (and the Sling) and when the hero falls (original lines; AI drafts until
 * a human reviews them). Spoken by a recorded clip (scripts/audio/narrate.py, keys "ANGEL <id>").
 */
export const ANGEL_LINES: Record<string, string> = {
  sword: 'Well done, little pilgrim! You listened closely. Take the Sword of the Spirit.',
  shield: 'You are growing brave. Here is the Shield of Faith to guard you.',
  breastplate: 'Your heart is true. Wear the Breastplate of Righteousness.',
  sandals: 'Walk on in peace, friend. These are the Sandals of Peace.',
  ultimate: 'You carry every piece now. Stand strong in the Full Armor of God!',
  // Given after Joseph's Dreams (GEN 37:2, "he looked after the sheep with his brothers").
  sling:
    "Joseph looked after the sheep with his brothers. Here is a Shepherd's Sling for you, little pilgrim.",
  // When the hero falls (ReviveScene): comfort first, then she reads each line of the prayer
  // (the prayer's own text, core/content/prayer.ts; clips 'ANGEL prayer-<n>').
  comfort:
    "Don't worry, little pilgrim. The Lord your God will surely help you if you pray to Him. Pray with me.",
};
