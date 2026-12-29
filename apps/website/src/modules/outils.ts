export const $ = <T extends Element = HTMLElement>(s: string, r: ParentNode = document): T | null => r.querySelector<T>(s);
export const $$ = <T extends Element = HTMLElement>(s: string, r: ParentNode = document): T[] => [...r.querySelectorAll<T>(s)];
export const borne = (x: number, a = 0, b = 1): number => Math.min(b, Math.max(a, x));
export const calme = matchMedia('(prefers-reduced-motion: reduce)');
export const base = document.documentElement.dataset.base ?? '/';

/** Prévient quand un élément entre ou sort de l'écran. */
export function observer(el: Element, suite: (visible: boolean) => void, marge = '0px'): void {
  new IntersectionObserver((e) => suite(e.at(-1)!.isIntersecting), { rootMargin: marge }).observe(el);
}

/** Navigation clavier d'un groupe d'onglets (flèches, début, fin). */
export function onglets(liste: HTMLElement, choisir: (i: number) => void): (i: number) => void {
  const tabs = $$<HTMLButtonElement>('[role="tab"]', liste);
  const marquer = (i: number): void =>
    tabs.forEach((t, k) => {
      t.setAttribute('aria-selected', String(k === i));
      t.tabIndex = k === Math.max(i, 0) ? 0 : -1;
    });
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => choisir(i));
    t.addEventListener('keydown', (e) => {
      const n = tabs.length;
      const cible = { ArrowRight: (i + 1) % n, ArrowDown: (i + 1) % n, ArrowLeft: (i + n - 1) % n, ArrowUp: (i + n - 1) % n, Home: 0, End: n - 1 }[e.key];
      if (cible === undefined) return;
      e.preventDefault();
      tabs[cible]!.focus();
      choisir(cible);
    });
  });
  return marquer;
}
