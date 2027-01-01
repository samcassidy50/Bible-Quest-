import { TUNING } from '../battle/tuning';
import type { SpecialId } from '../battle/types';
import {
  isMix,
  MIXES,
  RUNE_SLOTS,
  runeLoadout,
  type BlessingKind,
  type RuneId,
  type SetRune,
} from '../battle/runes';
import { ownedArmor, totalStars, wonPassages, type SaveData } from './progress';
import { heroLoadout, setRuneKinds, type RuneSource } from './runes';

/** One line on the character sheet. */
export interface StatLine {
  id: 'health' | 'attack' | 'defence' | 'healing' | 'energy' | 'ultimate';
  label: string;
  /** The headline number or word. */
  value: string;
  /** What it means in battle, in a child's words. */
  detail: string;
  /** How near the number is to the most blessings can make it (0 to 1), or null when it has no such number. */
  fill: number | null;
  /** The set blessings that change this stat, drawn beside it in their item's colour. */
  runes: BlessingKind[];
}

export interface CharacterSheet {
  stats: StatLine[];
  armor: SpecialId[];
  ultimate: boolean;
  stars: number;
  passagesDone: number;
}

/** The strongest hero blessings of one kind can make: every slot of its item holding the best one. */
const best = (kind: RuneId, tier: SetRune['tier']) =>
  runeLoadout(Array.from({ length: RUNE_SLOTS }, (): SetRune => ({ kind, tier })));
const MOST = {
  hp: best('life', 3).hero.maxHp,
  attack: best('might', 3).hero.attack,
  healPower: best('mending', 1).healPower,
};

/**
 * Everything the character sheet shows, worked out from the save: the same numbers the battle
 * uses (heroBuild, TUNING), so the sheet never disagrees with a fight.
 */
export function characterSheet(save: SaveData, encounters: readonly RuneSource[]): CharacterSheet {
  const build = heroLoadout(save, encounters);
  const set = setRuneKinds(save, encounters);
  // A forged mix counts on the line of each blessing it was made from.
  const runes = (...kinds: RuneId[]) =>
    set.filter((k) =>
      isMix(k) ? MIXES[k].parts.some((p) => kinds.includes(p)) : kinds.includes(k),
    );
  const owned = ownedArmor(save, encounters);
  const attack = build.hero.attack;
  const zeal = 1 + build.poweredBonus;
  const hasShield = owned.specials.includes('shield');
  const hasBreastplate = owned.specials.includes('breastplate');
  const blocks = (n: number) => `${n} attack${n === 1 ? '' : 's'}`;
  const hasSandals = owned.specials.includes('sandals');
  const orbHeal = Math.round(TUNING.breastplate.orbHeal * build.healPower * 100);

  const defence: string[] = [];
  if (build.startingBlockChance > 0)
    defence.push(
      build.startingBlockChance >= 1
        ? `Starts each fight blocking ${blocks(Math.floor(build.startingBlockChance))}.`
        : `A ${Math.round(build.startingBlockChance * 100)}% chance to start each fight with a block ready.`,
    );
  defence.push(
    hasShield
      ? `The Shield of Faith blocks ${blocks(TUNING.shield.baseBlocks)}; ${blocks(TUNING.shield.poweredBlocks)} when you answer right.`
      : 'Earn the Shield of Faith on the map to block attacks.',
  );
  const healing: string[] = [];
  if (build.healOnCorrect > 0)
    healing.push(`Heals ${build.healOnCorrect} HP on each right answer.`);
  healing.push(
    hasBreastplate
      ? `The Breastplate adds a heal orb to each reading between fights: it heals ${orbHeal}% of your health.`
      : 'Earn the Breastplate of Righteousness on the map to heal.',
  );

  const stats: StatLine[] = [
    {
      id: 'health',
      label: 'Health',
      value: `${build.hero.maxHp} HP`,
      detail: 'How much the hero can take before a fight is lost.',
      fill: build.hero.maxHp / MOST.hp,
      runes: runes('life'),
    },
    {
      id: 'attack',
      label: 'Attack',
      value: `${Math.round(attack * TUNING.attack.base)}`,
      detail: `Damage of a normal Attack; ${Math.round(attack * TUNING.attack.powered * zeal)} when you answer right.`,
      fill: attack / MOST.attack,
      runes: runes('might', 'zeal'),
    },
    {
      id: 'defence',
      label: 'Defence',
      value: hasShield ? 'Shield' : '—',
      detail: defence.join(' '),
      fill: null,
      runes: runes('guard'),
    },
    {
      id: 'healing',
      label: 'Healing',
      value: hasBreastplate ? `${orbHeal}%` : '—',
      detail: healing.join(' '),
      fill: hasBreastplate ? build.healPower / MOST.healPower : 0,
      runes: runes('mending', 'renewal'),
    },
    {
      id: 'energy',
      label: 'Energy',
      value: build.bonusEnergy > 0 ? `+${build.bonusEnergy} start` : `${TUNING.energy.max} max`,
      detail:
        (build.bonusEnergy > 0 ? `Starts each passage with ${build.bonusEnergy} energy. ` : '') +
        'Collect energy orbs while the verse is read to use your armor.' +
        (hasSandals
          ? ` The Sandals make each orb give ${1 + TUNING.sandals.extraEnergyPerOrb} energy.`
          : '') +
        (build.firstOrbEnergy > 0
          ? ` The first orb of each reading gives ${build.firstOrbEnergy} more.`
          : ''),
      fill: null,
      runes: runes('haste', 'peace'),
    },
    {
      id: 'ultimate',
      label: 'Ultimate',
      value: owned.ultimate ? `×${TUNING.ultimate.damage}` : '—',
      detail: owned.ultimate
        ? 'Times your attack when the Full Armor of God strikes.'
        : 'Earn the Full Armor of God on the map.',
      fill: null,
      runes: [],
    },
  ];

  return {
    stats,
    armor: owned.specials,
    ultimate: owned.ultimate,
    stars: totalStars(save, encounters),
    passagesDone: wonPassages(save, encounters).length,
  };
}
