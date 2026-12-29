# Tests et mesures

```bash
pnpm build && pnpm test
```

La suite lance deux serveurs PHP (démo et production) et Chromium.

## Résultat : 36 tests sur 36

- Codes HTTP, redirections, liens internes, contenu présent dans le HTML initial.
- Production : aucun montant fictif, aucune mention provisoire, aucun avis inventé.
- Périmètre : trois prestations principales, une complémentaire, aucune trace de l'ancienne, URL retirée en 404.
- Mécanique : accordéon à ouverture unique au clic et au clavier, photographie synchronisée, hauteur stable, aucune liste d'interventions sur l'accueil, tarifs sur devis.
- Diptyque : textes immobiles au survol. Parcours : navigation fine, trait aligné sur l'onglet actif.
- Définition du formulaire de devis mécanique complète et cohérente.
- Aucun débordement horizontal en 1920, 1280, 768, 390 et 320 px.
- Menu au clavier, menu mobile, récit, onglets, recherche de commune, exploration 3D.
- Lecture sans JavaScript et avec mouvement réduit.
- axe, WCAG 2.1 AA : aucune violation automatique, bureau et mobile.

## Lighthouse (local, Chromium sans carte graphique)

| | Objectif | Bureau | Mobile, WebGL actif | Mobile, sans WebGL |
| --- | --- | --- | --- | --- |
| Performance | > 90 | 98 à 100 | **70** | 99 |
| Accessibilité | > 95 | 100 | 100 | non remesurée |
| Bonnes pratiques | > 95 | 100 | 100 | 100 |
| SEO | > 95 | **66** | **66** | **66** |
| LCP | < 2,5 s | 0,4 à 0,6 s | 2,4 s | 1,9 s |
| CLS | < 0,1 | 0 | 0 | 0 |
| Blocage (TBT) | | 60 à 120 ms | **1 210 à 1 390 ms** | 60 ms |

Sur bureau, la machine de mesure a déclenché le repli sur image fixe : ce score ne mesure pas l'animation.

### Écarts

- **Performance mobile, 70.** La machine de mesure calcule le WebGL sur le processeur, ralenti quatre fois par Lighthouse. Sans WebGL le score est de 99, ce qui désigne l'animation de lumière comme seule cause. Le résultat sur un vrai téléphone reste **à mesurer**.
- **SEO, 66.** Seul audit en échec : l'indexation est bloquée volontairement (`noindex`). À lever à la mise en ligne.
- **INP** ne se mesure que sur des visites réelles.

## Reste à vérifier à la main

- Fluidité sur de vrais appareils : iPhone, Android de milieu de gamme, Mac.
- Safari et Firefox : seul Chromium a été testé.
- Lecteur d'écran : VoiceOver au minimum.
- `.htaccess` sur Hostinger.
- **Garde-fou du rééclairage.** Il surveille maintenant la fluidité en continu. Sous 24 images par seconde de façon durable, l'image fixe reprend la main. Avant cette correction, le score bureau variait de 69 à 97 sur la machine de mesure.
