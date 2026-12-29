import { $, $$ } from './outils';

export function initEntete(): void {
  const e = $('[data-entete]')!;
  const bouton = $<HTMLButtonElement>('[data-menu]', e)!;
  const volet = $('[data-volet]', e)!;
  const burger = $<HTMLButtonElement>('[data-burger]', e)!;
  const mobile = $('[data-mobile]')!;
  const contenu = [$('main')!, $('.pied')!];

  let avant = scrollY;
  const defile = (): void => {
    const y = scrollY;
    e.classList.toggle('est-compact', y > 60);
    if (Math.abs(y - avant) > 6) {
      e.classList.toggle('est-cache', y > avant && y > innerHeight * 0.8 && !e.classList.contains('est-ouvert'));
      avant = y;
    }
    document.documentElement.style.setProperty('--entete', e.classList.contains('est-cache') ? '0px' : '68px');
    const max = document.documentElement.scrollHeight - innerHeight;
    e.style.setProperty('--lu', String(max > 0 ? y / max : 0));
  };
  addEventListener('scroll', defile, { passive: true });
  defile();

  const volets = (ouvert: boolean): void => {
    bouton.setAttribute('aria-expanded', String(ouvert));
    volet.classList.toggle('est-ouvert', ouvert);
    e.classList.toggle('est-ouvert', ouvert || burger.getAttribute('aria-expanded') === 'true');
  };
  const estOuvert = (): boolean => volet.classList.contains('est-ouvert');
  bouton.addEventListener('click', () => volets(!estOuvert()));
  // Survol : ouverture après une courte intention, sans gêner le clic ni le clavier.
  const item = bouton.parentElement!;
  let minuteur = 0;
  if (matchMedia('(hover: hover)').matches) {
    bouton.addEventListener('pointerenter', () => (minuteur = window.setTimeout(() => volets(true), 160)));
    bouton.addEventListener('pointerleave', () => clearTimeout(minuteur));
    bouton.addEventListener('pointerdown', () => clearTimeout(minuteur));
    e.addEventListener('pointerleave', () => estOuvert() && !volet.matches(':focus-within') && volets(false));
  }
  item.addEventListener('focusout', (ev) => {
    if (ev.relatedTarget && !item.contains(ev.relatedTarget as Node)) volets(false);
  });
  const images = $$('.volet-images picture', volet);
  $$('[data-apercu]', volet).forEach((a, i) => {
    const montrer = (): void => images.forEach((im, k) => im.classList.toggle('est-actif', k === i));
    a.addEventListener('pointerenter', montrer);
    a.addEventListener('focus', montrer);
  });

  const menu = (ouvert: boolean): void => {
    burger.setAttribute('aria-expanded', String(ouvert));
    $('.burger-texte', burger)!.textContent = ouvert ? 'Fermer' : 'Menu';
    mobile.classList.toggle('est-ouvert', ouvert);
    mobile.inert = !ouvert;
    contenu.forEach((c) => (c.inert = ouvert));
    e.classList.toggle('est-ouvert', ouvert);
    document.documentElement.style.overflow = ouvert ? 'hidden' : '';
  };
  burger.addEventListener('click', () => menu(burger.getAttribute('aria-expanded') !== 'true'));
  matchMedia('(min-width: 1081px)').addEventListener('change', () => menu(false));
  addEventListener('pageshow', () => menu(false));
  addEventListener('keydown', (ev) => {
    if (ev.key !== 'Escape') return;
    if (estOuvert()) {
      volets(false);
      bouton.focus();
    } else if (mobile.classList.contains('est-ouvert')) {
      menu(false);
      burger.focus();
    }
  });
}
