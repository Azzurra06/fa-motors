/**
 * Prépare dist/hostinger : arborescence à déposer dans le dossier du domaine.
 * N'envoie rien. Lancement : pnpm build && pnpm package
 */
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync, statSync } from 'node:fs';
import { join } from 'node:path';

if (!existsSync('apps/website/public/build/manifest.json')) {
  console.error("Ressources non compilées. Lancez d'abord : pnpm build");
  process.exit(1);
}
const cible = 'dist/hostinger';
rmSync(cible, { recursive: true, force: true });
mkdirSync(cible, { recursive: true });
cpSync('apps/website/public', join(cible, 'public_html'), { recursive: true });
for (const d of ['app', 'templates']) cpSync(join('apps/website', d), join(cible, d), { recursive: true });
cpSync('content', join(cible, 'content'), { recursive: true });
cpSync('.env.example', join(cible, '.env.example'));

const poids = (d) =>
  readdirSync(d, { withFileTypes: true }).reduce((t, f) => t + (f.isDirectory() ? poids(join(d, f.name)) : statSync(join(d, f.name)).size), 0);
console.log(`${cible} prêt (${(poids(cible) / 1e6).toFixed(1)} Mo). Aucun envoi effectué. Voir docs/DEPLOYMENT.md.`);
