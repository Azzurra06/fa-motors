/**
 * Prepare la voiture 3D pour le web : fusion par materiau et compression Meshopt.
 * Usage : node scripts/media/optimize-model.mjs <source.glb> [sortie.glb]
 * Source : scripts/render/vehicule.py (modele realise pour le projet, sans marque ni logo).
 */
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, flatten, join, meshopt, prune, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { statSync } from 'node:fs';

const [src, out = 'apps/website/public/media/3d/voiture.glb'] = process.argv.slice(2);
if (!src) throw new Error('Indiquez le fichier GLB source.');
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(src);
const root = doc.getRoot();

for (const m of root.listMeshes()) for (const p of m.listPrimitives()) p.setAttribute('TEXCOORD_0', null);
// Une seule piece par materiau : une vingtaine d'appels de dessin au lieu de plusieurs centaines.
await doc.transform(prune(), dedup(), weld(), flatten(), join({ keepNamed: false }));
await doc.transform(prune(), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 16, quantizeNormal: 12 }));
await io.write(out, doc);
let tri = 0;
let appels = 0;
for (const m of root.listMeshes()) {
  for (const p of m.listPrimitives()) {
    tri += p.getIndices().getCount() / 3;
    appels++;
  }
}
console.log(`${out} : ${(statSync(out).size / 1024).toFixed(0)} Ko, ${tri} triangles, ${appels} appels de dessin`);
