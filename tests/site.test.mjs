/**
 * Recette automatisée du site. Lancement : pnpm test (après pnpm build)
 * Démarre deux serveurs PHP : un en mode démo, un en mode production.
 */
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { after, before, describe, test } from 'node:test';
import { chromium } from 'playwright';

const DEMO = 'http://localhost:8191';
const PROD = 'http://localhost:8192';
const axe = readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8');
const FORMATS = [
  [1280, 650],
  [1366, 768],
  [1440, 700],
  [1440, 900],
  [1536, 864],
  [1920, 1080],
  [768, 1024],
  [390, 844],
  [375, 812],
];
let serveurs = [];
let nav;

const lire = (n) => JSON.parse(readFileSync(`content/${n}.json`, 'utf8'));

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
  test('production : aucun tarif fictif, aucune mention provisoire', async () => {
    const demo = await (await fetch(DEMO)).text();
    const prod = await (await fetch(PROD)).text();
    assert.match(demo, /99 €|99\u00a0€/);
    const tarifs = prod.slice(prod.indexOf('class="tarifs"'), prod.indexOf('class="foued"'));
    assert.ok(tarifs.includes('Sur devis'));
    assert.ok(!/\d\s*€/.test(tarifs), 'un montant fictif est publié');
    assert.ok(!/data-centimes="\d/.test(tarifs));
    for (const t of ['à venir', 'data-a-renseigner', 'à confirmer', 'démonstration']) assert.ok(!prod.includes(t), t);
  });
  test('périmètre : trois prestations principales, une complémentaire, plus aucune trace de l’ancienne', async () => {
    const interdit = /nettoy|lavage|detailing|lustrage/i;
    const parcourir = (d) =>
      readdirSync(d, { withFileTypes: true }).flatMap((f) => (f.name === 'build' ? [] : f.isDirectory() ? parcourir(`${d}/${f.name}`) : [`${d}/${f.name}`]));
    for (const f of ['content', 'apps', 'docs', 'packages', 'scripts']
      .flatMap((d) => (existsSync(d) ? parcourir(d) : []))
      .filter((f) => !f.includes('node_modules'))) {
      assert.ok(!interdit.test(f), f);
      if (/\.(json|php|css|ts|py|mjs|md)$/.test(f)) assert.ok(!interdit.test(readFileSync(f, 'utf8')), f);
    }
    const { prestations } = lire('prestations');
    assert.deepEqual(
      prestations.map((p) => [p.id, p.rang]),
      [
        ['inspection', 'principale'],
        ['recherche', 'principale'],
        ['mecanique', 'principale'],
        ['vente', 'complementaire'],
      ],
    );
    assert.equal((await fetch(`${DEMO}/nettoyage-automobile-domicile`)).status, 404);
  });
  test('comparaison avant/après : aucune trace dans le site', async () => {
    const vus = ['apps/website/src', 'apps/website/templates', 'apps/website/app', 'content', 'scripts/render', 'scripts/media'];
    const lus = (d) => readdirSync(d, { withFileTypes: true }).flatMap((f) => (f.isDirectory() ? lus(`${d}/${f.name}`) : [`${d}/${f.name}`]));
    for (const f of vus.flatMap(lus).filter((f) => /\.(json|php|css|ts|py|mjs)$/.test(f)))
      assert.ok(!/comparateur|comparaison|optique-(avant|apres)|multimedia-(avant|apres)/i.test(readFileSync(f, 'utf8')), f);
    assert.ok(!readdirSync('apps/website/public/media/scenes').some((f) => /-(avant|apres)-/.test(f)));
  });
  test('mécanique : sur devis, aucune liste d’interventions sur l’accueil', async () => {
    const [demo, prod] = await Promise.all([DEMO, PROD].map(async (u) => (await fetch(u)).text()));
    for (const t of ['Une autre intervention\u00a0? Contactez-moi.', 'Demander un devis']) assert.ok(demo.includes(t) && prod.includes(t), t);
    // Les listes détaillées, à valider par Foued, sont réservées à la page dédiée.
    for (const i of lire('mecanique').specialites.flatMap((x) => x.interventions)) assert.ok(!demo.includes(`<li>${i}`) && !prod.includes(`<li>${i}`), i);
    const tarifs = lire('tarifs');
    const lignes = tarifs.groupes.flatMap((g) => g.lignes).filter((l) => l.id.startsWith('meca-'));
    assert.equal(lignes.length, 4);
    for (const l of lignes) {
      assert.equal(l.mode, 'devis');
      assert.deepEqual(
        Object.keys(l.composantes),
        tarifs.composantes.map((c) => c.id),
      );
    }
  });
  test('devis mécanique : la définition du formulaire est complète et cohérente', () => {
    const f = lire('formulaires/devis-mecanique');
    assert.deepEqual(
      f.categories.map((c) => c.id),
      ['revision', 'freinage', 'optiques', 'multimedia', 'autre'],
    );
    const specialites = lire('mecanique').specialites.map((s) => `mecanique.${s.id}`);
    for (const c of f.categories) {
      const champs = [...c.champs, ...f.communs];
      assert.equal(new Set(champs.map((x) => x.id)).size, champs.length, 'identifiant en double');
      for (const x of champs) {
        if (x.source) assert.ok(specialites.includes(x.source), x.source);
        for (const [cle, val] of Object.entries(x.si ?? {}))
          for (const v of [val].flat()) assert.ok(champs.find((y) => y.id === cle).options.includes(v), `${x.id} : ${v}`);
      }
    }
    for (const id of ['immatriculation', 'photos', 'motorisation']) assert.ok(!f.communs.find((x) => x.id === id).requis);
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
  test('récit : la molette ouvre les contrôles un par un, dans les deux sens, sans geste mort', async () => {
    const p = await page({ viewport: { width: 1440, height: 700 } });
    await p.evaluate(() => scrollTo({ top: document.querySelector('.recit-defile').getBoundingClientRect().top + scrollY, behavior: 'instant' }));
    await p.waitForTimeout(200);
    assert.ok(await p.isVisible('.recit h2'));
    assert.equal(await p.locator('.recit .est-active').count(), 0, 'aucun contrôle ouvert à l’arrivée');
    const etat = () =>
      p.evaluate(() => ({
        i: [...document.querySelectorAll('[data-recit-etape]')].findIndex((e) => e.classList.contains('est-active')),
        jauge: [...document.querySelectorAll('[data-recit-segment]')].map((b) => b.style.getPropertyValue('--plein')).join(),
        fixe: Math.abs(document.querySelector('.recit-cadre').getBoundingClientRect().top) < 1,
      }));
    // Un cran de molette, puis attente de l'arrêt réel du défilement.
    const cran = async (y) => {
      const avant = await p.evaluate(() => scrollY);
      await p.mouse.wheel(0, y);
      await p.waitForFunction((a) => scrollY !== a, avant);
      await p.evaluate(async () => {
        for (let a = -1; a !== scrollY;) {
          a = scrollY;
          await new Promise((f) => setTimeout(f, 60));
        }
      });
    };
    await p.mouse.move(700, 350);
    await cran(120);
    assert.equal((await etat()).i, 0, 'un cran ouvre Pneus récents');
    const vus = [0];
    let precedent = await etat();
    for (let k = 0; k < 24; k++) {
      await cran(100);
      const e = await etat();
      if (!e.fixe) break;
      assert.notEqual(e.jauge, precedent.jauge, `cran ${k} sans retour visuel`);
      if (e.i !== vus.at(-1)) vus.push(e.i);
      precedent = e;
    }
    assert.deepEqual(vus, [0, 1, 2, 3, 4]);
    assert.equal((await etat()).fixe, false, 'la scène se libère');
    const retour = [];
    for (let k = 0; k < 30; k++) {
      await cran(-100);
      const e = await etat();
      if (e.i !== retour.at(-1)) retour.push(e.i);
      if (e.i < 0) break;
    }
    assert.deepEqual(retour, [4, 3, 2, 1, 0, -1]);
    await p.context().close();
  });
  test('récit : choix direct et clavier', async () => {
    const p = await page({ viewport: { width: 1440, height: 700 } });
    await p.evaluate(() => scrollTo({ top: document.querySelector('.recit-defile').getBoundingClientRect().top + scrollY + 130, behavior: 'instant' }));
    const ouvert = (i) => p.waitForFunction((k) => document.querySelectorAll('[data-recit-choix]')[k].getAttribute('aria-expanded') === 'true', i);
    await ouvert(0);
    await p.locator('[data-recit-choix]').nth(3).click();
    await ouvert(3);
    await p.waitForTimeout(1400);
    await ouvert(3);
    await p.keyboard.press('ArrowUp');
    await ouvert(2);
    await p.waitForTimeout(1400);
    await ouvert(2);
    assert.equal(await p.evaluate(() => document.activeElement.textContent), 'Moteur, rien à signaler');
    await p.locator('[data-recit-segment]').nth(4).click();
    await ouvert(4);
    await p.context().close();
  });
  for (const [width, height] of FORMATS)
    test(`composition en ${width} x ${height} : rien de coupé ni de superposé`, async () => {
      const p = await page({ viewport: { width, height } });
      await p.waitForTimeout(900);
      const hero = await p.evaluate(() => {
        const r = (e) => e.getBoundingClientRect();
        const b = [...document.querySelectorAll('.hero-actions .bouton')];
        const t = r(document.querySelector('.hero-titre'));
        const x = r(document.querySelector('.hero-texte'));
        return {
          visibles: b.filter((e) => r(e).bottom <= innerHeight && r(e).right <= innerWidth && r(e).left >= 0).length,
          coupes: b.filter((e) => e.scrollWidth > e.clientWidth + 1).map((e) => e.textContent.trim()),
          titre: t.left >= 0 && t.right <= innerWidth && t.top >= r(document.querySelector('.entete')).bottom - 12,
          ecart: x.top - t.bottom > 8,
          services: document.querySelectorAll('.service').length,
        };
      });
      assert.deepEqual(hero, { visibles: 3, coupes: [], titre: true, ecart: true, services: 3 });
      // Récit : chaque état tient dans la fenêtre.
      for (const k of [0, 130, 1e4]) {
        const reste = await p.evaluate(async (y) => {
          const d = document.querySelector('.recit-defile');
          scrollTo({ top: d.getBoundingClientRect().top + scrollY + Math.min(y, d.offsetHeight - innerHeight - 2), behavior: 'instant' });
          await new Promise((f) => setTimeout(f, 900));
          const a = document.querySelector('.petite-annonce').getBoundingClientRect();
          return [Math.round(a.top), Math.round(innerHeight - a.bottom)];
        }, k);
        assert.ok(reste[0] >= 0 && reste[1] >= 0, `annonce hors cadre (${k}) : ${reste}`);
      }
      // Les libellés des onglets et des points de contrôle ne débordent pas.
      const debords = await p.$$eval('.parcours-nav button, .exploration-liste button, .specialite button, .service, .contacts .bouton', (l) =>
        l
          .filter((e) => {
            // On mesure le texte lui-même : les plaques inclinées dépassent volontairement.
            const z = document.createRange();
            z.selectNodeContents(e);
            const [t, b] = [z.getBoundingClientRect(), e.getBoundingClientRect()];
            return t.right > b.right + 1 || t.left < b.left - 1 || t.bottom > b.bottom + 1;
          })
          .map((e) => e.textContent.trim()),
      );
      assert.deepEqual(debords, []);
      const mince = await p.$$eval('.parcours-nav button, .exploration-liste button, .specialite button, .bouton', (l) =>
        l.filter((e) => e.offsetHeight && e.offsetHeight < 44).map((e) => e.textContent.trim()),
      );
      assert.deepEqual(mince, []);
      await p.context().close();
    });
  test('redimensionnement : le récit garde son étape et rien ne déborde', async () => {
    const p = await page({ viewport: { width: 1440, height: 900 } });
    await p.evaluate(() => scrollTo({ top: document.querySelector('.recit-defile').getBoundingClientRect().top + scrollY + 130, behavior: 'instant' }));
    for (const [width, height] of [
      [1280, 650],
      [768, 1024],
      [390, 844],
      [1440, 700],
    ]) {
      await p.setViewportSize({ width, height });
      await p.waitForTimeout(500);
      assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), width);
    }
    assert.deepEqual(p.erreurs, []);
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
  test('parcours : les onglets changent les étapes', async () => {
    const p = await page();
    await p.click('#onglet-recherche');
    assert.ok(await p.isVisible('#parcours-recherche'));
    assert.ok(await p.isHidden('#parcours-inspection'));
    // Plus bas dans les étapes, changer d'onglet ramène à la première sans quitter la section.
    await p.evaluate(() => scrollTo({ top: document.querySelector('.parcours').getBoundingClientRect().bottom + scrollY - innerHeight, behavior: 'instant' }));
    await p.waitForTimeout(300);
    const barre = await p.locator('.parcours-nav').boundingBox();
    assert.ok(barre.y >= 0 && barre.y < 90, 'la navigation reste visible pendant la lecture');
    await p.click('#onglet-mecanique');
    await p.waitForFunction(() => document.querySelector('#parcours-mecanique li').classList.contains('est-active'));
    await p.waitForTimeout(900);
    const [nav2, li] = await p.evaluate(() =>
      ['.parcours-nav', '#parcours-mecanique li'].map((q) => document.querySelector(q).getBoundingClientRect()).map((b) => [b.top, b.bottom]),
    );
    assert.ok(li[0] >= nav2[1] - 2, 'la première étape est sous la navigation');
    await p.context().close();
  });
  test('parcours : navigation fine, un seul trait qui suit l’onglet actif', async () => {
    const p = await page({ reducedMotion: 'reduce' });
    await aller(p, '.parcours');
    for (const id of ['mecanique', 'recherche']) {
      await p.click(`#onglet-${id}`);
      const e = await p.evaluate((q) => {
        const [n, b] = [document.querySelector('.parcours-nav'), document.querySelector(q)];
        const t = b.querySelector('span').getBoundingClientRect();
        const st = getComputedStyle(n);
        return {
          x: Math.abs(parseFloat(st.getPropertyValue('--x')) - (t.left - n.getBoundingClientRect().left)) < 1.5,
          l: Math.abs(parseFloat(st.getPropertyValue('--l')) - t.width) < 1.5,
          fond: getComputedStyle(b).backgroundColor,
          mince: b.offsetHeight <= 64,
        };
      }, `#onglet-${id}`);
      assert.deepEqual(e, { x: true, l: true, fond: 'rgba(0, 0, 0, 0)', mince: true });
    }
    await p.context().close();
  });
  test('mécanique : accordéon à ouverture unique, la photographie suit', async () => {
    const p = await page();
    const etat = () =>
      p.evaluate(() => ({
        ouverts: [...document.querySelectorAll('.specialite button')].filter((b) => b.getAttribute('aria-expanded') === 'true').map((b) => b.id),
        image: [...document.querySelectorAll('[data-mecanique-image]')].findIndex((e) => e.classList.contains('est-devant')),
      }));
    assert.deepEqual(await etat(), { ouverts: ['specialite-revision'], image: 0 });
    const h = await p.$eval('.mecanique', (e) => e.offsetHeight);
    await p.click('#specialite-multimedia');
    await p.waitForSelector('#detail-revision p', { state: 'hidden', timeout: 5000 });
    assert.deepEqual(await etat(), { ouverts: ['specialite-multimedia'], image: 3 });
    assert.ok(await p.isVisible('#detail-multimedia p'));
    await p.focus('#specialite-freinage');
    await p.keyboard.press('Enter');
    await p.waitForSelector('#detail-multimedia p', { state: 'hidden', timeout: 5000 });
    await p.waitForTimeout(400);
    assert.deepEqual(await etat(), { ouverts: ['specialite-freinage'], image: 1 });
    assert.ok(Math.abs((await p.$eval('.mecanique', (e) => e.offsetHeight)) - h) <= 1, 'la section change de hauteur');
    // Rouvrir la fiche ouverte ne la referme pas : la photo a toujours son texte.
    await p.click('#specialite-freinage', { force: true });
    assert.deepEqual((await etat()).ouverts, ['specialite-freinage']);
    assert.deepEqual(p.erreurs, []);
    await p.context().close();
  });
  test('duo : au survol, les textes ne bougent pas et l’autre univers s’assombrit', async () => {
    const p = await page({ viewport: { width: 1440, height: 900 } });
    await aller(p, '.duo');
    const places = () => p.$$eval('.duo-texte, .duo-texte .bouton', (l) => l.map((e) => [e.getBoundingClientRect().left, e.offsetWidth, e.offsetTop]));
    await p.waitForTimeout(1200);
    const avant = await places();
    await p.hover('.duo-volet:last-child .duo-texte p');
    await p.waitForTimeout(1500);
    assert.deepEqual(await places(), avant);
    const o = await p.$$eval('.duo-volet', (l) =>
      l.map((v) => [getComputedStyle(v.querySelector('.duo-image'), '::after').opacity, getComputedStyle(v.querySelector('.duo-eclat')).opacity]),
    );
    assert.deepEqual(o, [
      ['0.3', '0'],
      ['0', '1'],
    ]);
    await p.context().close();
  });
  test('voiture : crédits des photographies et modèle du projet', async () => {
    const html = await (await fetch(`${DEMO}/credits`)).text();
    assert.match(html, /Alexander-93/);
    assert.match(html, /creativecommons\.org\/licenses\/by-sa\/4\.0/);
    assert.equal(html.match(/commons\.wikimedia\.org\/wiki\/File:/g).length, 3);
    assert.doesNotMatch(html, /Car Concept/);
    const glb = readFileSync('apps/website/public/media/3d/voiture.glb');
    assert.ok(glb.length < 1.8e6, `modèle 3D trop lourd : ${glb.length}`);
    const json = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString());
    assert.equal(json.images, undefined);
    const noms = json.materials.map((m) => m.name);
    for (const n of ['Laque', 'Glass', 'Headlight']) assert.ok(noms.includes(n), n);
  });
  test('exploration 3D : chargement différé et fiche', async () => {
    const p = await page();
    assert.equal(await p.evaluate(() => performance.getEntriesByType('resource').some((r) => r.name.endsWith('.glb'))), false);
    await aller(p, '.exploration');
    await p.waitForSelector('.est-3d', { timeout: 40000 });
    await p.click('#point-freinage');
    assert.ok(await p.isVisible('#fiche-freinage'));
    await p.click('[data-pas="1"]');
    assert.ok(await p.isVisible('#fiche-habitacle'));
    assert.equal(await p.textContent('[data-fiche-rang]'), '6');
    await p.click('[data-pas="-1"]');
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
