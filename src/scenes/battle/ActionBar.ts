import Phaser from 'phaser';
import type { BattleEngine } from '../../core/battle/BattleEngine';
import { BATTLE_SPECIAL_IDS, type ActionId } from '../../core/battle/types';
import { Button } from '../ui/Button';
import { FONT_UI } from '../util';
import { EnergyCount, iconScale, iconSource } from '../icons';
import { ACTION_INFO, COLOR } from './actionInfo';
import { TUNING } from '../../core/battle/tuning';
import { drawGoldBar } from '../ui/goldFrame';

const LOCKED_FILL = 0x4a4560;
/** Every button sits on the same dark face in the HUD's gold ring, so the icons carry the colour. */
const FACE = 0x2a1d16;
/** The Ultimate button's centre and diameter. */
const ULT = { x: -322, y: 20, d: 104 };
/**
 * The faith gauge: a horizontal bar left of the Ultimate, level with the button's lower half; its
 * right end runs under the button's ring.
 */
const GAUGE = { left: ULT.x - ULT.d / 2 - 150, y: ULT.y + 22, h: 18, end: ULT.x - 20 };
/** Where the button's ring starts along the gauge (segments stop short of it). */
const GAUGE_VISIBLE_END =
  ULT.x - Math.sqrt((ULT.d / 2) ** 2 - (GAUGE.y + GAUGE.h / 2 - ULT.y) ** 2) - 6;

/**
 * Bottom-right action bar (docs/DESIGN.md §5): Attack in the thumb's resting spot, the
 * specials on an arc around it, and the Faith Ultimate further left.
 * The container's origin is the centre of the Attack button.
 */
export class ActionBar extends Phaser.GameObjects.Container {
  readonly buttons = new Map<ActionId, Button>();
  private readonly captions = new Map<ActionId, Phaser.GameObjects.Text>();
  /** Energy cost badge on each special's upper right edge. */
  private readonly costs = new Map<ActionId, EnergyCount>();
  private readonly costGroups = new Map<ActionId, Phaser.GameObjects.Container>();
  /** On the Sword while a thorny foe stands: using it would hurt the hero. */
  private readonly swordWarning: Phaser.GameObjects.Container;
  private readonly ultGlow: Phaser.GameObjects.Arc;
  private glowTween?: Phaser.Tweens.Tween;
  private readonly gauge: Phaser.GameObjects.Graphics;
  /** White flash over segments as they fill. */
  private readonly gaugeFlash: Phaser.GameObjects.Graphics;
  private readonly gaugeGlow: Phaser.GameObjects.Graphics;
  private gaugeTween?: Phaser.Tweens.Tween;
  private shownFaith = -1;

  constructor(scene: Phaser.Scene, onAction: (a: ActionId) => void) {
    super(scene, 0, 0);

    // Shield straight above Attack, Sword to its left, Sling between the two, spaced so captions never overlap.
    const specialPos: Record<(typeof BATTLE_SPECIAL_IDS)[number], { x: number; y: number }> = {
      sword: { x: -178, y: 22 },
      shield: { x: 0, y: -140 },
      sling: { x: -138, y: -112 },
    };
    this.ultGlow = scene.add.circle(ULT.x, ULT.y, 66, COLOR.gold, 0.35).setVisible(false);
    // The gauge sits under the Ultimate button, so the button's ring covers its right end.
    this.gaugeGlow = scene.add.graphics().setVisible(false);
    this.gauge = scene.add.graphics();
    this.gaugeFlash = scene.add.graphics();
    this.add([this.ultGlow, this.gaugeGlow, this.gauge, this.gaugeFlash]);

    const make = (id: ActionId, x: number, y: number, diameter: number, iconSteps: number) => {
      const info = ACTION_INFO[id];
      const b = new Button(scene, x, y, {
        width: diameter,
        height: diameter,
        radius: diameter / 2,
        label: '',
        icon: { ...iconSource(id), scale: iconScale(id, iconSteps) },
        fill: id === 'ultimate' ? info.color : FACE,
        gold: true,
        onTap: () => onAction(id),
      });
      const caption = scene.add
        .text(x, y + diameter / 2 + 4, info.short, {
          fontFamily: FONT_UI,
          fontSize: '16px',
          fontStyle: 'bold',
          color: '#ffffff',
        })
        .setOrigin(0.5, 0)
        .setShadow(2, 2, '#000000', 3);
      this.add([b, caption]);
      this.buttons.set(id, b);
      this.captions.set(id, caption);
    };

    make('attack', 0, 0, 132, 4);
    BATTLE_SPECIAL_IDS.forEach((id) => {
      const { x, y } = specialPos[id];
      make(id, x, y, 84, 3);
      const badge = scene.add.circle(x + 32, y - 32, 19, FACE, 0.95).setStrokeStyle(3, 0xffb938);
      const cost = new EnergyCount(scene, x + 32, y - 32, 18, FONT_UI);
      const group = scene.add.container(0, 0, [badge, cost]);
      this.add(group);
      this.costGroups.set(id, group);
      this.costs.set(id, cost);
    });
    const { x: sx, y: sy } = specialPos.sword;
    this.swordWarning = scene.add
      .container(sx - 32, sy - 32, [
        scene.add.circle(0, 0, 19, 0xc0392b).setStrokeStyle(3, 0xffffff),
        scene.add
          .text(0, 0, '!', {
            fontFamily: FONT_UI,
            fontSize: '28px',
            fontStyle: 'bold',
            color: '#ffffff',
          })
          .setOrigin(0.5),
      ])
      .setVisible(false);
    this.add(this.swordWarning);
    make('ultimate', ULT.x, ULT.y, ULT.d, 4);

    // Specials and the Ultimate start hidden; refresh() shows the ones the hero has earned, so
    // unearned armor never flashes up while the battle starts.
    for (const id of [...BATTLE_SPECIAL_IDS, 'ultimate'] as const) {
      this.buttons.get(id)!.setVisible(false);
      this.captions.get(id)!.setVisible(false);
      this.costGroups.get(id as (typeof BATTLE_SPECIAL_IDS)[number])?.setVisible(false);
    }
    this.gauge.setVisible(false);

    scene.add.existing(this);
  }

  get warnsOfThorns(): boolean {
    return this.swordWarning.visible;
  }

  /** Reflects the engine state: not yet earned / too little energy / ready, and whether input is allowed. */
  refresh(engine: BattleEngine, inputEnabled: boolean): void {
    const available = new Set(engine.availableActions());

    for (const id of BATTLE_SPECIAL_IDS) {
      const b = this.buttons.get(id)!;
      const caption = this.captions.get(id)!;
      const cost = this.costGroups.get(id)!;
      this.costs.get(id)!.setValue(engine.costOf(id));
      if (!engine.isUnlocked(id)) {
        // Not earned yet on the map: hidden entirely.
        b.setEnabled(false).setVisible(false);
        caption.setVisible(false);
        cost.setVisible(false);
        continue;
      }
      b.setVisible(true);
      caption.setVisible(true);
      cost.setVisible(true);
      if (!engine.canAfford(id)) {
        b.setEnabled(false);
        caption.setAlpha(0.6);
        cost.setAlpha(0.6);
      } else {
        b.setEnabled(inputEnabled && available.has(id));
        // The Sling has to wait a turn before it can stun the same foe again.
        if (id === 'sling')
          caption.setText(engine.slingReady ? ACTION_INFO.sling.short : 'Not yet');
        caption.setAlpha(1);
        cost.setAlpha(1);
      }
    }

    this.swordWarning.setVisible(engine.isUnlocked('sword') && engine.thorny);
    this.buttons.get('attack')!.setEnabled(inputEnabled && available.has('attack'));

    const ult = this.buttons.get('ultimate')!;
    const ready = engine.ultimateReady;
    ult
      .setFill(ready ? ACTION_INFO.ultimate.color : LOCKED_FILL)
      .setEnabled(inputEnabled && available.has('ultimate'))
      .setVisible(engine.ultimateUnlocked);
    this.captions
      .get('ultimate')!
      .setText(ready ? 'Ultimate!' : 'Faith')
      .setVisible(engine.ultimateUnlocked);
    this.gauge.setVisible(engine.ultimateUnlocked);
    this.gaugeFlash.setVisible(engine.ultimateUnlocked);
    if (engine.ultimateUnlocked) this.drawGauge(engine.faith);
    this.setGlow(ready);
  }

  /** One segment per point of faith, filled left to right towards the button; full, it all shines. */
  private drawGauge(faith: number): void {
    const max = TUNING.faith.max;
    const n = Phaser.Math.Clamp(faith, 0, max);
    const full = n >= max;
    const g = this.gauge.clear();
    const { left, y, h, end } = GAUGE;
    drawGoldBar(g, left, y, end - left, h, 7, 6);
    // Segments over the part of the track the button does not cover.
    const gap = 3;
    const segLeft = left + 3;
    const segRight = GAUGE_VISIBLE_END;
    const sw = (segRight - segLeft - gap * (max - 1)) / max;
    const lit = full ? 0xfff3a0 : 0xffd34d;
    const litDark = full ? 0xffc43a : 0xd9831a;
    const segX = (i: number) => segLeft + i * (sw + gap);
    for (let i = 0; i < max; i++) {
      const sx = segX(i);
      if (i < n) {
        g.fillStyle(litDark).fillRoundedRect(sx, y + 3, sw, h - 6, 2);
        g.fillStyle(lit).fillRoundedRect(sx, y + 3, sw, (h - 6) * 0.6, {
          tl: 2,
          tr: 2,
          bl: 0,
          br: 0,
        });
        g.fillStyle(0xffffff, 0.5).fillRect(sx + 2, y + 4, sw - 4, 2);
      } else {
        g.fillStyle(0x3a2c22).fillRoundedRect(sx, y + 3, sw, h - 6, 2);
      }
    }
    // Full: the charge carries on under the button.
    if (full) g.fillStyle(lit).fillRect(segRight + gap, y + 3, end - segRight - gap, h - 6);
    // Flash the segments that just filled.
    if (this.shownFaith >= 0 && n > this.shownFaith) {
      const f = this.gaugeFlash.clear().setAlpha(1);
      f.fillStyle(0xffffff, 0.9);
      for (let i = this.shownFaith; i < n; i++)
        f.fillRoundedRect(segX(i) - 2, y + 1, sw + 4, h - 2, 3);
      this.scene.tweens.add({ targets: f, alpha: 0, duration: 450, ease: 'Quad.easeOut' });
    }
    this.shownFaith = n;
    // A soft glow around the gauge while full.
    const gl = this.gaugeGlow.clear();
    gl.fillStyle(COLOR.gold, 0.35).fillRoundedRect(left - 16, y - 16, end - left + 16, h + 32, 16);
    gl.setVisible(full);
    if (full && !this.gaugeTween)
      this.gaugeTween = this.scene.tweens.add({
        targets: gl,
        alpha: 0.25,
        duration: 700,
        yoyo: true,
        repeat: -1,
      });
    else if (!full && this.gaugeTween) {
      this.gaugeTween.stop();
      this.gaugeTween = undefined;
      gl.setAlpha(1);
    }
  }

  private setGlow(on: boolean): void {
    this.ultGlow.setVisible(on);
    if (on && !this.glowTween) {
      this.glowTween = this.scene.tweens.add({
        targets: this.ultGlow,
        scale: 1.25,
        alpha: 0.1,
        duration: 700,
        yoyo: true,
        repeat: -1,
      });
    } else if (!on && this.glowTween) {
      this.glowTween.stop();
      this.glowTween = undefined;
      this.ultGlow.setScale(1).setAlpha(0.35);
    }
  }
}
