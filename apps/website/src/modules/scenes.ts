/**
 * Défilement par scènes de la page d'accueil.
 *
 * Le document reste une page normale : sections successives, ancres, barre de défilement, historique.
 * Ce module est le seul à décider où la page s'arrête. Trois genres de scènes :
 *  - fixe   : elle tient dans la fenêtre, un seul arrêt ;
 *  - interne : elle est épinglée et déclare ses propres arrêts (récit de l'annonce, étapes) ;
 *  - libre  : son contenu dépasse la fenêtre, on la parcourt au défilement natif entre son début et sa fin.
 * Un geste de molette, de pavé tactile ou de clavier mène à l'arrêt suivant. Les arrêts sont relus à chaque geste :
 * polices, images, accordéons et changements de taille sont donc toujours pris en compte.
 */
import { $, $$, calme } from './outils';

interface Arret {
  y: number;
  /** Entre cet arrêt et le suivant, le défilement natif garde la main. */
  libre: boolean;
}

const internes = new Map<Element, () => number[]>();
/** Une scène épinglée déclare les positions (en pixels du document) de ses étapes. */
export const declarer = (el: Element, arrets: () => number[]): void => void internes.set(el, arrets);

const MARGE = 3; // tolérance d'arrivée, en pixels
const ecran = matchMedia('(hover: hover) and (pointer: fine) and (min-width: 901px) and (min-height: 600px)');
let animation = 0;
let finAnimation = 0;

function arrets(): Arret[] {
  const max = document.documentElement.scrollHeight - innerHeight;
  const liste: Arret[] = [];
  const poser = (y: number, libre: boolean): void => {
    const v = Math.min(max, Math.round(y));
    const avant = liste.at(-1);
    if (avant && v - avant.y <= MARGE) avant.libre ||= libre;
    else liste.push({ y: v, libre });
  };
  for (const el of $$('[data-ecran]')) {
    const haut = el.getBoundingClientRect().top + scrollY;
    const propres = internes.get(el)?.() ?? [];
    if (propres.length) propres.forEach((y) => poser(y, false));
    else {
      const reste = el.offsetHeight - innerHeight;
      poser(haut, reste > MARGE);
      if (reste > MARGE) poser(haut + reste, false);
    }
  }
  return liste;
}

/** La page est-elle en train de rejoindre un arrêt ? */
export const enRoute = (): boolean => animation !== 0;

/** Seul déplacement animé de la page : un nouveau trajet remplace le précédent. */
export function glisser(y: number, immediat = false): void {
  cancelAnimationFrame(animation);
  animation = 0;
  const distance = Math.abs(y - scrollY);
  if (distance < 1) return;
  if (immediat || calme.matches) return scrollTo({ top: y, behavior: 'instant' });
  // Calée sur l'horloge : une machine lente saute des images, elle n'allonge pas le trajet et ne retient pas le geste suivant.
  const depart = scrollY;
  const debut = performance.now();
  const duree = Math.min(900, 600 + (distance / innerHeight) * 240);
  const image = (): void => {
    const t = Math.min(1, (performance.now() - debut) / duree);
    const e = t < 0.5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2;
    scrollTo({ top: depart + (y - depart) * e, behavior: 'instant' });
    if (t < 1) animation = requestAnimationFrame(image);
    else {
      animation = 0;
      finAnimation = performance.now();
    }
  };
  animation = requestAnimationFrame(image);
}

/** Rejoint une scène, à son premier arrêt ou à l'étape demandée. */
export function rejoindre(el: Element, etape = 0): void {
  const y = internes.get(el)?.()[etape] ?? el.getBoundingClientRect().top + scrollY;
  glisser(y);
}

/** Arrêt visé par un geste, ou null si le défilement natif doit s'en charger. */
function cible(sens: 1 | -1, elan: number): number | null {
  const a = arrets();
  const y = scrollY;
  const i = Math.max(
    0,
    a.findLastIndex((p) => p.y <= y + MARGE),
  );
  const pose = Math.abs(a[i]!.y - y) <= MARGE;
  // Segment traversé : [bas de l'intervalle, haut de l'intervalle].
  const depart = sens > 0 || !pose ? i : i - 1;
  const but = a[sens > 0 ? i + 1 : depart];
  if (!but) return y;
  if (a[depart]?.libre && Math.abs(but.y - y) > Math.max(elan, 90)) return null;
  return but.y;
}

/** Le pointeur est-il sur une zone qui peut encore défiler par elle-même (liste, menu) ? */
function defileSeul(noeud: EventTarget | null, sens: number): boolean {
  for (let e = noeud as Element | null; e && e !== document.body; e = e.parentElement) {
    const reste = e.scrollHeight - e.clientHeight;
    if (reste > 1 && /auto|scroll/.test(getComputedStyle(e).overflowY) && (sens > 0 ? e.scrollTop < reste - 1 : e.scrollTop > 0)) return true;
  }
  return false;
}

export function initScenes(): void {
  if (!$('[data-hero]')) return;
  const actif = (): boolean => ecran.matches && !calme.matches && document.documentElement.style.overflow !== 'hidden';
  history.scrollRestoration = 'auto';

  /* Molette et pavé tactile. Un même geste produit des dizaines d'événements, puis une traîne d'inertie :
     après un déplacement, on ignore tout jusqu'à une pause ou une nouvelle impulsion. */
  let dernier = 0;
  let force = 0;
  let cumul = 0;
  let sensVerrou = 0;
  let crans = 0;
  addEventListener(
    'wheel',
    (e) => {
      if (!actif() || e.ctrlKey || e.metaKey || e.defaultPrevented || Math.abs(e.deltaX) > Math.abs(e.deltaY) || !e.deltaY) return;
      const d = e.deltaY * (e.deltaMode === 1 ? 40 : e.deltaMode === 2 ? innerHeight : 1);
      const sens = d > 0 ? 1 : -1;
      if (!animation && !sensVerrou && defileSeul(e.target, sens)) return;
      const t = e.timeStamp; // heure du geste, pas de son traitement : une page chargée ne crée pas de fausse pause
      const pause = t - dernier;
      const impulsion = Math.abs(d) > force * 1.4 + 6;
      // Molette à crans : valeurs entières et constantes, sans inertie.
      crans = Math.abs((e as WheelEvent & { wheelDelta?: number }).wheelDelta ?? 0) % 120 === 0 && Math.abs(d) >= 50 ? crans + 1 : 0;
      dernier = t;
      force = pause > 200 ? Math.abs(d) : force * 0.6 + Math.abs(d) * 0.4;
      if (animation) return e.preventDefault();
      if (sensVerrou) {
        const repos = t - finAnimation;
        if (pause < 180 && sens === sensVerrou && !(impulsion && repos > 120) && !(crans > 2 && repos > 260)) return e.preventDefault();
        sensVerrou = 0;
        cumul = 0;
      }
      if (pause > 200 || Math.sign(cumul) !== sens) cumul = 0;
      cumul += d;
      const y = cible(sens, Math.abs(d));
      if (y === null) return;
      e.preventDefault();
      if (Math.abs(cumul) < 8 || y === scrollY) return;
      sensVerrou = sens;
      glisser(y);
    },
    { passive: false },
  );

  addEventListener('keydown', (e) => {
    if (!actif() || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    const ici = document.activeElement as HTMLElement | null;
    if (ici?.closest('input, textarea, select, [contenteditable], [role="tab"], [role="slider"], [role="listbox"], [aria-roledescription]')) return;
    if (e.key === ' ' && ici?.closest('button, a, summary')) return;
    const sens = { ArrowDown: 1, PageDown: 1, ' ': e.shiftKey ? -1 : 1, ArrowUp: -1, PageUp: -1 }[e.key] as 1 | -1 | undefined;
    if (!sens) return;
    if (animation) return e.preventDefault();
    const y = cible(sens, e.key.startsWith('Arrow') ? 60 : innerHeight * 0.85);
    if (y === null) return;
    e.preventDefault();
    glisser(y);
  });

  // Tabulation : la section qui reçoit le focus devient la scène affichée.
  addEventListener('focusin', (e) => {
    const el = e.target as HTMLElement;
    const s = el.closest('[data-ecran]');
    if (!actif() || !s || !el.matches(':focus-visible')) return;
    const r = s.getBoundingClientRect();
    if (r.top <= MARGE && r.bottom >= innerHeight - MARGE) return;
    // Plus bas que la première fenêtre d'une scène libre : le navigateur a déjà amené l'élément à l'écran.
    if (el.getBoundingClientRect().bottom - r.top > innerHeight && !internes.has(s)) return;
    rejoindre(s);
  });

  // Barre de défilement, recherche dans la page, ancre, focus : jamais à cheval entre deux scènes.
  const recaler = (immediat = false): void => {
    if (!actif() || animation) return;
    const a = arrets();
    const i = a.findLastIndex((p) => p.y <= scrollY + MARGE);
    const [ici, apres] = [a[i], a[i + 1]];
    if (!ici || !apres || ici.libre || scrollY - ici.y <= MARGE) return;
    glisser(scrollY - ici.y < apres.y - scrollY ? ici.y : apres.y, immediat);
  };
  if ('onscrollend' in window) addEventListener('scrollend', () => recaler());
  else {
    let attente = 0;
    addEventListener(
      'scroll',
      () => {
        clearTimeout(attente);
        attente = window.setTimeout(recaler, 420);
      },
      { passive: true },
    );
  }

  // Changement de taille : on reste sur la même scène, à la même étape.
  let rang = -1;
  const memoriser = (): void => {
    if (!animation) rang = arrets().findIndex((p) => Math.abs(p.y - scrollY) <= MARGE);
  };
  addEventListener('scrollend', memoriser);
  let minuteur = 0;
  addEventListener('resize', () => {
    clearTimeout(minuteur);
    const garde = rang;
    minuteur = window.setTimeout(() => {
      const y = actif() ? arrets()[garde]?.y : undefined;
      if (y !== undefined) glisser(y, true);
      else recaler(true);
    }, 180);
  });
  addEventListener('load', () => recaler(true));
}
