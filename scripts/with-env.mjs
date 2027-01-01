// Runs a command with environment variables set, on any system (`VAR=1 cmd` fails in Windows shells):
//   node scripts/with-env.mjs VITE_TEST_HOOKS=true VITE_INCLUDE_BOOKS=JHN npm run cap:sync
import { spawnSync } from 'node:child_process';

const args = process.argv.slice(2);
const env = { ...process.env };
while (/^\w+=/.test(args[0] ?? '')) {
  const [name, ...value] = args.shift().split('=');
  env[name] = value.join('=');
}
const [cmd, ...rest] = args;
if (!cmd) {
  console.error('Usage: node scripts/with-env.mjs NAME=value... command [arguments]');
  process.exit(1);
}
const r = spawnSync(cmd, rest, { env, stdio: 'inherit', shell: process.platform === 'win32' });
if (r.error) console.error(r.error.message);
process.exit(r.status ?? 1);
