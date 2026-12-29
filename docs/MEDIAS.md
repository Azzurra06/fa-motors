# Médias

## À fournir

| Priorité | Sujet | Emplacement | Format minimum | Composition et intention |
| --- | --- | --- | --- | --- |
| 1 | Portrait de Foued | Accueil « Foued », À propos | 2000 x 2500, vertical 4:5 | Mi-corps, près d'une voiture, lumière latérale, fond sombre. Regard caméra, sans pose forcée |
| 1 | Foued pendant une inspection | Accueil, page Inspection | 2400 x 1600, horizontal 3:2 | Lampe en main, visage de profil, zone éclairée nette. Espace vide à gauche pour le titre |
| 1 | Avant/après réels | Comparateur | 2 x 1600 x 1000, horizontal 16:10 | Même cadrage, trépied, même lumière. Phare rénové, écran installé |
| 2 | Mains et outils | Mécanique | 2400 x 1600, horizontal | Gros plan, plaquettes et disque, outil en main |
| 2 | Véhicule de Foued ou matériel | Zone, Contact | 2400 x 1350, horizontal 16:9 | Arrivée chez un client, fin de journée |
| 2 | Pose d'un écran multimédia | Mécanique | 2 x 1600 x 1000, 16:10 | Tableau de bord avant et après, même cadrage, écran sur la navigation |
| 2 | Vidange chez un client | Mécanique | 2400 x 1600, 3:2 | Mains, entonnoir ou filtre. Bidon sans marque visible |
| 3 | Remise des clés | Recherche | 2000 x 1500, 4:3 | Avec l'accord écrit de la personne |

Partout : plaques masquées, accord écrit des personnes et propriétaires, fichiers originaux non retouchés.

## Utilisés aujourd'hui

| Média | Origine | Licence |
| --- | --- | --- |
| Voiture 3D et scènes de l'ouverture | « Car Concept », Eric Chadwick et DGG, modifiée | CC BY 4.0, **attribution obligatoire** sur `/credits` |
| Phare, planche de bord, écran et valise de diagnostic | Modélisés pour le projet (`scripts/render/scenes.py`) | Propriété du projet |
| Voiture bâchée | Poly Haven | CC0 |
| Photos d'ambiance | Unsplash, identifiants dans `content/photos.json` | Licence Unsplash |
| Communes et contours | geo.api.gouv.fr | Licence Ouverte 2.0 |
| Icônes | Lucide | ISC |
| Polices | Barlow, Manrope, IBM Plex | OFL |

Plaques, enseignes et marques d'huile lisibles floutées. Les écrans dessinés n'imitent aucune interface de marque. Des marques automobiles restent reconnaissables sur certaines photos : elles seront remplacées par de vraies photos de Foued.

## Régénérer

`scripts/render/` (Blender) produit les scènes. `ecran.py` et `ecrans_bord.py` dessinent les écrans, passés par `FA_ECRAN` et `FA_ECRANS`. Ensuite, `scripts/media/` prépare photos, scènes, modèle et données géographiques.
