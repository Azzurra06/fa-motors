import type { Voiture } from '../scenes/voiture';
import { $, $$, observer, onglets } from './outils';

const capable = (): boolean => {
  const n = navigator as Navigator & { deviceMemory?: number; connection?: { saveData?: boolean } };
  return !n.connection?.saveData && (n.deviceMemory ?? 8) > 2 && !!document.createElement('canvas').getContext('webgl2');
};

export function initExploration(): void {
  const s = $('[data-exploration]');
  if (!s) return;
  const liste = $('[role="tablist"]', s)!;
  const fiches = $$('[data-fiche]', s);
  const ids = $$('[data-point]', liste).map((b) => b.dataset.point!);
  const rang = $('[data-fiche-rang]', s)!;
  const retour = $<HTMLButtonElement>('[data-vue-ensemble]', s)!;
  let voiture: Voiture | null = null;
  let courant = -1;

  const choisir = (i: number): void => {
    courant = i;
    marquer(i);
    fiches.forEach((f, k) => (f.hidden = k !== i));
    if (i >= 0) rang.textContent = String(i + 1);
    s.classList.toggle('a-une-fiche', i >= 0);
    voiture?.choisir(i < 0 ? null : ids[i]!);
  };
  const marquer = onglets(liste, choisir);
  retour.addEventListener('click', () => {
    choisir(-1);
    $('[role="tab"]', liste)!.focus({ preventScroll: true });
  });
  $$('[data-pas]', s).forEach((b) => b.addEventListener('click', () => choisir((courant + Number(b.dataset.pas) + ids.length) % ids.length)));
  $$('[data-repere]', s).forEach((b, i) => b.addEventListener('click', () => choisir(i)));

  const statique = (): void => {
    $('[data-exploration-aide]', s)!.textContent = 'Choisissez un point de contrôle.';
  };
  if (!capable()) return statique();
  let lance = false;
  observer(
    s,
    (proche) => {
      if (!proche || lance) return;
      lance = true;
      import('../scenes/voiture')
        .then((m) => m.creerVoiture($<HTMLCanvasElement>('[data-canvas]', s)!, $('[data-reperes-3d]', s)!, $('[data-rotation]', s)!, ids))
        .then((v) => {
          voiture = v;
          v.choisir(courant < 0 ? null : ids[courant]!);
          s.classList.add('est-3d');
        })
        .catch(statique);
    },
    '700px 0px',
  );
}
