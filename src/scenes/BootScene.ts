import Phaser from 'phaser';
import type { DebugParams } from '../core/debugParams';
import { loadBackdropImages, useNearestFilterForBackdrops } from './backdrop/Backdrop';
import { loadHeroSheet, pixelHeroArt, useNearestFilter } from './hero/HeroSprite';
import { loadAngelSheet } from './angel/Angel';
import { loadIconsSheet } from './icons';
import { loadRunesSheet } from './runeIcon';
import { loadFoeSheets, useNearestFilterForFoes } from './battle/FoeSprite';
import { loadPixelUi } from './ui/pixelUi';

/** Loads assets (the hero sprite sheet, painted backdrop layers) and routes to the first scene, honouring `?scene=`. */
export class BootScene extends Phaser.Scene {
  constructor() {
    super('boot');
  }

  preload(): void {
    loadHeroSheet(this.load, pixelHeroArt(this.registry.get('debug') as DebugParams));
    loadBackdropImages(this.load);
    loadAngelSheet(this.load);
    loadIconsSheet(this.load);
    loadRunesSheet(this.load);
    loadFoeSheets(this.load);
    loadPixelUi(this.load);
  }

  create(): void {
    useNearestFilter(this.textures, pixelHeroArt(this.registry.get('debug') as DebugParams));
    useNearestFilterForBackdrops(this.textures);
    useNearestFilterForFoes(this.textures);
    const debug = this.registry.get('debug') as DebugParams;
    const target = debug.scene && debug.scene !== 'boot' ? debug.scene : 'title';
    // Scenes not built yet (battle, scripture) fall back to the title placeholder.
    this.scene.start(this.scene.manager.keys[target] ? target : 'title');
  }
}
