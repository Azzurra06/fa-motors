# Médias

## À fournir

| Priorité | Sujet | Emplacement | Format minimum | Composition et intention |
| --- | --- | --- | --- | --- |
| 1 | Portrait de Foued | Accueil « Foued », À propos | 2000 x 2500, vertical 4:5 | Mi-corps, près d'une voiture, lumière latérale, fond sombre. Regard caméra, sans pose forcée |
| 1 | Foued pendant une inspection | Accueil, page Inspection | 2400 x 1600, horizontal 3:2 | Lampe en main, visage de profil, zone éclairée nette. Espace vide à gauche pour le titre |
| 2 | Mains et outils | Mécanique | 2400 x 1600, horizontal | Gros plan, plaquettes et disque, outil en main |
| 2 | Véhicule de Foued ou matériel | Zone, Contact | 2400 x 1350, horizontal 16:9 | Arrivée chez un client, fin de journée |
| 2 | Pose d'un écran multimédia | Mécanique | 2400 x 1600, 3:2 | Tableau de bord, écran allumé sur la navigation |
| 2 | Vidange chez un client | Mécanique | 2400 x 1600, 3:2 | Mains, entonnoir ou filtre. Bidon sans marque visible |
| 3 | Remise des clés | Recherche | 2000 x 1500, 4:3 | Avec l'accord écrit de la personne |

Partout : plaques masquées, accord écrit des personnes et propriétaires, fichiers originaux non retouchés.

## Utilisés aujourd'hui

| Média | Origine | Licence |
| --- | --- | --- |
| Voiture de l'ouverture (IMG 9300), du diptyque (IMG 9298) et de la conclusion (IMG 9288) | Alexander-93, Wikimedia Commons ([9300](https://commons.wikimedia.org/wiki/File:Peugeot_e-2008_Facelift_Autofr%C3%BChling_Ulm_IMG_9300.jpg), [9298](https://commons.wikimedia.org/wiki/File:Peugeot_e-2008_Facelift_Autofr%C3%BChling_Ulm_IMG_9298.jpg), [9288](https://commons.wikimedia.org/wiki/File:Peugeot_e-2008_Facelift_Autofr%C3%BChling_Ulm_IMG_9288.jpg)), modifiées | CC BY-SA 4.0 : **attribution obligatoire** sur `/credits`, images modifiées sous la même licence |
| Voiture 3D, gros plans carrosserie, échappement et roue | Modélisée pour le projet (`scripts/render/vehicule.py`) | Propriété du projet, hors droits du constructeur (voir [VEHICULE.md](VEHICULE.md)) |
| Planche de bord, écran et valise de diagnostic | Modélisés pour le projet (`scripts/render/scenes.py`) | Propriété du projet |
| Voiture sous housse | Tissu simulé pour le projet (`scripts/render/housse.py`) | Propriété du projet |
| Voiture de la vente | Harvey Bold, « 2024 Volkswagen Golf R-Line TSI, Grey, Front », [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2024_Volkswagen_Golf_R-Line_TSI_-_1498cc_1.5_(150PS)_Petrol_-_Grey_-_03-2025,_Front.jpg), modifiée. Logo du constructeur visible | CC0 |
| Bâtiment, téléphone et main de la vente | Images de synthèse (`scripts/render/parvis.py`) | Propriété du projet |
| Photos d'ambiance | Unsplash, identifiants dans `content/photos.json` | Licence Unsplash |
| Communes et contours | geo.api.gouv.fr | Licence Ouverte 2.0 |
| Icônes | Lucide | ISC |
| Polices | Barlow, Manrope, IBM Plex | OFL |

Plaques et enseignes lisibles floutées, étiquette du bidon d'huile retirée. Les écrans dessinés n'imitent aucune interface de marque. Des marques automobiles restent reconnaissables sur certaines photos : elles seront remplacées par de vraies photos de Foued.

## Régénérer

Voiture photographiée et housse : marche à suivre dans [VEHICULE.md](VEHICULE.md).

Image de la vente : `scripts/render/parvis.py` rend le décor, puis le téléphone (`TELEPHONE=ecran.png`). `scripts/media/compacte.py` détoure, étalonne et assemble.

`scripts/render/` (Blender) produit les scènes. `ecran.py` et `ecrans_bord.py` dessinent les écrans, passés par `FA_ECRAN` et `FA_ECRANS`. Ensuite, `scripts/media/` prépare photos, scènes, modèle et données géographiques.
