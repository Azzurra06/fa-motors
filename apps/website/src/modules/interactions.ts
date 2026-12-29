import { rafraichir } from './defilement';
import { rejoindre } from './scenes';
import { $, $$, calme, onglets } from './outils';

export function initParcoursOnglets(): void {
  const s = $('[data-parcours]');
  if (!s) return;
  const listes = $$('[role="tabpanel"]', s);
  const nav = $('[data-parcours-nav]', s)!;
  const corps = $('.parcours-corps', s)!;
  const cadre = $('.parcours-cadre', s)!;
  // Un seul trait bleu : il glisse d'un intitulé à l'autre.
  const placer = (): void => {
    const b = $('[aria-selected="true"] span', nav)!;
    const [r, n] = [b.getBoundingClientRect(), nav.getBoundingClientRect()];
    nav.style.setProperty('--x', `${r.left - n.left}px`);
    nav.style.setProperty('--y', `${(b.closest('button') as HTMLElement).offsetTop + (b.closest('button') as HTMLElement).offsetHeight}px`);
    nav.style.setProperty('--l', String(r.width));
  };
  new ResizeObserver(placer).observe(nav);
  document.fonts.ready.then(placer);
  const marquer = onglets(nav, (i) => {
    marquer(i);
    placer();
    listes.forEach((l, k) => (l.hidden = k !== i));
    rafraichir();
    // Déjà plus bas dans les étapes : on remonte en douceur à la première du nouveau parcours.
    // (l'en-tête compact, 68 px, réapparaît quand on remonte : la place lui est réservée)
    if (getComputedStyle(cadre).position === 'sticky') return void (s.getBoundingClientRect().top < -4 && rejoindre(s));
    const haut = corps.getBoundingClientRect().top;
    const ecart = haut - nav.offsetHeight - 68;
    if (haut < nav.getBoundingClientRect().bottom - 4 && getComputedStyle(nav).position === 'sticky')
      scrollBy({ top: ecart, behavior: calme.matches ? 'auto' : 'smooth' });
  });
}

/** Mécanique à domicile : tout est replié au départ, une seule fiche ouverte à la fois, la photographie suit. */
export function initMecanique(): void {
  const s = $('[data-mecanique]');
  if (!s) return;
  // La première image est la vue générale : elle revient quand aucune fiche n'est ouverte.
  const images = $$('[data-mecanique-image]', s);
  const lignes = $$('[data-specialite]', s);
  const boutons = lignes.map((l) => $<HTMLButtonElement>('button', l)!);
  let ouverte = -1;
  const ouvrir = (i: number): void => {
    lignes.forEach((l, k) => {
      l.classList.toggle('est-ouverte', k === i);
      boutons[k]!.setAttribute('aria-expanded', String(k === i));
    });
    // La nouvelle photo se fond sur l'ancienne, qui reste dessous le temps du passage.
    images.forEach((im, k) => {
      im.classList.toggle('est-dessous', k === ouverte + 1);
      im.classList.toggle('est-devant', k === i + 1);
    });
    ouverte = i;
  };
  boutons.forEach((b, i) => b.addEventListener('click', () => ouvrir(i === ouverte ? -1 : i)));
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
