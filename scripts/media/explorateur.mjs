/**
 * Image de repli de l'exploration : capture de la voiture 3D dans la page.
 * Usage : pnpm build, puis pnpm serve dans un autre terminal, puis node scripts/media/explorateur.mjs [url]
 */
import { chromium } from 'playwright';
import sharp from 'sharp';

const [url = 'http://localhost:8080/'] = process.argv.slice(2);
const nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await nav.newPage({ viewport: { width: 1920, height: 1080 }, reducedMotion: 'reduce' });
await p.goto(url);
await p.evaluate(() => document.querySelector('.exploration').scrollIntoView({ behavior: 'instant' }));
await p.waitForSelector('.est-3d', { timeout: 60000 });
const fond = await p.evaluate(() => getComputedStyle(document.querySelector('.exploration')).background);
await p.addStyleTag({
  content:
    `body *{visibility:hidden!important}.exploration-scene,.exploration-scene canvas{visibility:visible!important}.exploration-scene{background:${fond}}` +
    '.exploration-scene{position:fixed!important;inset:0!important;width:1920px!important;height:1080px!important;z-index:999}.reperes-3d,.rotation{display:none!important}.exploration-scene canvas{width:100%!important;height:100%!important}',
});
await p.waitForTimeout(3000);
const image = await p.locator('.exploration-scene').screenshot();
await nav.close();
for (const l of [480, 900, 1920]) {
  const f = `apps/website/public/media/scenes/explorateur-${l}`;
  await sharp(image).resize(l).webp({ quality: 80 }).toFile(`${f}.webp`);
  await sharp(image).resize(l).avif({ quality: 58 }).toFile(`${f}.avif`);
}
