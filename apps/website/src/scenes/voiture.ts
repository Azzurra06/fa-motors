/** Voiture 3D explorable. Chargée uniquement à l'approche de la section. */
import {
  ACESFilmicToneMapping,
  BackSide,
  CanvasTexture,
  Color,
  Mesh,
  MeshBasicMaterial,
  type MeshPhysicalMaterial,
  PerspectiveCamera,
  PlaneGeometry,
  PMREMGenerator,
  Scene,
  SphereGeometry,
  SpotLight,
  Vector3,
  WebGLRenderer,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { $$, base, borne, calme, observer } from '../modules/outils';

interface Vue {
  /** point visé, angle autour de la voiture (0 = face), hauteur (radians), distance */
  cible: [number, number, number];
  angle: number;
  hauteur: number;
  distance: number;
}
/** Repère du modèle : x = côté conducteur, y = haut, z = avant. */
const POINTS: Record<string, Vue & { repere: [number, number, number] }> = {
  moteur: { repere: [0, 0.96, 1.55], cible: [0, 0.78, 1.4], angle: 0.35, hauteur: 0.42, distance: 4.5 },
  carrosserie: { repere: [0.88, 0.74, -0.15], cible: [0.7, 0.72, -0.25], angle: 1.05, hauteur: 0.1, distance: 4.9 },
  optiques: { repere: [0.72, 0.88, 1.88], cible: [0.5, 0.74, 1.9], angle: 0.5, hauteur: 0.12, distance: 3.3 },
  pneumatiques: { repere: [0.86, 0.1, 1.3], cible: [0.8, 0.42, 1.3], angle: 1.02, hauteur: 0.04, distance: 3.1 },
  freinage: { repere: [0.82, 0.42, -1.2], cible: [0.8, 0.42, -1.3], angle: 1.7, hauteur: 0.06, distance: 2.8 },
  habitacle: { repere: [0.68, 1.2, 0], cible: [0, 0.95, 0.1], angle: 1.25, hauteur: 0.34, distance: 3.8 },
  electronique: { repere: [0, 1.07, 0.98], cible: [0, 0.95, 0.7], angle: 0.25, hauteur: 0.5, distance: 3.9 },
  echappement: { repere: [0.46, 0.33, -2.12], cible: [0.2, 0.62, -1.9], angle: 2.72, hauteur: 0.1, distance: 4.3 },
};
const ENSEMBLE: Vue = { cible: [0, 0.68, 0], angle: 0.72, hauteur: 0.13, distance: 6.2 };

/** Studio de réflexion : quelques tubes dans le noir, comme les rendus du hero. */
function studio(): Scene {
  const s = new Scene();
  s.add(new Mesh(new SphereGeometry(20), new MeshBasicMaterial({ color: 0x04070e, side: BackSide })));
  const tube = (x: number, y: number, z: number, l: number, h: number, i: number, bleu = false): void => {
    const c = bleu ? new Color(0.6, 0.78, 1) : new Color(0.9, 0.95, 1);
    const m = new Mesh(new PlaneGeometry(l, h), new MeshBasicMaterial({ color: c.multiplyScalar(i), side: 2 }));
    m.position.set(x, y, z);
    m.lookAt(0, 0, 0);
    s.add(m);
  };
  for (const z of [-6, -3, 0, 3, 6]) tube(0, 7, z, 9, 0.5, 9);
  tube(9, 2.4, 0, 14, 0.9, 6);
  tube(-9, 2.2, 0, 14, 1.2, 7, true);
  // Un filet bas dessine la ligne de caisse, un panneau avant ouvre le capot.
  tube(7, 0.5, 3, 10, 0.18, 5);
  tube(0, 3, 11, 8, 1.4, 4);
  tube(0, 3, -11, 9, 1.4, 6, true);
  return s;
}

/** Ombre de contact dessinée : aucune ombre portée à calculer. */
function ombre(): Mesh {
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 256;
  const x = c.getContext('2d')!;
  x.filter = 'blur(13px)';
  x.fillStyle = '#000';
  x.fillRect(27, 36, 74, 184);
  const m = new Mesh(new PlaneGeometry(3.3, 6.2), new MeshBasicMaterial({ map: new CanvasTexture(c), transparent: true, opacity: 0.92, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  m.position.y = 0.012;
  return m;
}

export interface Voiture {
  choisir(id: string | null): void;
}

export async function creerVoiture(canvas: HTMLCanvasElement, reperes: HTMLElement, rotation: HTMLElement, ids: string[]): Promise<Voiture> {
  const rendu = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  rendu.toneMapping = ACESFilmicToneMapping;
  rendu.toneMappingExposure = 1.3;
  const scene = new Scene();
  const pmrem = new PMREMGenerator(rendu);
  scene.environment = pmrem.fromScene(studio(), 0.004, 0.1, 100, { size: 512 }).texture;
  const appoint = new SpotLight(0xdfeaff, 60, 20, 0.7, 1);
  appoint.position.set(4, 6, 6);
  scene.add(appoint, ombre());

  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`${base}media/3d/voiture.glb`);
  gltf.scene.traverse((o) => {
    if (!(o instanceof Mesh)) return;
    const m = o.material as MeshPhysicalMaterial;
    if (m.name === 'Glass') {
      // La transmission physique coûte une passe de rendu entière : un verre fumé suffit.
      m.transmission = 0;
      m.transparent = true;
      m.opacity = 0.34;
      m.color.set(0x05080f);
      m.roughness = 0.02;
      m.metalness = 0;
      m.depthWrite = false;
    }
    if (m.name === 'Headlight') m.emissiveIntensity = 5;
  });
  scene.add(gltf.scene);

  const camera = new PerspectiveCamera(30, 1, 0.1, 60);
  const vue = { x: 0, y: 0.5, z: 0, angle: ENSEMBLE.angle - 0.9, hauteur: 0.3, distance: 9, decalage: 0 };
  let but: Vue = ENSEMBLE;
  let choisi: string | null = null;
  let recul = 1;
  let etroit = false;
  let visible = false;
  let prise: { x: number; y: number } | null = null;
  let dernierGeste = 0;
  let image = 0;
  let densite = Math.min(devicePixelRatio, 2);
  const boutons = $$('[data-repere]', reperes);
  boutons.forEach((b, i) => b.style.setProperty('--i', String(i)));
  const p = new Vector3();
  // Dernière vue dessinée : tant qu'elle ne change pas, la carte graphique se repose.
  let pose = '';

  const dimensionner = (): void => {
    const { clientWidth: l, clientHeight: h } = canvas.parentElement!;
    if (!l || !h) return;
    rendu.setPixelRatio(densite);
    rendu.setSize(l, h, false);
    camera.aspect = l / h;
    etroit = l < 900;
    // La voiture doit toujours tenir dans la largeur.
    recul = Math.max(1, 1.36 / camera.aspect);
    camera.updateProjectionMatrix();
    pose = '';
  };

  const placer = (dt: number): void => {
    const k = calme.matches ? 1 : 1 - Math.exp(-dt * 3.4);
    const [x, y, z] = but.cible;
    const vers = (a: 'x' | 'y' | 'z' | 'angle' | 'hauteur' | 'distance' | 'decalage', b: number): void => {
      vue[a] += (b - vue[a]) * k;
    };
    vers('x', x);
    vers('y', y);
    vers('z', z);
    vers('angle', but.angle);
    vers('hauteur', but.hauteur);
    vers('distance', but.distance * (choisi ? Math.sqrt(recul) : recul));
    // Fiche à droite : le sujet glisse vers la gauche.
    vers('decalage', etroit ? 0 : choisi ? 0.19 : -0.07);
    const { clientWidth: l, clientHeight: h } = canvas;
    camera.setViewOffset(l, h, vue.decalage * l, etroit ? 0 : -0.03 * h, l, h);
    const r = vue.distance * Math.cos(vue.hauteur);
    camera.position.set(vue.x + Math.sin(vue.angle) * r, vue.y + Math.sin(vue.hauteur) * vue.distance, vue.z + Math.cos(vue.angle) * r);
    camera.lookAt(vue.x, vue.y, vue.z);
  };

  const marquer = (): void => {
    camera.updateMatrixWorld();
    rotation.style.setProperty('--ax', Math.sin(vue.angle).toFixed(3));
    rotation.style.setProperty('--ay', Math.cos(vue.angle).toFixed(3));
    boutons.forEach((b, i) => {
      const id = ids[i]!;
      const pt = POINTS[id]!;
      p.fromArray(pt.repere);
      // Un repère est « derrière » quand la caméra est de l'autre côté de la voiture.
      const devant = Math.cos(vue.angle - (id === 'moteur' || id === 'electronique' ? vue.angle : Math.atan2(pt.repere[0] * 2, pt.repere[2]))) > -0.05;
      p.project(camera);
      b.style.transform = `translate(${((p.x + 1) / 2) * canvas.clientWidth}px, ${((1 - p.y) / 2) * canvas.clientHeight}px)`;
      b.classList.toggle('est-derriere', !devant);
      b.classList.toggle('est-actif', id === choisi);
    });
  };

  let avant = 0;
  let lentes = 0;
  const boucle = (t: number): void => {
    image = 0;
    const dt = Math.min(0.05, (t - avant) / 1000);
    if (t - avant > 34 && avant) lentes++;
    else lentes = Math.max(0, lentes - 1);
    // Appareil à la peine : on réduit la densité de pixels plutôt que la fluidité.
    if (lentes > 24 && densite > 1) {
      densite = Math.max(1, densite - 0.5);
      lentes = 0;
      dimensionner();
    }
    avant = t;
    if (!choisi && !prise && !calme.matches && t - dernierGeste > 2600) but = { ...but, angle: but.angle + dt * 0.12 };
    placer(dt);
    const nouvelle = `${choisi} ${Object.values(vue).map((n) => n.toFixed(4))}`;
    if (nouvelle !== pose) {
      pose = nouvelle;
      marquer();
      rendu.render(scene, camera);
    }
    if (visible) image = requestAnimationFrame(boucle);
  };

  new ResizeObserver(dimensionner).observe(canvas.parentElement!);
  dimensionner();

  canvas.addEventListener('pointerdown', (e) => {
    prise = { x: e.clientX, y: e.clientY };
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!prise) return;
    const amplitude = choisi ? 0.0025 : 0.0062;
    but = {
      ...but,
      angle: but.angle - (e.clientX - prise.x) * amplitude,
      hauteur: borne(but.hauteur + (e.clientY - prise.y) * 0.003, 0.02, 0.95),
    };
    prise = { x: e.clientX, y: e.clientY };
    dernierGeste = performance.now();
  });
  for (const fin of ['pointerup', 'pointercancel'] as const) canvas.addEventListener(fin, () => (prise = null));

  await rendu.compileAsync(scene, camera);
  observer(canvas, (v) => {
    visible = v;
    avant = 0;
    if (v && !image) image = requestAnimationFrame(boucle);
  });

  return {
    choisir(id) {
      choisi = id;
      const v = id ? POINTS[id]! : ENSEMBLE;
      // On rejoint l'angle voulu par le chemin le plus court.
      const tour = Math.round((vue.angle - v.angle) / (2 * Math.PI)) * 2 * Math.PI;
      but = { ...v, angle: v.angle + tour };
      dernierGeste = performance.now();
    },
  };
}
