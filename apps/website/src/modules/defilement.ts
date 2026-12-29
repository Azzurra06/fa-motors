/** Animations liées au défilement. Le défilement natif n'est jamais modifié. */
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';
import { $, $$, borne, calme, observer } from './outils';

gsap.registerPlugin(ScrollTrigger, SplitText);

function recit(): void {
  const s = $('[data-recit]');
  if (!s) return;
  const defile = $('.recit-defile', s)!;
  const images = $$('[data-recit-image]', s);
  const etapes = $$('[data-recit-etape]', s);
  const n = etapes.length;
  let active = Number.NaN;
  const maj = (p: number): void => {
    // p va de 0 à n + 1,2 : ouverture plein cadre, puis une unité par affirmation.
    const x = p * (n + 1.2);
    s.style.setProperty('--entree', String(gsap.parseEase('power2.inOut')(borne((x - 0.35) / 0.6))));
    s.style.setProperty('--sortie', String(borne((x - 0.2) / 0.5)));
    images[0]!.style.setProperty('--p', String(borne(x)));
    images.slice(1).forEach((im, i) => im.style.setProperty('--p', String(gsap.parseEase('power2.inOut')(borne((x - 0.85 - i) / 0.5)))));
    const i = Math.min(n - 1, Math.floor(x - 1.05));
    if (i === active) return;
    active = i;
    etapes.forEach((e, k) => {
      e.classList.toggle('est-active', k === Math.max(i, 0));
      e.classList.toggle('est-passee', k <= i);
    });
  };
  ScrollTrigger.create({ trigger: defile, start: 'top top', end: 'bottom bottom', onUpdate: (t) => maj(t.progress), onRefresh: (t) => maj(t.progress) });
  maj(0);
}

function parcours(): void {
  const s = $('[data-parcours]');
  if (!s) return;
  const tambour = $('[data-tambour]', s)!;
  $$('li', s).forEach((li) => {
    ScrollTrigger.create({
      trigger: li,
      start: 'top 62%',
      end: 'bottom 62%',
      onToggle: (t) => {
        li.classList.toggle('est-active', t.isActive);
        if (t.isActive) tambour.style.setProperty('--n', li.dataset.etape!);
      },
    });
  });
}

function titres(): void {
  if (calme.matches) return;
  // Grands titres : les mots montent derrière un cache incliné.
  $$('main h2, .planche h3').forEach((h) => {
    if (h.closest('.recit-ouverture')) return;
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
      { opacity: 1, stagger: 0.1, ease: 'none', scrollTrigger: { trigger: p, start: 'top 78%', end: 'bottom 52%', scrub: true } },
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
};
