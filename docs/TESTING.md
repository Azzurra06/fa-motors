# Tests et mesures

```bash
pnpm build && pnpm test
```

La suite lance deux serveurs PHP (démo et production) et Chromium.

## Résultat du lot 1 : 21 tests sur 21

- Codes HTTP, redirections, liens internes, contenu présent dans le HTML initial.
- Production : aucun montant fictif, aucune mention provisoire, aucun faux avant/après, aucun avis inventé.
- Aucun débordement horizontal en 1920, 1280, 768, 390 et 320 px.
- Menu au clavier, menu mobile, récit, onglets, comparateur, recherche de commune, exploration 3D.
- Lecture sans JavaScript et avec mouvement réduit.
- axe, WCAG 2.1 AA : aucune violation automatique, bureau et mobile.

## Lighthouse (local, Chromium sans carte graphique)

| | Objectif | Bureau | Mobile, WebGL actif | Mobile, sans WebGL |
| --- | --- | --- | --- | --- |
| Performance | > 90 | 100 | **69** | 99 |
| Accessibilité | > 95 | 100 | 100 | non remesurée |
| Bonnes pratiques | > 95 | 100 | 100 | 100 |
| SEO | > 95 | **66** | **66** | **66** |
| LCP | < 2,5 s | 0,3 s | 1,9 s | 1,9 s |
| CLS | < 0,1 | 0 | 0 | 0 |
| Blocage (TBT) | | 60 ms | **3 510 ms** | 50 ms |

Sur bureau, la machine de mesure a déclenché le repli sur image fixe : ce score ne mesure pas l'animation.

### Écarts

- **Performance mobile, 69.** La machine de mesure calcule le WebGL sur le processeur, ralenti quatre fois par Lighthouse. Sans WebGL le score est de 99, ce qui désigne l'animation de lumière comme seule cause. Le résultat sur un vrai téléphone reste **à mesurer**.
- **SEO, 66.** Seul audit en échec : l'indexation est bloquée volontairement (`noindex`). À lever à la mise en ligne.
- **INP** ne se mesure que sur des visites réelles.

## Reste à vérifier à la main

- Fluidité sur de vrais appareils : iPhone, Android de milieu de gamme, Mac.
- Safari et Firefox : seul Chromium a été testé.
- Lecteur d'écran : VoiceOver au minimum.
- `.htaccess` sur Hostinger.
