/**
 * Prepare la voiture 3D pour le web : livree FA Motors, retrait des logos tiers,
 * simplification, textures WebP et compression Meshopt.
 * Usage : node scripts/media/optimize-model.mjs <source.glb> [sortie.glb]
 * Source : Khronos glTF-Sample-Assets / CarConcept (CC BY 4.0, Eric Chadwick - DGG).
 */
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, KHRMaterialsVariants, KHRMaterialsIridescence } from '@gltf-transform/extensions';
import { dedup, meshopt, prune, simplifyPrimitive, textureCompress, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';
import { statSync } from 'node:fs';

const [src, out = 'apps/website/public/media/3d/voiture.glb'] = process.argv.slice(2);
if (!src) throw new Error('Indiquez le fichier GLB source.');
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(src);
const root = doc.getRoot();

// Logos tiers : embleme du volant, marquage des pneus, plaque et badges emissifs.
for (const n of root.listNodes()) if (n.getName().startsWith('InteriorSteeringEmblem')) n.dispose();
for (const m of root.listMaterials()) {
  const name = m.getName();
  if (!['Dashboard', 'Headlight', 'Brakelight', 'Signallight'].includes(name)) {
    m.setEmissiveTexture(null).setEmissiveFactor([0, 0, 0]);
  }
  if (name === 'License') m.setBaseColorTexture(null).setBaseColorFactor([0.01, 0.012, 0.016, 1]);
  if (name === 'Tireside') {
    m.setBaseColorTexture(null).setBaseColorFactor([0.012, 0.013, 0.015, 1]).setNormalTexture(null).setRoughnessFactor(0.55);
  }
  if (name === 'Paint 1 Carmine') m.setName('Laque').setBaseColorFactor([0.009, 0.026, 0.085, 1]).setMetallicFactor(0.55).setRoughnessFactor(0.3);
  if (name === 'Paint 2 Carmine') m.setName('Carbone').setBaseColorFactor([0.006, 0.007, 0.01, 1]).setMetallicFactor(0.2).setRoughnessFactor(0.35);
  if (name === 'Interior 3 Carmine') m.setName('Sellerie').setBaseColorFactor([0.015, 0.035, 0.1, 1]);
  if (name === 'Brake') m.setBaseColorFactor([0.03, 0.14, 0.75, 1]);
}
for (const e of root.listExtensionsUsed()) {
  if (e instanceof KHRMaterialsVariants || e instanceof KHRMaterialsIridescence) e.dispose();
}
await doc.transform(prune(), dedup(), weld());
// Les balais d'essuie-glace pesent a eux seuls 24 000 triangles dans la source.
for (const mesh of root.listMeshes()) {
  const heavy = /Wipers$/.test(mesh.getName()) ? 0.06 : 0.55;
  for (const p of mesh.listPrimitives()) simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: heavy, error: heavy < 0.1 ? 0.02 : 0.0012 });
}
await doc.transform(
  prune(),
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 82 }),
  meshopt({ encoder: MeshoptEncoder, level: 'high' }),
);
await io.write(out, doc);
let tri = 0;
for (const m of root.listMeshes()) for (const p of m.listPrimitives()) tri += p.getIndices().getCount() / 3;
console.log(`${out} : ${(statSync(out).size / 1024).toFixed(0)} Ko, ${tri} triangles`);
