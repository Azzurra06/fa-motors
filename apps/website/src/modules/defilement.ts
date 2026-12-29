/** Animations liées au défilement. Le défilement natif n'est jamais modifié. */
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';
import { $, $$, borne, calme, observer } from './outils';

gsap.registerPlugin(ScrollTrigger, SplitText);

/**
 * Récit de l'annonce : l'état affiché dépend seulement de la position de défilement.
 * -1 = introduction, puis un contrôle tous les --pas pixels. Le premier s'ouvre après --amorce,
 * soit un cran de molette. Rien n'est intercepté : on peut traverser, revenir ou choisir librement.
 */
function recit(): void {
  const s = $('[data-recit]');
  if (!s) return;
  const defile = $('.recit-defile', s)!;
  const cadre = $('.recit-cadre', s)!;
  const images = $$('[data-recit-image]', s);
  const etapes = $$('[data-recit-etape]', s);
  const choix = $$<HTMLButtonElement>('[data-recit-choix]', s);
  const segments = $$<HTMLButtonElement>('[data-recit-segment]', s);
  const compte = $('[data-recit-compte]', s)!;
  const invite = compte.textContent;
  const n = etapes.length;
  const AMORCE = 110;
  const RESTE = 0.6; // part du dernier pas parcourue avant de quitter la scène
  let etat = Number.NaN;
  let verrou: number | null = null;
  let minuteur = 0;

  const pas = (): number => (defile.offsetHeight - cadre.offsetHeight - AMORCE) / (n - 1 + RESTE);
  const poser = (i: number): void => {
    if (i === etat) return;
    etat = i;
    s.classList.toggle('est-intro', i < 0);
    images.forEach((im, k) => im.classList.toggle('est-ouverte', k <= i + 1));
    etapes.forEach((e, k) => {
      e.classList.toggle('est-active', k === i);
      e.classList.toggle('est-passee', k < i);
      choix[k]!.setAttribute('aria-expanded', String(k === i));
      segments[k]!.toggleAttribute('aria-current', k === i);
      segments[k]!.tabIndex = k === Math.max(i, 0) ? 0 : -1;
    });
    compte.textContent = i < 0 ? invite : `${i + 1} / ${n}`;
  };
  const lire = (): void => {
    const d = -defile.getBoundingClientRect().top - AMORCE;
    const u = pas();
    // Entre deux états, la jauge et le cadrage avancent : aucun geste n'est sans effet.
    segments.forEach((b, k) => b.style.setProperty('--plein', String(borne((d - k * u) / (k === n - 1 ? u * RESTE : u)))));
    const k = Math.max(etat || 0, 0);
    images[Math.min(n, (etat || 0) + 1)]!.style.setProperty('--avance', String(borne((d - k * u) / u)));
    if (verrou !== null) return;
    let i = Math.min(n - 1, Math.floor(d / u));
    // Légère inertie de seuil au retour, pour ne pas clignoter sur une frontière.
    if (i === etat - 1 && d > etat * u - 24) i = etat;
    poser(Math.max(-1, i));
  };
  const liberer = (): void => {
    if (verrou === null) return;
    verrou = null;
    clearTimeout(minuteur);
    lire();
  };
  const aller = (i: number): void => {
    clearTimeout(minuteur);
    verrou = i;
    poser(i);
    const y = scrollY + defile.getBoundingClientRect().top + AMORCE + (i + 0.3) * pas();
    scrollTo({ top: y, behavior: calme.matches ? 'auto' : 'smooth' });
    minuteur = window.setTimeout(liberer, 1200);
  };
  addEventListener('scrollend', liberer);
  for (const geste of ['wheel', 'touchstart'] as const) addEventListener(geste, liberer, { passive: true });

  for (const groupe of [choix, segments])
    groupe.forEach((b, i) => {
      b.addEventListener('click', () => aller(i));
      b.addEventListener('keydown', (e) => {
        const sens = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
        if (!sens) return;
        e.preventDefault();
        const k = borne(i + sens, 0, n - 1);
        aller(k);
        groupe[k]!.focus({ preventScroll: true });
      });
    });
  ScrollTrigger.create({ trigger: defile, start: 'top bottom', end: 'bottom top', onUpdate: lire, onRefresh: lire });
  lire();
}

let majParcours = (): void => undefined;
function parcours(): void {
  const s = $('[data-parcours]');
  if (!s) return;
  const tambour = $('[data-tambour]', s)!;
  const panneaux = $$('[role="tabpanel"]', s);
  majParcours = () => {
    const li = $$(
      'li',
      panneaux.find((p) => !p.hidden)!,
    );
    const seuil = innerHeight * 0.52;
    const i = Math.max(
      0,
      li.findLastIndex((l) => l.getBoundingClientRect().top <= seuil),
    );
    li.forEach((l, k) => l.classList.toggle('est-active', k === i));
    tambour.style.setProperty('--n', String(i));
  };
  ScrollTrigger.create({ trigger: s, start: 'top bottom', end: 'bottom top', onUpdate: () => majParcours(), onRefresh: () => majParcours() });
  majParcours();
}

function titres(): void {
  if (calme.matches) return;
  // Grands titres : les mots montent derrière un cache incliné.
  $$('main h2, .planche h3').forEach((h) => {
    if (h.closest('.recit')) return;
    SplitText.create(h, {
      type: 'words',
      mask: 'words',
      wordsClass: 'mot-anime',
      aria: 'none',
      autoSplit: true,
      onSplit: (d) => {
        d.masks.forEach((m) => {
          (m as HTMLElement).style.paddingBlock = '0.14em';
          (m as HTMLElement).style.marginBlock = '-0.14em';
        });
        return gsap.from(d.words, {
          yPercent: 125,
          rotate: 4,
          transformOrigin: '0 100%',
          duration: 1.05,
          stagger: 0.055,
          ease: 'expo.out',
          scrollTrigger: { trigger: h, start: 'top 88%', once: true },
        });
      },
    });
  });
  // Phrase de conclusion : elle s'éclaire mot à mot au fil du défilement.
  $$('[data-mots]').forEach((p) => {
    const d = SplitText.create(p, { type: 'words', aria: 'none' });
    gsap.fromTo(
      d.words,
      { opacity: 0.42 },
      { opacity: 1, stagger: 0.1, ease: 'none', scrollTrigger: { trigger: p, start: 'top 84%', end: 'bottom 60%', scrub: true } },
    );
  });
  $$('.hero-ligne > span').forEach((l, i) => gsap.from(l, { y: 34, duration: 1.3, delay: i * 0.08, ease: 'expo.out', clearProps: 'transform' }));
}

export function initDefilement(): void {
  recit();
  parcours();
  titres();

  const reperes = $('[data-reperes]');
  if (reperes) {
    const aiguille = $('[data-aiguille]', reperes)!;
    ScrollTrigger.create({ trigger: reperes, start: 'top 92%', end: 'bottom 45%', onUpdate: (t) => aiguille.style.setProperty('--p', String(t.progress)) });
  }
  $$('[data-devoile], [data-carte]').forEach((el) =>
    ScrollTrigger.create({ trigger: el, start: 'top 82%', once: true, onEnter: () => el.classList.add('est-visible') }),
  );
  if (!calme.matches) {
    $$('.planche-image').forEach((el) =>
      ScrollTrigger.create({ trigger: el, start: 'top bottom', end: 'bottom top', onUpdate: (t) => el.style.setProperty('--p', String(t.progress)) }),
    );
  }

  // La lumière du pied de page suit le pointeur, ou fait une ronde au défilement.
  const nom = $('[data-lampe-nom]');
  if (nom && matchMedia('(hover: hover)').matches) {
    nom.addEventListener('pointermove', (e) => {
      const r = nom.getBoundingClientRect();
      nom.style.setProperty('--x', `${e.clientX - r.left}px`);
      nom.style.setProperty('--y', `${e.clientY - r.top}px`);
    });
  } else if (nom && !calme.matches) {
    observer(nom, (v) => v && gsap.fromTo(nom, { '--x': '0%' }, { '--x': '85%', duration: 3, ease: 'power2.inOut', overwrite: true }));
  }
  document.fonts.ready.then(() => ScrollTrigger.refresh());
}

export const rafraichir = (): void => {
  ScrollTrigger.refresh();
  majParcours();
};
