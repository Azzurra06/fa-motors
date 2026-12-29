/** Développement : serveur PHP (pages) + Vite (styles et scripts, rechargement à chaud). */
import { spawn } from 'node:child_process';

const env = { ...process.env, APP_ENV: 'demo', VITE_DEV: 'http://localhost:5173', PHP_CLI_SERVER_WORKERS: '6' };
const enfants = [
  spawn('pnpm', ['--filter', '@fa/website', 'dev'], { stdio: 'inherit', env }),
  spawn('php', ['-S', 'localhost:8080', '-t', 'apps/website/public', 'apps/website/public/index.php'], { stdio: ['ignore', 'ignore', 'inherit'], env }),
];
console.log('\n  FA Motors : http://localhost:8080\n');
const fin = () => enfants.forEach((e) => e.kill());
for (const s of ['SIGINT', 'SIGTERM', 'exit']) process.on(s, fin);
enfants.forEach((e) => e.on('error', (x) => console.error(x.message)));
