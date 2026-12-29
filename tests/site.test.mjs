/**
 * Recette automatisée du lot 1. Lancement : pnpm test (après pnpm build)
 * Démarre deux serveurs PHP : un en mode démo, un en mode production.
 */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { after, before, describe, test } from 'node:test';
import { chromium } from 'playwright';

const DEMO = 'http://localhost:8191';
const PROD = 'http://localhost:8192';
const axe = readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8');
let serveurs = [];
let nav;

const servir = (port, APP_ENV) =>
  spawn('php', ['-S', `localhost:${port}`, '-t', 'apps/website/public', 'apps/website/public/index.php'], {
    stdio: 'ignore',
    env: { ...process.env, APP_ENV, PHP_CLI_SERVER_WORKERS: '4' },
  });
const page = async (options = {}, url = DEMO) => {
  const c = await nav.newContext({ viewport: { width: 1280, height: 800 }, ...options });
  const p = await c.newPage();
  p.erreurs = [];
  p.on('pageerror', (e) => p.erreurs.push(e.message));
  p.on('response', (r) => r.status() >= 400 && p.erreurs.push(`${r.status()} ${r.url()}`));
  await p.goto(url, { waitUntil: 'load' });
  return p;
};
const aller = (p, sel) => p.evaluate((s) => document.querySelector(s).scrollIntoView({ behavior: 'instant' }), sel);

before(async () => {
  serveurs = [servir(8191, 'demo'), servir(8192, 'production')];
  for (const u of [DEMO, PROD])
    for (let i = 0; i < 50; i++) {
      if (
        await fetch(`${u}/robots.txt`).then(
          (r) => r.ok,
          () => false,
        )
      )
        break;
      await new Promise((r) => setTimeout(r, 100));
    }
  nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
});
after(async () => {
  await nav?.close();
  serveurs.forEach((s) => s.kill());
});

describe('Serveur', { concurrency: true }, () => {
  test('codes de réponse et redirection', async () => {
    const code = async (c, o) => (await fetch(DEMO + c, { redirect: 'manual', ...o })).status;
    assert.equal(await code('/'), 200);
    assert.equal(await code('/credits'), 200);
    assert.equal(await code('/inspection-avant-achat'), 200);
    assert.equal(await code('/nexiste-pas'), 404);
    assert.equal(await code('/tarifs/'), 301);
    assert.equal(await code('/', { method: 'POST' }), 405);
  });
  test('tous les liens internes répondent', async () => {
    const html = await (await fetch(DEMO)).text();
    const liens = new Set([...html.matchAll(/href="(\/[^"#]*)"/g)].map((m) => m[1]));
    assert.ok(liens.size > 15);
    await Promise.all([...liens].map(async (l) => assert.equal((await fetch(DEMO + l)).status, 200, l)));
  });
  test('le contenu essentiel est dans le HTML initial', async () => {
    const html = await (await fetch(DEMO)).text();
    for (const t of ['Achetez', 'Une belle annonce ne dit pas tout.', 'Recherche personnalisée', 'Je m’appelle Foued.', 'Hérault et le Gard'])
      assert.ok(html.includes(t), t);
    assert.equal(html.match(/<h1/g).length, 1);
    assert.ok(!html.includes('—') && !html.includes('–'), 'tiret long interdit');
  });
  test('production : aucun tarif fictif, aucune mention provisoire, aucun faux avant/après', async () => {
    const demo = await (await fetch(DEMO)).text();
    const prod = await (await fetch(PROD)).text();
    assert.match(demo, /99 €|99\u00a0€/);
    const tarifs = prod.slice(prod.indexOf('class="tarifs"'), prod.indexOf('class="foued"'));
    assert.ok(tarifs.includes('Sur devis'));
    assert.ok(!/\d\s*€/.test(tarifs), 'un montant fictif est publié');
    assert.ok(!/data-centimes="\d/.test(tarifs));
    for (const t of ['à venir', 'data-a-renseigner', 'data-comparateur', 'à confirmer', 'démonstration']) assert.ok(!prod.includes(t), t);
  });
  test('aucun avis client inventé', async () => {
    assert.deepEqual(JSON.parse(readFileSync('content/avis.json')).avis, []);
    assert.ok(!(await (await fetch(DEMO)).text()).includes('class="avis"'));
  });
});

describe('Navigateur', { concurrency: 4 }, () => {
  for (const [width, height] of [
    [1920, 1080],
    [1280, 720],
    [768, 1024],
    [390, 844],
    [320, 568],
  ])
    test(`pas de débordement horizontal en ${width} px`, async () => {
      const p = await page({ viewport: { width, height } });
      assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width);
      assert.deepEqual(p.erreurs, []);
      await p.context().close();
    });
  test('menu au clavier : ouverture, échappement, retour du focus', async () => {
    const p = await page();
    await p.focus('[data-menu]');
    await p.keyboard.press('Enter');
    assert.equal(await p.getAttribute('[data-menu]', 'aria-expanded'), 'true');
    await p.keyboard.press('Tab');
    assert.ok(await p.evaluate(() => !!document.activeElement.closest('[data-volet]')));
    await p.keyboard.press('Escape');
    assert.equal(await p.getAttribute('[data-menu]', 'aria-expanded'), 'false');
    assert.ok(await p.evaluate(() => document.activeElement.matches('[data-menu]')));
    await p.context().close();
  });
  test('menu mobile : le reste de la page devient inerte', async () => {
    const p = await page({ viewport: { width: 390, height: 844 } });
    await p.click('[data-burger]');
    assert.ok(await p.evaluate(() => document.querySelector('main').inert && !document.querySelector('[data-mobile]').inert));
    await p.click('[data-burger]');
    assert.ok(await p.evaluate(() => !document.querySelector('main').inert));
    await p.context().close();
  });
  test('récit : chaque affirmation devient active au défilement', async () => {
    const p = await page();
    const vues = new Set();
    for (let i = 0; i <= 20; i++) {
      await p.evaluate((k) => {
        const d = document.querySelector('.recit-defile');
        scrollTo({ top: d.offsetTop + d.closest('.recit').offsetTop * 0 + (d.offsetHeight - innerHeight) * k, behavior: 'instant' });
      }, i / 20);
      await p.waitForTimeout(60);
      vues.add(await p.textContent('.est-active .affirmation'));
    }
    assert.equal(vues.size, 5);
    await p.context().close();
  });
  test('zone : recherche par nom et par code postal', async () => {
    const p = await page();
    await aller(p, '.zone');
    await p.fill('#commune', 'st gely');
    await p.waitForSelector('#communes li');
    assert.match(await p.textContent('#communes'), /Saint-Gély-du-Fesc/);
    await p.fill('#commune', '30000');
    await p.waitForFunction(() => /Nîmes/.test(document.querySelector('#communes').textContent));
    await p.keyboard.press('Enter');
    assert.match(await p.textContent('[data-resultat]'), /Nîmes, à \d+ km/);
    await p.fill('#commune', 'Bordeaux');
    await p.waitForFunction(() => /Hors de ma zone/.test(document.querySelector('[data-resultat]').textContent));
    await p.context().close();
  });
  test('comparateur utilisable au clavier', async () => {
    const p = await page({ reducedMotion: 'reduce' });
    await aller(p, '.comparateur');
    await p.focus('.comparaison:not([hidden]) input');
    await p.keyboard.press('Home');
    assert.equal(await p.$eval('.comparaison', (e) => e.style.getPropertyValue('--x')), '0');
    await p.context().close();
  });
  test('parcours : les onglets changent les étapes', async () => {
    const p = await page();
    await p.click('#onglet-recherche');
    assert.ok(await p.isVisible('#parcours-recherche'));
    assert.ok(await p.isHidden('#parcours-inspection'));
    await p.context().close();
  });
  test('exploration 3D : chargement différé et fiche', async () => {
    const p = await page();
    assert.equal(await p.evaluate(() => performance.getEntriesByType('resource').some((r) => r.name.endsWith('.glb'))), false);
    await aller(p, '.exploration');
    await p.waitForSelector('.est-3d', { timeout: 40000 });
    await p.click('#point-freinage');
    assert.ok(await p.isVisible('#fiche-freinage'));
    await p.click('[data-vue-ensemble]');
    assert.ok(await p.isHidden('#fiche-freinage'));
    await p.context().close();
  });
  test('sans JavaScript, tout reste lisible', async () => {
    const p = await page({ javaScriptEnabled: false });
    for (const s of ['.hero-titre', '.recit h2', '.reponse h3', '.tarifs-groupe li', '.foued h2']) assert.ok(await p.isVisible(s), s);
    await p.context().close();
  });
  test('mouvement réduit : aucun texte ne reste masqué', async () => {
    const p = await page({ reducedMotion: 'reduce' });
    assert.equal(await p.$$eval('main h2', (l) => l.filter((h) => getComputedStyle(h).opacity === '0').length), 0);
    assert.deepEqual(p.erreurs, []);
    await p.context().close();
  });
  for (const [nom, viewport] of [
    ['bureau', { width: 1280, height: 800 }],
    ['mobile', { width: 390, height: 844 }],
  ])
    test(`accessibilité (axe, WCAG 2.1 AA) : ${nom}`, async () => {
      const p = await page({ viewport, reducedMotion: 'reduce' });
      await p.evaluate(axe);
      const r = await p.evaluate(() => window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] }));
      assert.deepEqual(
        r.violations.map(
          (v) =>
            `${v.id}: ${v.nodes
              .slice(0, 4)
              .map((n) => n.target.join(' ') + ' ' + (n.any[0]?.message ?? ''))
              .join(' | ')}`,
        ),
        [],
      );
      await p.context().close();
    });
});
