import type { Rng } from '../rng';
import { softenDamage, type BlockGrade } from './block';
import { burnTick, moveOf, movePower, readyFoe, type MoveId } from './habits';
import { TUNING } from './tuning';
import {
  BATTLE_SPECIAL_IDS,
  SPECIAL_IDS,
  type ActionId,
  type BattleSpecialId,
  type BattleConfig,
  type BattlePhase,
  type EnemyTurnResult,
  type FoeSpec,
  type HeroActionResult,
  type SpecialId,
  type StunState,
} from './types';

/**
 * Turn-based battle rules (docs/DESIGN.md §2.2, §2.6, §3.1). Pure logic: the scene calls
 * start → choose → answer → enemyTurn … and animates the returned results.
 *
 * INTRO → HERO_CHOOSE ─(attack|special)→ HERO_QUESTION ─answer→ ENEMY_TURN | HERO_CHOOSE(next wave) | VICTORY
 *                     └─(ultimate)──────────────────────────→ ENEMY_TURN | HERO_CHOOSE(next wave) | VICTORY
 * HERO_QUESTION ─(the Sword hits thorns)→ DEFEAT, when they take the hero's last health
 * ENEMY_TURN ─enemyTurn→ HERO_CHOOSE | DEFEAT
 */
export class BattleEngine {
  private _phase: BattlePhase = 'INTRO';
  private _turn = 0;
  private _waveIndex = 0;
  private _heroHp: number;
  /** The front foe of the wave and its HP; a pair also has a back foe. */
  private _front: FoeSpec;
  private _foeHp: number;
  private _back: FoeSpec | null;
  private _backHp: number;
  /** Armor each foe has left (0 = none): a second bar in front of its health. */
  private _foeArmor: number;
  private _backArmor: number;
  /** Enemy turns taken this wave, so a pair alternates attackers. */
  private _attacks = 0;
  /** Turns each foe has taken, for its place in its own cycle of moves. */
  private _frontTurns = 0;
  private _backTurns = 0;
  /** What the Sling has done to each foe. */
  private _frontStun: StunState = 'none';
  private _backStun: StunState = 'none';
  /** Burning after a fire hit: ticks still to come, and the damage of each. */
  private _burnTicks = 0;
  private _burnDamage = 0;
  /** The waves as they fight this hero (habits switched on or off by the armor owned). */
  private readonly _waves: readonly FoeSpec[];
  /** Which foe of a pair single-target hits land on (the player taps a foe to choose). */
  private _target: 'front' | 'back' = 'front';
  private _faith: number;
  private _streak = 0;
  private _blocks = 0;
  private _pending: Exclude<ActionId, 'ultimate'> | null = null;
  private readonly _unlocked: ReadonlySet<SpecialId>;
  private _energy: number;

  constructor(
    private readonly config: BattleConfig,
    private readonly rng: Rng,
  ) {
    if (config.waves.length === 0) throw new Error('A battle needs at least one wave');
    if (config.hero.maxHp <= 0) throw new Error('Hero maxHp must be positive');
    for (const id of config.unlockedSpecials) {
      if (!SPECIAL_IDS.includes(id)) throw new Error(`Unknown special "${id}"`);
    }
    this._unlocked = new Set(config.unlockedSpecials);
    this._heroHp = clamp(config.startingHp ?? config.hero.maxHp, 1, config.hero.maxHp);
    const armor = config.habitsOff ? new Set<SpecialId>() : this._unlocked;
    this._waves = config.waves.map((w) => readyFoe(w, armor));
    const first = this._waves[0] as FoeSpec;
    this._front = first;
    this._foeHp = first.maxHp;
    this._back = first.partner ?? null;
    this._backHp = this._back?.maxHp ?? 0;
    this._foeArmor = this.armorOf(this._front);
    this._backArmor = this.armorOf(this._back);
    this._faith = clamp(config.startingFaith ?? 0, 0, TUNING.faith.max);
    this._energy = clamp(
      (config.startingEnergy ?? 0) + (config.bonusEnergy ?? 0),
      0,
      TUNING.energy.max,
    );
    this.guardUp();
  }

  /**
   * Blessing of Guarding, at the start of every fight of the passage: each whole 100% of chance is
   * a sure block; the rest is a roll (only rolled when there is one, so fights without Guarding
   * draw the same numbers as before). It adds nothing to a block still up from the fight before,
   * so blocks never pile up.
   */
  private guardUp(): void {
    if (this._blocks > 0) return;
    const chance = Math.max(0, this.config.startingBlockChance ?? 0);
    const sure = Math.floor(chance + 1e-9);
    const rest = chance - sure;
    this._blocks = sure + (rest > 1e-9 && this.rng.next() < rest ? 1 : 0);
  }

  // ── State ────────────────────────────────────────────────────────────────

  /** Blessing of Zeal: hits after a right answer land harder. */
  private powered(mult: number, correct: boolean): number {
    return correct ? mult * (1 + (this.config.poweredBonus ?? 0)) : mult;
  }

  get phase(): BattlePhase {
    return this._phase;
  }
  /** Completed hero actions. */
  get turn(): number {
    return this._turn;
  }
  get isOver(): boolean {
    return this._phase === 'VICTORY' || this._phase === 'DEFEAT';
  }
  get waveIndex(): number {
    return this._waveIndex;
  }
  get waveCount(): number {
    return this.config.waves.length;
  }
  /** The foe in front (the one hits land on). */
  get foe(): FoeSpec {
    return this._front;
  }
  /** The second foe of a pair, while it stands. */
  get backFoe(): FoeSpec | null {
    return this._back;
  }
  get backFoeHp(): number {
    return this._backHp;
  }
  /** Armor left on the front foe, and on the back foe of a pair. */
  get foeArmor(): number {
    return this._foeArmor;
  }
  get backFoeArmor(): number {
    return this._backArmor;
  }
  /** The armor a foe starts its fight with (0 = none). */
  armorOf(foe: FoeSpec | null): number {
    return foe?.guard === 'armor' ? Math.round(this.config.hero.attack * TUNING.habits.armor) : 0;
  }
  /** A standing foe has thorns, so a Sword hit that does not defeat it hurts the hero. */
  get thorny(): boolean {
    return this._front.guard === 'thorns' || this._back?.guard === 'thorns';
  }
  /** Which foe acts on the next enemy turn: a pair takes turns. */
  get nextAttacker(): 'front' | 'back' {
    return this._back && this._attacks % 2 === 1 ? 'back' : 'front';
  }
  /** What the front foe will do on its next turn. */
  get nextMove(): MoveId {
    return this._frontStun === 'stunned' ? 'stunned' : moveOf(this._front, this._frontTurns);
  }
  /** What the back foe of a pair will do on its next turn, while it stands. */
  get backNextMove(): MoveId | null {
    if (!this._back) return null;
    return this._backStun === 'stunned' ? 'stunned' : moveOf(this._back, this._backTurns);
  }
  /** What the Sling has done to the front foe, and to the back foe of a pair. */
  get stun(): StunState {
    return this._frontStun;
  }
  get backStun(): StunState {
    return this._backStun;
  }
  /** The Sling can stun the targeted foe: not twice in a row, so no foe is kept from ever acting. */
  get slingReady(): boolean {
    return (this._target === 'back' ? this._backStun : this._frontStun) === 'none';
  }
  /** Burn ticks still to come, one after each hero action (0 = not burning). */
  get burnTicks(): number {
    return this._burnTicks;
  }
  /** The foe single-target hits land on; always 'front' unless a pair stands. */
  get target(): 'front' | 'back' {
    return this._target;
  }

  /** Chooses which foe of a pair the next single-target hits land on (hero's turn only). */
  setTarget(target: 'front' | 'back'): void {
    this.expectPhase('HERO_CHOOSE');
    if (target === 'back' && !this._back) throw new Error('There is no back foe to target');
    this._target = target;
  }
  get heroHp(): number {
    return this._heroHp;
  }
  get heroMaxHp(): number {
    return this.config.hero.maxHp;
  }

  /**
   * After a defeat the hero prays and is restored to full life (docs/DESIGN.md §2.2). The fight
   * stays lost: the phase remains DEFEAT and the player goes back to the map.
   */
  revive(): void {
    this.expectPhase('DEFEAT');
    this._heroHp = this.config.hero.maxHp;
  }
  get foeHp(): number {
    return this._foeHp;
  }
  get faith(): number {
    return this._faith;
  }
  get streak(): number {
    return this._streak;
  }
  get blocks(): number {
    return this._blocks;
  }
  /** The ultimate has been earned and the Faith meter is full. */
  get ultimateReady(): boolean {
    return this.ultimateUnlocked && this._faith >= TUNING.faith.max;
  }
  get ultimateUnlocked(): boolean {
    return this.config.ultimateUnlocked ?? true;
  }
  get energy(): number {
    return this._energy;
  }

  /** Energy from orbs collected in a reading between fights (capped at the maximum). */
  addEnergy(n: number): void {
    this._energy = clamp(this._energy + Math.max(0, n), 0, TUNING.energy.max);
  }
  /** Health restored by a heal orb collected in a reading between fights; returns the HP gained. */
  heal(fraction: number): number {
    return this.healHero(fraction);
  }
  costOf(id: BattleSpecialId): number {
    return TUNING.energy.cost[id];
  }
  canAfford(id: BattleSpecialId): boolean {
    return this._energy >= this.costOf(id);
  }
  /** The action waiting on a question answer, if any. */
  get pendingAction(): ActionId | null {
    return this._pending;
  }

  /** Owned specials the hero has enough energy for right now. */
  get specialsAvailable(): BattleSpecialId[] {
    return BATTLE_SPECIAL_IDS.filter((id) => this._unlocked.has(id) && this.canAfford(id));
  }

  isUnlocked(id: BattleSpecialId): boolean {
    return this._unlocked.has(id);
  }

  /** Actions the hero may choose right now (empty outside HERO_CHOOSE). */
  availableActions(): ActionId[] {
    if (this._phase !== 'HERO_CHOOSE') return [];
    const specials = this.specialsAvailable.filter((id) => id !== 'sling' || this.slingReady);
    const actions: ActionId[] = ['attack', ...specials];
    if (this.ultimateReady) actions.push('ultimate');
    return actions;
  }

  // ── Commands ─────────────────────────────────────────────────────────────

  start(): void {
    this.expectPhase('INTRO');
    this._phase = 'HERO_CHOOSE';
  }

  /**
   * Picks the hero's action. The ultimate resolves immediately (no question) and returns its
   * result; any other action moves to HERO_QUESTION and returns null.
   */
  choose(action: ActionId): HeroActionResult | null {
    this.expectPhase('HERO_CHOOSE');
    if (!this.availableActions().includes(action)) {
      throw new Error(`Action "${action}" is not available`);
    }
    if (action === 'ultimate') return this.resolveUltimate();
    this._pending = action;
    this._phase = 'HERO_QUESTION';
    return null;
  }

  /** Resolves the pending action with the player's answer. */
  answer(correct: boolean): HeroActionResult {
    this.expectPhase('HERO_QUESTION');
    const action = this._pending as Exclude<ActionId, 'ultimate'>;
    this._pending = null;

    const faithGained = this.updateFaith(correct);
    const result = this.emptyResult(action, correct, faithGained);
    if (correct && this.config.healOnCorrect)
      result.healed += this.healHp(this.config.healOnCorrect);
    // Single-target hits land on the chosen foe; the Sword sweeps both whatever the target.
    const hit = (mult: number) => {
      if (this._target === 'back' && this._back) this.damageBack(result, mult);
      else this.damageFoe(result, mult);
    };

    switch (action) {
      case 'attack':
        hit(this.powered(correct ? TUNING.attack.powered : TUNING.attack.base, correct));
        break;
      case 'sword': {
        const mult = this.powered(correct ? TUNING.sword.powered : TUNING.sword.base, correct);
        this.damageFoe(result, mult, true);
        this.damageBack(result, mult, true);
        this.prick(result);
        break;
      }
      case 'shield':
        result.blocksAdded = correct ? TUNING.shield.poweredBlocks : TUNING.shield.baseBlocks;
        this._blocks += result.blocksAdded;
        if (correct) hit(this.powered(TUNING.shield.poweredHit, true));
        break;
      case 'sling':
        hit(this.powered(correct ? TUNING.sling.powered : TUNING.sling.base, correct));
        if (correct) result.stun = this.stunTarget();
        break;
    }
    if (action !== 'attack') this._energy -= this.costOf(action);

    return this.finishHeroAction(result);
  }

  /**
   * Runs the foe's turn: its next move (core/battle/habits.ts). One shield block absorbs a whole
   * hit and anything that comes with it; otherwise the hit damages the hero. `guard` is how well the
   * player's tap was timed: it softens the blow, and does nothing while a block is up.
   */
  enemyTurn(guard: BlockGrade = 'none'): EnemyTurnResult {
    this.expectPhase('ENEMY_TURN');
    const attacker = this.nextAttacker;
    const foe = attacker === 'back' ? (this._back as FoeSpec) : this._front;
    this._attacks++;
    const { move, weakened } = this.takeTurn(attacker);
    const result: EnemyTurnResult = {
      foeId: foe.id,
      attacker,
      move,
      weakened,
      burning: false,
      damage: 0,
      blocked: false,
      guard: 'none',
      healed: 0,
      defeat: false,
    };

    if (move === 'charge' || move === 'stunned') {
      // Gathering strength, or seeing stars: nothing to block.
    } else if (this._blocks > 0) {
      this._blocks--;
      result.blocked = true;
    } else {
      const power = movePower(foe, move) * (weakened ? TUNING.sling.bossWeaken : 1);
      result.guard = guard;
      result.damage = softenDamage(this.roll(foe.attack * power), guard);
      this._heroHp = Math.max(0, this._heroHp - result.damage);
      if (move === 'burn' && this._heroHp > 0) {
        result.burning = true;
        this._burnTicks = TUNING.habits.burnTicks;
        this._burnDamage = burnTick(foe);
      }
      if (move === 'drain') result.healed = this.healFoe(attacker, foe.maxHp, result.damage);
    }

    if (this._heroHp === 0) {
      result.defeat = true;
      this._burnTicks = 0;
      this._phase = 'DEFEAT';
    } else {
      this._phase = 'HERO_CHOOSE';
    }
    return result;
  }

  // ── Internals ────────────────────────────────────────────────────────────

  private resolveUltimate(): HeroActionResult {
    this._faith = 0;
    const result = this.emptyResult('ultimate', null, 0);
    const mult = TUNING.ultimate.damage;
    this.damageFoe(result, mult, true);
    this.damageBack(result, mult, true);
    result.healed = this.healHero(TUNING.ultimate.heal);
    return this.finishHeroAction(result);
  }

  /** A right-answer Sling on the targeted foe; null if the hit defeated it. */
  private stunTarget(): 'stunned' | 'weakened' | null {
    const back = this._target === 'back' && this._back !== null;
    if ((back ? this._backHp : this._foeHp) === 0) return null;
    const stun = (back ? this._back : this._front)?.boss ? 'weakened' : 'stunned';
    if (back) this._backStun = stun;
    else this._frontStun = stun;
    return stun;
  }

  /**
   * Moves a foe on through its cycle. A stunned foe loses its turn, and with it any strength it
   * had gathered: it has to charge again. A weakened boss charges as usual, and the first hit
   * after that is the soft one.
   */
  private takeTurn(side: 'front' | 'back'): { move: MoveId; weakened: boolean } {
    const back = side === 'back';
    const foe = back ? (this._back as FoeSpec) : this._front;
    let turns = back ? this._backTurns : this._frontTurns;
    let stun = back ? this._backStun : this._frontStun;
    let move = moveOf(foe, turns);
    let weakened = false;
    if (stun === 'stunned') {
      if (move === 'strike') turns--;
      move = 'stunned';
      stun = 'guarded';
    } else {
      turns++;
      weakened = stun === 'weakened' && move !== 'charge';
      if (weakened) stun = 'guarded';
      else if (stun === 'guarded') stun = 'none';
    }
    if (back) [this._backTurns, this._backStun] = [turns, stun];
    else [this._frontTurns, this._frontStun] = [turns, stun];
    return { move, weakened };
  }

  /** One tick of burning, which never takes the hero's last health. */
  private burn(): number {
    if (this._burnTicks === 0) return 0;
    this._burnTicks--;
    const damage = Math.min(this._burnDamage, this._heroHp - 1);
    this._heroHp -= damage;
    return damage;
  }

  /**
   * The Sword just hit: every thorny foe it left standing hurts the hero with one full hit, which
   * a block stops. It can take the hero's last health.
   */
  private prick(result: HeroActionResult): void {
    const standing = [this._foeHp > 0 ? this._front : null, this._backHp > 0 ? this._back : null];
    for (const foe of standing) {
      if (foe?.guard !== 'thorns') continue;
      if (this._blocks > 0) {
        this._blocks--;
        result.thornsBlocked = true;
        continue;
      }
      const damage = this.roll(foe.attack);
      this._heroHp = Math.max(0, this._heroHp - damage);
      result.thornDamage += damage;
    }
  }

  /** A foe drains back health, never above its full health; returns what it gained. */
  private healFoe(which: 'front' | 'back', maxHp: number, amount: number): number {
    const hp = which === 'back' ? this._backHp : this._foeHp;
    const healed = Math.min(amount, maxHp - hp);
    if (which === 'back') this._backHp += healed;
    else this._foeHp += healed;
    return healed;
  }

  private finishHeroAction(result: HeroActionResult): HeroActionResult {
    this.settleField(result);
    if (this._heroHp === 0) {
      result.defeat = true;
      this._burnTicks = 0;
      this._phase = 'DEFEAT';
      return result;
    }
    if (result.victory) this._burnTicks = 0;
    else result.burned = this.burn();
    return result;
  }

  /** Takes fallen foes off the field and moves the battle on to whoever acts next. */
  private settleField(result: HeroActionResult): void {
    this._turn++;
    if (this._back && this._backHp === 0) {
      this._back = null;
      this._backStun = 'none';
      this._target = 'front';
      if (this._foeHp > 0) result.backDefeated = true;
    }
    if (this._foeHp > 0) {
      this._phase = 'ENEMY_TURN';
      return;
    }
    result.foeDefeated = true;
    if (this._back) {
      // The other foe of the pair steps up; the wave goes on.
      this._front = this._back;
      this._foeHp = this._backHp;
      this._foeArmor = this._backArmor;
      this._frontTurns = this._backTurns;
      this._frontStun = this._backStun;
      this._backStun = 'none';
      this._back = null;
      this._backHp = 0;
      this._backArmor = 0;
      result.steppedUp = true;
      this._target = 'front';
      this._phase = 'ENEMY_TURN';
      return;
    }
    if (this._waveIndex < this.config.waves.length - 1) {
      this._waveIndex++;
      const next = this._waves[this._waveIndex] as FoeSpec;
      this._front = next;
      this._foeHp = next.maxHp;
      this._back = next.partner ?? null;
      this._backHp = this._back?.maxHp ?? 0;
      this._foeArmor = this.armorOf(this._front);
      this._backArmor = this.armorOf(this._back);
      this._attacks = 0;
      this._frontTurns = 0;
      this._backTurns = 0;
      this._frontStun = 'none';
      this._backStun = 'none';
      this._target = 'front';
      result.nextWave = this._waveIndex;
      this.guardUp();
      this._phase = 'HERO_CHOOSE';
    } else {
      result.victory = true;
      this._phase = 'VICTORY';
    }
  }

  private updateFaith(correct: boolean): number {
    if (!correct) {
      this._streak = 0;
      return 0;
    }
    this._streak++;
    let gain: number = TUNING.faith.perCorrect;
    if (this._streak % TUNING.faith.streakLength === 0) gain += TUNING.faith.streakBonus;
    const before = this._faith;
    this._faith = Math.min(TUNING.faith.max, this._faith + gain);
    return this._faith - before;
  }

  /** A hit on the front foe; `past` = it goes past armor, straight to health. */
  private damageFoe(result: HeroActionResult, multiplier: number, past = false): void {
    const hit = this.land(multiplier, this._foeHp, this._foeArmor, past);
    this._foeArmor -= hit.armor;
    this._foeHp -= hit.health;
    result.armorDamage += hit.armor;
    result.damage += hit.armor + hit.health;
  }

  /** The same for the back foe of a pair (nothing happens when there is none). */
  private damageBack(result: HeroActionResult, multiplier: number, past = false): void {
    if (!this._back || this._backHp === 0) return;
    const hit = this.land(multiplier, this._backHp, this._backArmor, past);
    this._backArmor -= hit.armor;
    this._backHp -= hit.health;
    result.backArmorDamage += hit.armor;
    result.backDamage += hit.armor + hit.health;
  }

  /** How a hit splits between armor and health: what the armor does not take carries on. */
  private land(
    multiplier: number,
    hp: number,
    armor: number,
    past: boolean,
  ): { armor: number; health: number } {
    const dmg = this.roll(this.config.hero.attack * multiplier);
    if (this.config.oneShot) return { armor: 0, health: hp };
    const onArmor = past ? 0 : Math.min(dmg, armor);
    return { armor: onArmor, health: Math.min(dmg - onArmor, hp) };
  }

  private healHero(fraction: number): number {
    return this.healHp(Math.round(this.config.hero.maxHp * fraction));
  }

  private healHp(amount: number): number {
    const healed = Math.min(amount, this.config.hero.maxHp - this._heroHp);
    this._heroHp += healed;
    return healed;
  }

  /** Applies ±variance and rounds; never below 1. */
  private roll(base: number): number {
    const v = TUNING.damageVariance;
    const factor = 1 - v + this.rng.next() * 2 * v;
    return Math.max(1, Math.round(base * factor));
  }

  private emptyResult(
    action: ActionId,
    correct: boolean | null,
    faithGained: number,
  ): HeroActionResult {
    return {
      action,
      correct,
      damage: 0,
      armorDamage: 0,
      backArmorDamage: 0,
      thornDamage: 0,
      thornsBlocked: false,
      healed: 0,
      blocksAdded: 0,
      stun: null,
      faithGained,
      foeDefeated: false,
      backDamage: 0,
      backDefeated: false,
      steppedUp: false,
      burned: 0,
      nextWave: null,
      victory: false,
      defeat: false,
    };
  }

  private expectPhase(phase: BattlePhase): void {
    if (this._phase !== phase) {
      throw new Error(`Expected phase ${phase} but battle is in ${this._phase}`);
    }
  }
}

function clamp(n: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, n));
}
