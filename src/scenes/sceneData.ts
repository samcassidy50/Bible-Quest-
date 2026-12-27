import Phaser from 'phaser';

/**
 * Phaser keeps the data a scene was last started with and hands it to `init` and `create` again
 * whenever the scene is next started without any (`scene.start(key)`). The Story Cards would
 * then reopen on the page last turned to, the Forge with the last recipe picked, and a Cave Run would
 * keep counting attempts. Clearing it at shutdown makes every plain start a fresh one, while
 * `scene.start(key, data)` and `scene.restart(data)` still pass their data.
 */
export function forgetStartData(game: Phaser.Game): void {
  for (const scene of game.scene.getScenes(false)) {
    scene.events.on(Phaser.Scenes.Events.SHUTDOWN, () => {
      scene.sys.settings.data = {};
    });
  }
}
