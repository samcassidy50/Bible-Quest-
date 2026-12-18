import Phaser from 'phaser';
import { FONT_PIXEL, FONT_READ, tweenAsync } from '../util';
import { pixelBox, UI, UI_SCALE } from '../ui/pixelUi';
import { ITEMS, RUNES, runeLabel, type RuneId } from '../../core/battle/runes';
import { RECIPES, type RecipeId } from '../../core/battle/recipes';
import { runeHex, runeIcon } from '../runeIcon';

const INK = '#4a2c12';

/** How long the card stays up before it closes by itself (scene time, so ?fast=1 shortens it). */
export const BLESSING_CARD_MS = 5000;

/** A treasure (a Cave Run keepsake) shown on the card instead of a blessing. */
export interface TreasureCardInfo {
  name: string;
  icon: string;
}

/** A Forge recipe shown on the card: what goes in and what comes out. */
export interface RecipeCardInfo {
  recipe: RecipeId;
}

/**
 * The card that opens when the player taps a stone (the one the last foe left, or one on the
 * Cave Run's treasure chamber floor): a blessing as a big gem with its name and what it does, a
 * recipe as its two ingredients and the blessing they forge into, or a treasure with its name.
 * It closes by itself.
 */
export class BlessingCard extends Phaser.GameObjects.Container {
  constructor(scene: Phaser.Scene, content: RuneId | RecipeCardInfo | TreasureCardInfo) {
    const { width: W, height: H } = scene.scale.gameSize;
    super(scene, W / 2, H / 2);
    const pw = 230 * UI_SCALE;
    const ph = 156 * UI_SCALE;
    const top = -ph / 2;

    const backdrop = scene.add.rectangle(0, 0, W * 2, H * 2, 0x05030d, 0.5).setInteractive();
    const panel = pixelBox(scene, UI.panel, 0, 0, pw, ph);
    const recipe =
      typeof content === 'object' && 'recipe' in content ? RECIPES[content.recipe] : null;
    const kind = typeof content === 'string' ? 'blessing' : recipe ? 'recipe' : 'treasure';
    const title = scene.add
      .text(
        0,
        top + 64,
        kind === 'blessing' ? 'New Blessing!' : kind === 'recipe' ? 'New Recipe!' : 'Treasure!',
        {
          fontFamily: FONT_PIXEL,
          fontSize: '76px',
          fontStyle: 'bold',
          color: '#f4c95d',
          stroke: INK,
          strokeThickness: 10,
        },
      )
      .setOrigin(0.5);
    const parts: Phaser.GameObjects.GameObject[] = [backdrop, panel, title];
    let nameText: string;
    let nameColor: string;
    let detailText: string;
    const gy = top + 236;
    if (recipe) {
      // Two ingredients → the blessing they forge into.
      const out = runeLabel(recipe.output.kind, recipe.output.tier);
      const item = RUNES[recipe.output.kind].item;
      const [a, b] = recipe.inputs;
      parts.push(
        scene.add.circle(170, gy, 90, ITEMS[item].color, 0.25),
        runeIcon(scene, -230, gy, 96, RUNES[a.kind].item, a.kind, true, a.tier),
        scene.add
          .text(-150, gy, '+', { fontFamily: FONT_PIXEL, fontSize: '56px', color: INK })
          .setOrigin(0.5),
        runeIcon(scene, -70, gy, 96, RUNES[b.kind].item, b.kind, true, b.tier),
        scene.add
          .text(40, gy, '→', { fontFamily: FONT_PIXEL, fontSize: '64px', color: INK })
          .setOrigin(0.5),
        runeIcon(scene, 170, gy, 130, item, recipe.output.kind, true, recipe.output.tier),
      );
      nameText = out.name;
      nameColor = runeHex(item);
      detailText = `${out.effect}\nForge it at the Forge!`;
    } else if (kind === 'blessing') {
      const info = RUNES[content as RuneId];
      parts.push(
        scene.add.circle(0, gy, 96, ITEMS[info.item].color, 0.25),
        runeIcon(scene, 0, gy, 160, info.item, content as RuneId, false),
      );
      nameText = info.name;
      nameColor = runeHex(info.item);
      detailText = info.effect;
    } else {
      const treasure = content as TreasureCardInfo;
      parts.push(
        scene.add.circle(0, gy, 96, 0xf4c95d, 0.25),
        scene.add.text(0, gy, treasure.icon, { fontSize: '120px' }).setOrigin(0.5),
      );
      nameText = treasure.name;
      nameColor = '#d89a1c';
      detailText = 'A keepsake from the cave';
    }
    const name = scene.add
      .text(0, top + 348, nameText, {
        fontFamily: FONT_PIXEL,
        fontSize: '44px',
        fontStyle: 'bold',
        color: nameColor,
        stroke: '#ffffff',
        strokeThickness: 3,
      })
      .setOrigin(0.5);
    const detail = scene.add
      .text(0, top + (recipe ? 416 : 400), detailText, {
        fontFamily: FONT_READ,
        fontSize: recipe ? '26px' : '32px',
        fontStyle: 'bold',
        color: INK,
        align: 'center',
        wordWrap: { width: pw - 80 },
      })
      .setOrigin(0.5);
    this.add([...parts, name, detail]);
    this.setDepth(210).setScale(0.6).setAlpha(0);
    scene.add.existing(this);
  }

  async appear(): Promise<void> {
    await tweenAsync(this.scene, {
      targets: this,
      scale: 1,
      alpha: 1,
      duration: 300,
      ease: 'Back.out',
    });
  }

  async disappear(): Promise<void> {
    await tweenAsync(this.scene, { targets: this, scale: 0.6, alpha: 0, duration: 200 });
    this.destroy();
  }
}
