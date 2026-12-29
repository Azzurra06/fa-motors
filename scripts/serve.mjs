/** Sert le site compilé avec le serveur PHP intégré : pnpm serve [port] */
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';

const port = process.argv[2] ?? process.env.PORT ?? '8080';
if (!existsSync('apps/website/public/build/manifest.json')) {
  console.error("Ressources non compilées. Lancez d'abord : pnpm build");
  process.exit(1);
}
const php = spawn('php', ['-S', `localhost:${port}`, '-t', 'apps/website/public', 'apps/website/public/index.php'], {
  stdio: ['ignore', 'ignore', 'inherit'],
  env: { ...process.env, APP_ENV: process.env.APP_ENV ?? 'demo', PHP_CLI_SERVER_WORKERS: '6' },
});
php.on('error', () => console.error('PHP est introuvable. Sur macOS : brew install php'));
console.log(`FA Motors : http://localhost:${port}`);
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => php.kill());
