/**
 * Rééclairage en direct.
 *
 * Chaque lampe du studio a été calculée séparément (scripts/render). La lumière étant additive,
 * il suffit d'additionner les couches avec des intensités variables pour déplacer l'éclairage,
 * avec la qualité d'un rendu hors ligne et le coût d'une simple image.
 */
import { $, base, borne, calme, observer } from '../modules/outils';
import plans from './plans.json';

interface Plan {
  gamma: number;
  lampes: { nom: string; expo: number; pose: number }[];
}
type Intensites = (nom: string, pose: number, i: number) => number;

const SOMMET = `attribute vec2 p;varying vec2 v;uniform vec4 c;void main(){v=(p*vec2(.5,-.5)+.5)*c.xy+c.zw;gl_Position=vec4(p,0.,1.);}`;
const FRAGMENT = `precision highp float;varying vec2 v;uniform sampler2D a,b,d,t;uniform vec3 wa,wb,wd;uniform float g,s;
float h(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233))+s)*43758.5453);}
void main(){
  float l=dot(pow(texture2D(a,v).rgb,vec3(g)),wa)+dot(pow(texture2D(b,v).rgb,vec3(g)),wb)+dot(pow(texture2D(d,v).rgb,vec3(g)),wd);
  vec3 k=texture2D(t,v).rgb;vec3 x=l*k*k*4.;
  x=clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);
  x=mix(12.92*x,1.055*pow(max(x,vec3(1e-5)),vec3(.41667))-.055,step(.0031308,x));
  x=vec3(.0314,.0353,.0471)+x*vec3(.9686,.9647,.9529);
  gl_FragColor=vec4(x+(h(gl_FragCoord.xy)-.5)/90.,1.);
}`;

const charger = (src: string): Promise<HTMLImageElement> => {
  const im = new Image();
  im.src = src;
  return im.decode().then(() => im);
};

export class Relight {
  private gl: WebGLRenderingContext;
  private plan!: Plan;
  private ratio = 1;
  private visible = false;
  private boucle = 0;
  private precedente = 0;
  private lenteur = 0;
  private emplacements: Record<string, WebGLUniformLocation | null> = {};

  constructor(
    private canvas: HTMLCanvasElement,
    private intensites: Intensites,
    private avant: (t: number) => boolean,
    private abandon: () => void,
  ) {
    // Sans carte graphique (rendu logiciel), l'image fixe vaut mieux qu'une animation saccadée.
    const gl = canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power', failIfMajorPerformanceCaveat: true });
    if (!gl) throw new Error('WebGL indisponible');
    this.gl = gl;
  }

  async demarrer(nom: string): Promise<void> {
    const { gl } = this;
    this.plan = (plans as Record<string, Plan>)[nom]!;
    const n = Math.ceil(this.plan.lampes.length / 3);
    const fichiers = [...Array.from({ length: n }, (_, i) => `l${i}`), 'c'];
    const images = await Promise.all(fichiers.map((f) => charger(`${base}media/scenes/${nom}-${f}.webp`)));
    this.ratio = images[0]!.naturalWidth / images[0]!.naturalHeight;

    const prog = gl.createProgram()!;
    for (const [type, code] of [
      [gl.VERTEX_SHADER, SOMMET],
      [gl.FRAGMENT_SHADER, FRAGMENT],
    ] as const) {
      const sh = gl.createShader(type)!;
      gl.shaderSource(sh, code);
      gl.compileShader(sh);
      gl.attachShader(prog, sh);
    }
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error('Shader non compilé');
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const p = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(p);
    gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);

    const unites = ['a', 'b', 'd', 't'];
    unites.forEach((u, i) => {
      const im = u === 't' ? images.at(-1)! : (images[i] !== images.at(-1) && images[i]) || null;
      gl.activeTexture(gl.TEXTURE0 + i);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      for (const [k, val] of [
        [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
        [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
        [gl.TEXTURE_MIN_FILTER, gl.LINEAR],
        [gl.TEXTURE_MAG_FILTER, gl.LINEAR],
      ] as const)
        gl.texParameteri(gl.TEXTURE_2D, k, val);
      if (im) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im);
      else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array(3));
      gl.uniform1i(gl.getUniformLocation(prog, u), i);
    });
    for (const u of ['wa', 'wb', 'wd', 'g', 's', 'c']) this.emplacements[u] = gl.getUniformLocation(prog, u);
    gl.uniform1f(this.emplacements.g!, this.plan.gamma);

    new ResizeObserver(() => {
      this.dimensionner();
      this.dessiner(performance.now());
    }).observe(this.canvas);
    this.dimensionner();
    observer(this.canvas, (v) => {
      this.visible = v;
      if (v) this.relancer();
    });
  }

  relancer(): void {
    if (this.boucle || !this.visible) return;
    this.precedente = 0;
    this.lenteur = 0;
    const pas = (t: number): void => {
      this.boucle = 0;
      const continuer = this.avant(t);
      this.dessiner(t);
      if (this.tropLent(t)) return this.abandon();
      if (continuer && this.visible) this.boucle = requestAnimationFrame(pas);
    };
    this.boucle = requestAnimationFrame(pas);
  }

  /**
   * Moins de 24 images par seconde de façon durable : on rend la main à l'image fixe.
   * Un accroc isolé est compensé par les images fluides qui suivent. Une pause remet la mesure à zéro.
   */
  private tropLent(t: number): boolean {
    const ecart = t - this.precedente;
    this.precedente = t;
    if (ecart > 1000) return false;
    this.lenteur = Math.max(0, this.lenteur + (ecart > 42 ? 1 : -1));
    return this.lenteur >= 10;
  }

  private dimensionner(): void {
    const { canvas, gl } = this;
    const { clientWidth: l, clientHeight: h } = canvas;
    if (!l || !h) return;
    // Le rendu source fait 2200 px au plus : inutile de calculer au-delà.
    const e = Math.min(devicePixelRatio, 1.75, 2200 / Math.max(l, h));
    canvas.width = Math.round(l * e);
    canvas.height = Math.round(h * e);
    gl.viewport(0, 0, canvas.width, canvas.height);
    // Même recadrage que object-fit: cover sur l'image fixe placée dessous.
    const img = canvas.parentElement && $<HTMLImageElement>('picture img', canvas.parentElement);
    const [fx = 50, fy = 50] = (img ? getComputedStyle(img).objectPosition : '50% 50%').split(' ').map(parseFloat);
    const r = l / h / this.ratio;
    const sx = Math.min(1, r);
    const sy = Math.min(1, 1 / r);
    gl.uniform4f(this.emplacements.c!, sx, sy, ((1 - sx) * fx) / 100, ((1 - sy) * fy) / 100);
  }

  private dessiner(t: number): void {
    const { gl, plan, emplacements: e } = this;
    const w = new Float32Array(9);
    plan.lampes.forEach((l, i) => (w[i] = l.expo * Math.max(0, this.intensites(l.nom, l.pose, i))));
    gl.uniform3fv(e.wa!, w.subarray(0, 3));
    gl.uniform3fv(e.wb!, w.subarray(3, 6));
    gl.uniform3fv(e.wd!, w.subarray(6, 9));
    gl.uniform1f(e.s!, (t % 1000) / 1000);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
}

/** Arrivée : [départ, durée] en secondes. Les griffes s'éclairent, puis les phares, puis le studio révèle les lignes. */
const ARRIVEE: Record<string, [number, number]> = {
  halo: [0, 2.2],
  griffes: [0.25, 0.9],
  phares: [0.95, 0.8],
  contre: [0.7, 1.4],
  flanc: [1.1, 1.6],
  tube1: [1.2, 1.4],
  tube2: [1.35, 1.4],
  tube3: [1.5, 1.4],
  tube4: [1.65, 1.4],
};
/** Montée en lumière continue, sans clignotement. */
const allumage = (nom: string, t: number): number => {
  const [debut, duree] = ARRIVEE[nom] ?? [0, 1];
  const x = borne((t - debut) / duree);
  return x * x * (3 - 2 * x);
};

export function initLumieres(): void {
  const hero = $('[data-hero]');
  const toile = hero && $<HTMLCanvasElement>('canvas', hero);
  if (hero && toile) {
    const etat = { x: 0.35, y: 0.5, cx: 0.35, cy: 0.5, souris: false, debut: 0, scroll: 0 };
    let t = 0;
    try {
      const scene = new Relight(
        toile,
        (nom, pose) => {
          const a = calme.matches ? 1 : allumage(nom, t);
          const extinction = 1 - borne(etat.scroll * 1.5);
          if (nom.startsWith('tube')) {
            const d = Number(nom.at(-1)) - 1 - etat.cx * 3;
            return a * extinction * pose * (0.62 + 0.95 * Math.exp((-d * d) / 0.8));
          }
          // Les optiques et la lueur du fond restent les dernières allumées quand on quitte la scène.
          if (nom === 'griffes' || nom === 'phares') return a * pose * (1.1 - 0.4 * borne((etat.scroll - 0.6) * 2.5));
          if (nom === 'halo') return a * pose * (1 - 0.35 * etat.scroll);
          if (nom === 'contre') return a * pose * (0.6 + 0.8 * (1 - etat.cy)) * (1 - 0.6 * etat.scroll);
          return a * extinction * pose;
        },
        (ms) => {
          etat.debut ||= ms;
          t = (ms - etat.debut) / 1000;
          if (calme.matches) return false;
          // Sans souris, une ronde lente parcourt les tubes.
          if (!etat.souris) etat.x = 0.42 + 0.42 * Math.sin(t * 0.42 - 0.4);
          etat.cx += (etat.x - etat.cx) * 0.06;
          etat.cy += (etat.y - etat.cy) * 0.06;
          etat.scroll = borne(scrollY / innerHeight);
          return true;
        },
        () => {
          hero.classList.add('sans-webgl');
          hero.querySelector('.hero-scene')!.classList.remove('est-allume');
        },
      );
      hero.addEventListener('pointermove', (e) => {
        if (e.pointerType !== 'mouse') return;
        etat.souris = true;
        etat.x = e.clientX / innerWidth;
        etat.y = e.clientY / innerHeight;
      });
      const mobile = matchMedia('(max-aspect-ratio: 1/1)');
      const nom = mobile.matches ? toile.dataset.relightMobile! : toile.dataset.relight!;
      scene.demarrer(nom).then(
        () => hero.querySelector('.hero-scene')!.classList.add('est-allume'),
        () => hero.classList.add('sans-webgl'),
      );
      // Rotation de l'appareil : l'image fixe du bon format reprend la main.
      mobile.addEventListener('change', () => {
        hero.classList.add('sans-webgl');
        toile.hidden = true;
      });
    } catch {
      hero.classList.add('sans-webgl');
    }
  }

  const final = $('[data-final]');
  const toileFin = final && $<HTMLCanvasElement>('canvas', final);
  if (final && toileFin) {
    observer(
      final,
      (() => {
        let fait = false;
        return (proche: boolean) => {
          if (!proche || fait) return;
          fait = true;
          let p = 0;
          try {
            const scene = new Relight(
              toileFin,
              (nom, pose, i) => {
                if (nom === 'feux') return pose * (0.7 + 0.9 * borne(p * 2 - 0.7));
                return pose * borne(p * 2.6 - 0.35 - i * 0.16) * (nom.startsWith('tube') ? 1.1 : 1);
              },
              () => {
                const r = final.getBoundingClientRect();
                p = calme.matches ? 1 : borne(1 - r.top / innerHeight);
                return !calme.matches;
              },
              () => final.classList.remove('est-allume'),
            );
            scene.demarrer('final').then(
              () => final.classList.add('est-allume'),
              () => undefined,
            );
          } catch {
            /* l'image fixe reste affichée */
          }
        };
      })(),
      '80% 0px',
    );
  }
}
