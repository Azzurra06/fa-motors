# Tests et mesures

```bash
pnpm build && pnpm test
```

La suite lance deux serveurs PHP (démo et production) et Chromium.

## Résultat : 45 tests sur 45

- Codes HTTP, redirections, liens internes, contenu présent dans le HTML initial.
- Production : aucun montant fictif, aucune mention provisoire, aucun avis inventé.
- Périmètre : trois prestations principales, une complémentaire, aucune trace de l'ancienne, URL retirée en 404.
- Mécanique : accordéon à ouverture unique au clic et au clavier, tout fermé à l'arrivée, second clic pour refermer, photographie synchronisée, hauteur stable, aucune liste d'interventions sur l'accueil, tarifs sur devis.
- Diptyque : textes immobiles au survol. Parcours : navigation fine, trait aligné sur l'onglet actif.
- Définition du formulaire de devis mécanique complète et cohérente.
- Aucun débordement horizontal en 1920, 1280, 768, 390 et 320 px.
- Scènes : un geste de pavé tactile simulé avec son inertie mène à un seul arrêt, de l'ouverture au pied de page et retour. Clavier, champ de saisie, réponse ouverte, téléphone et mouvement réduit.
- Compositions : 12 formats, de 375 x 812 à 2560 x 1440. Sur ordinateur, chaque scène fait exactement la hauteur de la fenêtre et aucun texte n'est rogné.
- Menu au clavier, menu mobile, récit, onglets, recherche de commune, exploration 3D.
- Lecture sans JavaScript et avec mouvement réduit.
- axe, WCAG 2.1 AA : aucune violation automatique, bureau et mobile.

## Lighthouse (local, Chromium sans carte graphique)

| | Objectif | Bureau | Mobile, WebGL actif | Mobile, sans WebGL (mesuré en 0.5.0) |
| --- | --- | --- | --- | --- |
| Performance | > 90 | 100 | **65** | 99 |
| Accessibilité | > 95 | 100 | 100 | 100 |
| Bonnes pratiques | > 95 | 100 | 100 | 100 |
| SEO | > 95 | **66** | **66** | **66** |
| LCP | < 2,5 s | 0,5 s | **2,9 s** | 2,1 s (0.5.0) |
| CLS | < 0,1 | 0 | 0 | 0 |
| Blocage (TBT) | | 50 ms | **3 010 ms** | 40 ms |

Sur bureau, la machine de mesure a déclenché le repli sur image fixe : ce score ne mesure pas l'animation.

### Écarts

- **Performance mobile, 65.** La machine de mesure calcule le WebGL sur le processeur, ralenti quatre fois par Lighthouse. Sans WebGL le score est de 99, ce qui désigne l'animation de lumière comme seule cause. Le résultat sur un vrai téléphone reste **à mesurer**.
- **SEO, 66.** Seul audit en échec : l'indexation est bloquée volontairement (`noindex`). À lever à la mise en ligne.
- **INP** ne se mesure que sur des visites réelles.

## Reste à vérifier à la main

- **Défilement par scènes au pavé tactile d'un Mac et à la souris.** L'inertie est simulée dans les tests, pas mesurée sur un vrai appareil.
- Fluidité sur de vrais appareils : iPhone, Android de milieu de gamme, Mac.
- Safari et Firefox : seul Chromium a été testé.
- Lecteur d'écran : VoiceOver au minimum.
- `.htaccess` sur Hostinger.
- **Garde-fou du rééclairage.** Il surveille maintenant la fluidité en continu. Sous 24 images par seconde de façon durable, l'image fixe reprend la main. Avant cette correction, le score bureau variait de 69 à 97 sur la machine de mesure.
