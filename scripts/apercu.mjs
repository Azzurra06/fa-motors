/**
 * Exporte une copie statique du site (mode démo) dans dist/apercu, pour le montrer sans PHP.
 * Ce n'est pas la version à mettre en ligne. Lancement : pnpm build && pnpm preview
 */
import { spawn } from 'node:child_process';
import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';

const RESUME =
  "Aperçu de la page d'accueil de FA Motors, site vitrine sombre et immersif pour un mécanicien automobile indépendant. Voiture éclairée en direct, récit au défilement, exploration 3D, tarifs fictifs signalés et recherche de commune.";
const PORT = 8195;
const cible = 'dist/apercu';
const routes = ['/', '/credits', ...Object.keys(JSON.parse(readFileSync('content/navigation.json', 'utf8')).enPreparation)];
const fichier = (r) => (r === '/' ? 'index.html' : `${r.slice(1)}.html`);

rmSync(cible, { recursive: true, force: true });
mkdirSync(cible, { recursive: true });
for (const d of ['build', 'media', 'favicon.svg'])
  cpSync(`apps/website/public/${d}`, `${cible}/${d}`, { recursive: true, filter: (f) => !f.endsWith('.avif') });

const php = spawn('php', ['-S', `localhost:${PORT}`, '-t', 'apps/website/public', 'apps/website/public/index.php'], {
  stdio: 'ignore',
  env: { ...process.env, APP_ENV: 'demo', ASSET_BASE: './' },
});
try {
  for (let i = 0; i < 50 && !(await fetch(`http://localhost:${PORT}/robots.txt`).catch(() => null)); i++) await new Promise((r) => setTimeout(r, 100));
  for (const r of routes) {
    const rep = await fetch(`http://localhost:${PORT}${r}`);
    if (!rep.ok) throw new Error(`${rep.status} ${r}`);
    // Les url() posées dans une variable CSS sont résolues depuis la feuille de style (build/assets).
    // WebP seul : l'aperçu reste léger et lisible partout.
    const html = (await rep.text())
      .replaceAll('url(./', 'url(../../')
      .replace(/<source[^>]*image\/avif[^>]*>/g, '')
      .replace(/href="\.\/([a-z-]*)(#[^"]*)?"/g, (tout, chemin, ancre = '') => {
        if (!routes.includes(`/${chemin}`)) return tout;
        return chemin === '' && ancre && r === '/' ? `href="${ancre}"` : `href="${fichier(`/${chemin}`)}${ancre}"`;
      });
    writeFileSync(`${cible}/${fichier(r)}`, html.replace('</title>', `</title>\n<meta name="claude:search" content="${RESUME}">`));
  }
  console.log(`${cible} : ${routes.length} pages exportées.`);
} finally {
  php.kill();
}
