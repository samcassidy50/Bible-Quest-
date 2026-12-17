/**
 * The prayer the hero prays after falling in battle: the start of the Lord's Prayer, retold for
 * children from Matthew 6:9-10 (World English Bible, public domain: "Our Father in heaven, may your
 * name be kept holy. Let your Kingdom come. Let your will be done on earth as it is in heaven.").
 * DRAFT until a human reviews it. One phrase per tap.
 */
export const REVIVE_PRAYER = {
  reference: 'Matthew 6:9-10',
  phrases: [
    'Our Father in heaven,',
    'may Your name be kept holy.',
    'May Your kingdom come.',
    'May Your will be done',
    'on earth as it is in heaven.',
  ],
} as const;

/** What a tap on the prayer screen does: pray the next phrase, or read an already-prayed one again. */
export type PrayerTap = { kind: 'pray'; line: number } | { kind: 'replay'; line: number } | null;

/**
 * Decides what a tap does. `tapped` is the phrase under the finger (null for a tap elsewhere).
 * A phrase already prayed is read aloud again; any other tap prays the next phrase in order, so
 * the prayer is always prayed from the start. Nothing happens once every phrase is prayed and the
 * tap missed them all.
 */
export function prayerTap(prayed: number, tapped: number | null, phrases: number): PrayerTap {
  if (tapped !== null && tapped >= 0 && tapped < Math.min(prayed, phrases))
    return { kind: 'replay', line: tapped };
  if (prayed >= phrases) return null;
  return { kind: 'pray', line: prayed };
}
