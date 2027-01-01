// Build the web app, sync Capacitor, assemble the debug APK and upload it to Firebase App Distribution.
//   FIREBASE_APP_ID   required  (Firebase console → Project settings → Your apps, "1:123:android:abc")
//   FIREBASE_GROUPS   optional  comma-separated tester group aliases
//   FIREBASE_TESTERS  optional  comma-separated tester emails
//   VERSION_CODE / VERSION_NAME  optional  default: git commit count / 1.0
// Log in once with `npx firebase-tools login` (or set GOOGLE_APPLICATION_CREDENTIALS for CI).
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

const appId = process.env.FIREBASE_APP_ID;
if (!appId) {
  console.error('Set FIREBASE_APP_ID (Firebase console → Project settings → Your apps).');
  process.exit(1);
}
const win = process.platform === 'win32';
const env = { ...process.env };
if (!env.ANDROID_HOME) {
  const sdk = win
    ? join(process.env.LOCALAPPDATA ?? '', 'Android', 'Sdk')
    : join(homedir(), 'Library', 'Android', 'sdk');
  if (existsSync(sdk)) env.ANDROID_HOME = sdk;
}

// Firebase treats a repeated versionCode as the same release, so use the commit count.
if (!env.VERSION_CODE) {
  const r = spawnSync('git', ['rev-list', '--count', 'HEAD'], { encoding: 'utf8' });
  if (r.status === 0) env.VERSION_CODE = r.stdout.trim();
}

function run(cmd, args, cwd = '.') {
  const r = spawnSync(cmd, args, { cwd, env, stdio: 'inherit', shell: win });
  if (r.status !== 0) process.exit(r.status ?? 1);
}

// Testers get the Gospel of John, which ordinary builds leave out (src/core/content/hiddenBooks.ts).
run('npm', ['run', 'cap:sync:john']);
run(win ? '.\\gradlew.bat' : './gradlew', ['assembleDebug'], 'android');

const args = [
  'firebase-tools@14',
  'appdistribution:distribute',
  'android/app/build/outputs/apk/debug/app-debug.apk',
  '--app',
  appId,
  '--release-notes',
  // Quoted: on Windows the command runs through a shell, which would split it at the spaces.
  `"Debug build ${new Date().toISOString().slice(0, 16).replace('T', ' ')}"`,
];
if (process.env.FIREBASE_GROUPS) args.push('--groups', process.env.FIREBASE_GROUPS);
if (process.env.FIREBASE_TESTERS) args.push('--testers', process.env.FIREBASE_TESTERS);
run('npx', args);
