# Direction artistique

## Idée : « Sous la lumière »

Une annonce montre ce qui brille. La lampe d'inspection montre le reste. La lumière est donc le fil conducteur : tubes d'atelier qui s'allument à l'arrivée et suivent la souris, zones révélées dans le récit, phares qui répondent dans la conclusion.

## Une seule pente

Le F et l'A du monogramme partagent le même toit. Cette pente (0,36, soit 19,8 degrés, `--pente`) sert à tous les biais : boutons, volets, planches. Aucun autre angle. La plaque biseautée est réservée aux appels à l'action : onglets, filtres et navigation utilisent un intitulé et un trait fin.

## Couleurs

| Jeton | Valeur | Usage |
| --- | --- | --- |
| `carbone` | #08090C | Fond principal |
| `nuit` | #091426 | Sections calmes |
| `marine` | #102447 | Grands aplats |
| `polaire` | #F7F9FC | Texte, boutons principaux |
| `alu` | #A1A8B5 | Texte secondaire, filets |
| `accent` | #397BFF | Rare : barre du F, soulignements, points de contrôle |

## Typographies (auto-hébergées)

Barlow Condensed 600 pour les titres, Manrope pour le texte, IBM Plex Mono pour les mesures uniquement. Tailles fluides dans `packages/ui/tokens.css`.

## Mouvement

- Défilement natif, jamais détourné.
- `--ease-volet` pour les ouvertures, `--ease-sortie` pour les apparitions.
- `prefers-reduced-motion` : textes et images affichés d'emblée, lumière fixe.
- Sans JavaScript, tout le contenu reste lisible.

## Boutons et pictogrammes

- `bouton-plein` : action principale. `bouton-contour` : action secondaire, même plaque biseautée mais tracée. `bouton-fort` : une seule par écran.
- Pictogrammes des prestations dans `Vue::picto()` : une même silhouette de voiture, un geste différent en accent.

## Règles

Pas de grilles de trois cartes, d'effet verre, de néon, de dégradé décoratif, de pastille ni de coin très arrondi. Deux sections voisines n'ont jamais la même composition.

Textes : première personne et vouvoiement, phrases courtes, tiret simple, pas d'emoji, aucune promesse invérifiable.

## Logo

`packages/ui/brand/` : horizontal, compact et monogramme, en version claire, sombre et monochrome, plus le favicon. `scripts/brand/logos.py` les régénère.
