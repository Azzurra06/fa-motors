import { rafraichir } from './defilement';
import { $, $$, calme, observer, onglets } from './outils';

export function initParcoursOnglets(): void {
  const s = $('[data-parcours]');
  if (!s) return;
  const listes = $$('[role="tabpanel"]', s);
  const nav = $('[data-parcours-nav]', s)!;
  const corps = $('.parcours-corps', s)!;
  const marquer = onglets(nav, (i) => {
    marquer(i);
    listes.forEach((l, k) => (l.hidden = k !== i));
    rafraichir();
    // Déjà plus bas dans les étapes : on remonte en douceur à la première du nouveau parcours.
    // (l'en-tête compact, 68 px, réapparaît quand on remonte : la place lui est réservée)
    const haut = corps.getBoundingClientRect().top;
    const ecart = haut - nav.offsetHeight - 68;
    if (haut < nav.getBoundingClientRect().bottom - 4 && getComputedStyle(nav).position === 'sticky')
      scrollBy({ top: ecart, behavior: calme.matches ? 'auto' : 'smooth' });
  });
}

/** Mécanique à domicile : la grande image suit la spécialité choisie. */
export function initMecanique(): void {
  const s = $('[data-mecanique]');
  if (!s) return;
  const images = $$('[data-mecanique-image]', s);
  const details = $$('[role="tabpanel"]', s);
  let courant = 0;
  const marquer = onglets($('[role="tablist"]', s)!, (i) => {
    marquer(i);
    if (i === courant) return;
    // La nouvelle image balaie l'ancienne, qui reste dessous le temps du passage.
    images.forEach((im, k) => {
      im.classList.toggle('est-dessous', k === courant);
      im.classList.toggle('est-devant', k === i);
    });
    details.forEach((d, k) => d.classList.toggle('est-repliee', k !== i));
    courant = i;
  });
}

export function initComparateur(): void {
  const s = $('[data-comparateur]');
  if (!s) return;
  const scenes = $$('[data-comparaison]', s);
  scenes.forEach((c, k) => {
    const curseur = $<HTMLInputElement>('input', c)!;
    const poser = (x: number): void => c.style.setProperty('--x', String(x));
    let touche = false;
    curseur.addEventListener('input', () => {
      touche = true;
      poser(Number(curseur.value));
    });
    if (k > 0 || calme.matches) return;
    // Une seule démonstration du geste, à la première apparition.
    let vu = false;
    observer(
      c,
      (v) => {
        if (!v || vu) return;
        vu = true;
        const t0 = performance.now();
        const pas = (t: number): void => {
          if (touche) return;
          const q = Math.min(1, (t - t0) / 2400);
          const x = 50 + 26 * Math.sin(q * Math.PI * 2) * (1 - q * 0.4);
          curseur.value = String(x);
          poser(x);
          if (q < 1) requestAnimationFrame(pas);
        };
        requestAnimationFrame(pas);
      },
      '-35% 0px',
    );
  });
  const choix = $$('[data-choix]', s);
  choix.forEach((b, i) =>
    b.addEventListener('click', () => {
      choix.forEach((x, k) => x.setAttribute('aria-pressed', String(k === i)));
      scenes.forEach((x, k) => (x.hidden = k !== i));
    }),
  );
}

export function initTarifs(): void {
  const s = $('[data-tarifs]');
  if (!s) return;
  const nom = $('[data-compteur-nom]', s)!;
  const prefixe = $('[data-compteur-prefixe]', s)!;
  const chiffres = $('[data-compteur-chiffres]', s)!;
  const aide = $('[data-compteur-aide]', s)!;
  const lignes = $$('[data-ligne]', s);
  const montrer = (l: HTMLElement): void => {
    if (l.classList.contains('est-actif')) return;
    lignes.forEach((x) => x.classList.toggle('est-actif', x === l));
    nom.textContent = $('.ligne-nom', l)!.textContent;
    aide.textContent = $('.ligne-aide', l)!.textContent;
    prefixe.textContent = l.dataset.prefixe!;
    const c = l.dataset.centimes;
    chiffres.classList.toggle('est-texte', !c);
    if (!c) {
      chiffres.replaceChildren('Sur devis');
      return;
    }
    // Trois rouleaux, comme un compteur kilométrique.
    if (!$('.chiffre', chiffres)) {
      const rouleaux = Array.from({ length: 3 }, () => {
        const r = document.createElement('span');
        r.className = 'chiffre';
        const bande = document.createElement('span');
        for (const k of [' ', ...'0123456789']) {
          const d = document.createElement('i');
          d.textContent = k;
          bande.append(d);
        }
        r.append(bande);
        return r;
      });
      const euro = document.createElement('em');
      euro.textContent = '€';
      chiffres.replaceChildren(...rouleaux, euro);
      void chiffres.offsetWidth;
    }
    const v = String(Math.round(Number(c) / 100)).padStart(3, ' ');
    $$('.chiffre', chiffres).forEach((r, i) => {
      r.style.setProperty('--n', v[i] === ' ' ? '0' : String(Number(v[i]) + 1));
      r.style.display = v[i] === ' ' ? 'none' : '';
    });
  };
  lignes.forEach((l) => l.addEventListener('pointerenter', () => montrer(l)));
  montrer(lignes[1] ?? lignes[0]!);
  // Au clavier et au doigt, la ligne au centre de l'écran prend la main.
  if (!matchMedia('(hover: hover)').matches) {
    const io = new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && montrer(e.target as HTMLElement)), { rootMargin: '-48% 0px -48%' });
    lignes.forEach((l) => io.observe(l));
  }
}

export function initMessages(): void {
  const boite = $('[data-toast]')!;
  let fin = 0;
  document.addEventListener('click', (e) => {
    const b = (e.target as Element).closest<HTMLElement>('[data-a-renseigner]');
    if (!b) return;
    boite.textContent = b.dataset.aRenseigner!;
    boite.classList.add('est-visible');
    clearTimeout(fin);
    fin = window.setTimeout(() => boite.classList.remove('est-visible'), 5000);
  });
}
