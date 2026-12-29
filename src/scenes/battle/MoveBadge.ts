import Phaser from 'phaser';
import type { GuardId, MoveId } from '../../core/battle/habits';
import { sfx } from '../../services/sfx';
import { iconSource, iconSprite } from '../icons';
import { drawGoldRing } from '../ui/goldFrame';
import { stopTweensOnDestroy } from '../util';

const SIZE = 56;
const ICON_SIZE = 40;
/** How far the badge's centre sits from the end of the foe's health bar. */
export const BADGE_GAP = SIZE / 2 + 12;
/** From one badge's centre to the next one's, for a foe with thorns as well as its next move. */
export const BADGE_STEP = SIZE + 14;

/**
 * The round badge beside a foe's health bar that shows its next move, or a second one for its
 * thorns; tap it for what it means.
 */
export class MoveBadge extends Phaser.GameObjects.Container {
  private readonly icon: Phaser.GameObjects.Sprite;
  private readonly hit: Phaser.GameObjects.Zone;
  private move: MoveId | GuardId = 'hit';
  private pulse?: Phaser.Tweens.Tween;

  constructor(
    scene: Phaser.Scene,
    private readonly still: boolean,
    onTap: (move: MoveId | GuardId) => void,
  ) {
    super(scene, 0, 0);
    const plate = scene.add.graphics();
    drawGoldRing(plate, SIZE / 2, 0x2a2148);
    this.icon = iconSprite(scene, 'move-hit', ICON_SIZE);
    // A zone a little larger than the badge, for small fingers.
    this.hit = scene.add.zone(0, 0, SIZE + 20, SIZE + 20).setInteractive({ useHandCursor: true });
    this.hit.on('pointerdown', () => {
      sfx.play('uiTap');
      onTap(this.move);
    });
    this.add([plate, this.icon, this.hit]);
    this.setDepth(7);
    stopTweensOnDestroy(this, this);
    scene.add.existing(this);
  }

  /** Shows a move; a strike throbs, so it is hard to miss. */
  show(move: MoveId | GuardId): void {
    this.move = move;
    const { texture, frame } = iconSource(`move-${move}`, ICON_SIZE);
    this.icon.setTexture(texture, frame);
    this.pulse?.stop();
    this.setScale(1).setVisible(true);
    if (move === 'strike' && !this.still)
      this.pulse = this.scene.tweens.add({
        targets: this,
        scale: 1.16,
        duration: 380,
        yoyo: true,
        repeat: -1,
        ease: 'Sine.inOut',
      });
  }

  hide(): void {
    this.pulse?.stop();
    this.setVisible(false);
  }
}
