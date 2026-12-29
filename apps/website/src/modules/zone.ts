/** Carte de l'Hérault et du Gard : tout est local, aucun fond de carte externe. */
import { $, $$, base, observer } from './outils';

type Commune = [nom: string, codes: string[], x: number, y: number, dep: string];
interface Config {
  km: number;
  depart: string;
  paliers: { km: number; nom: string; texte: string }[];
  reperes: string[];
}
const SVG = 'http://www.w3.org/2000/svg';
const el = (nom: string, attrs: Record<string, string | number>, texte?: string): SVGElement => {
  const e = document.createElementNS(SVG, nom);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (texte) e.textContent = texte;
  return e;
};
export const normaliser = (s: string): string =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[-'’]/g, ' ')
    .replace(/\bste\b/g, 'sainte')
    .replace(/\bst\b/g, 'saint')
    .replace(/\s+/g, ' ')
    .trim();

export function initZone(): void {
  const s = $('[data-zone]');
  if (!s) return;
  const cfg = JSON.parse(s.dataset.config!) as Config;
  const champ = $<HTMLInputElement>('input', s)!;
  const liste = $('[role="listbox"]', s)!;
  const resultat = $('[data-resultat]', s)!;
  const cercles = $('[data-cercles]', s)!;
  const villes = $('[data-villes]', s)!;
  const cible = $('[data-cible]', s)!;
  let communes: Commune[] = [];
  let depart: Commune | undefined;
  let proposees: Commune[] = [];
  let actif = -1;

  const charge = async () => {
    const r = await fetch(`${base}media/data/communes.json`);
    if (!r.ok) throw new Error(String(r.status));
    communes = (await r.json()) as Commune[];
    depart = communes.find((c) => c[0] === cfg.depart);
    if (depart) {
      const [, , cx, cy] = depart;
      for (const p of [...cfg.paliers].reverse()) cercles.append(el('circle', { class: 'palier', cx, cy, r: p.km / cfg.km }));
    }
    for (const nom of cfg.reperes) {
      const c = communes.find((x) => x[0] === nom);
      if (c) villes.append(el('circle', { class: 'ville', cx: c[2], cy: c[3], r: 4 }), el('text', { x: c[2] + 12, y: c[3] + 8 }, nom));
    }
  };
  let promesse: Promise<void> | null = null;
  const pret = (): Promise<void> => (promesse ??= charge());
  observer(s, (v) => v && pret().catch(() => undefined), '400px');

  const fermer = (): void => {
    liste.hidden = true;
    champ.setAttribute('aria-expanded', 'false');
    champ.removeAttribute('aria-activedescendant');
    actif = -1;
  };
  const ecrire = (titre: string, texte: string): void => {
    const b = document.createElement('b');
    b.textContent = titre;
    const p = document.createElement('p');
    p.textContent = texte;
    resultat.replaceChildren(b, p);
  };
  const choisir = (c: Commune): void => {
    champ.value = c[0];
    fermer();
    const [nom, , x, y] = c;
    const km = depart ? Math.round(Math.hypot(x - depart[2], y - depart[3]) * cfg.km) : null;
    const palier = km === null ? undefined : cfg.paliers.find((p) => km <= p.km);
    ecrire(
      palier && km !== null ? `${nom}, ${km < 3 ? 'tout près' : `à ${km} km environ`}` : nom,
      palier ? palier.texte : 'Je me déplace dans votre commune. Les frais éventuels vous sont annoncés avant le rendez-vous.',
    );
    villes.setAttribute('opacity', '0.35');
    const g = el('g', { class: 'cible' });
    if (depart && c !== depart) g.append(el('path', { d: `M${depart[2]} ${depart[3]}L${x} ${y}` }));
    g.append(el('rect', { x: x - 9, y: y - 14, width: 18, height: 28, transform: `translate(${x} ${y}) skewX(-19.8) translate(${-x} ${-y})` }));
    const aDroite = x > 640;
    g.append(el('text', { x: aDroite ? x - 24 : x + 24, y: y - 18, 'text-anchor': aDroite ? 'end' : 'start' }, nom));
    cible.replaceChildren(g);
  };
  const surligner = (i: number): void => {
    actif = i;
    $$('li', liste).forEach((l, k) => l.setAttribute('aria-selected', String(k === i)));
    if (i >= 0) champ.setAttribute('aria-activedescendant', `commune-${i}`);
  };
  const chercher = async (): Promise<void> => {
    const q = normaliser(champ.value);
    if (q.length < 2) return fermer();
    try {
      await pret();
    } catch {
      promesse = null;
      return ecrire('Carte indisponible', 'La liste des communes ne se charge pas. Réessayez dans un instant.');
    }
    if (q !== normaliser(champ.value)) return;
    const code = /^\d+$/.test(q);
    const rang = (c: Commune): number => {
      if (code) return c[1].some((p) => p.startsWith(q)) ? 0 : 9;
      const n = normaliser(c[0]);
      return n.startsWith(q) ? 0 : n.includes(` ${q}`) ? 1 : 9;
    };
    proposees = communes
      .map((c) => [rang(c), c] as const)
      .filter(([r]) => r < 9)
      .sort((a, b) => a[0] - b[0])
      .slice(0, 6)
      .map(([, c]) => c);
    if (!proposees.length) {
      fermer();
      if (q.length > 3)
        ecrire('Hors de ma zone habituelle', "Je travaille dans l'Hérault et le Gard. Pour une voiture un peu plus loin, écrivez-moi, on en parle.");
      return;
    }
    liste.replaceChildren(
      ...proposees.map((c, i) => {
        const l = document.createElement('li');
        l.id = `commune-${i}`;
        l.role = 'option';
        l.append(c[0]);
        const cp = document.createElement('span');
        cp.textContent = c[1].find((p) => code && p.startsWith(q)) ?? c[1][0] ?? '';
        l.append(cp);
        l.addEventListener('pointerdown', (e) => {
          e.preventDefault();
          choisir(c);
        });
        return l;
      }),
    );
    liste.hidden = false;
    champ.setAttribute('aria-expanded', 'true');
    surligner(0);
  };
  champ.addEventListener('input', () => void chercher());
  champ.addEventListener('blur', fermer);
  champ.addEventListener('keydown', (e) => {
    if (liste.hidden) return;
    const n = proposees.length;
    if (e.key === 'ArrowDown') surligner((actif + 1) % n);
    else if (e.key === 'ArrowUp') surligner((actif + n - 1) % n);
    else if (e.key === 'Enter' && proposees[actif]) choisir(proposees[actif]!);
    else if (e.key === 'Escape') fermer();
    else return;
    e.preventDefault();
  });
}
