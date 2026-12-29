# Véhicule principal

Souhait : Peugeot 2008 de deuxième génération restylée (2023 et après), GT, bleu profond, dans l'ouverture, le diptyque, l'exploration 3D et la conclusion.

État : **non remplacé**. Aucun modèle libre n'est à la fois de la bonne génération, assez précis et clair sur ses droits. La voiture actuelle reste en place et aucune fonction 3D n'est modifiée.

## Modèles étudiés

| Source | Génération | Droits affichés | Verdict |
| --- | --- | --- | --- |
| Sketchfab, « Peugeot 2008 (2024) », Teegrane | Restylée | CC BY-SA | Généré par IA depuis des photos : arêtes irrégulières, calandre fondue, signature à trois griffes absente. Inutilisable de près |
| Sketchfab, autres 2008 gratuites | 2020 | CC BY pour certaines | Mauvaise génération. Deux proviennent de jeux vidéo : droits non fiables |
| RenderHub, « E-2008 2024 », 80 $ affichés | Restylée | Usage éditorial seulement | Interdit sur un site commercial |
| 3DModels.org, e-2008 GT 2025, environ 81 $ | Restylée | « Royalty Free » annoncé, page non vérifiée | Candidat, licence et aperçus à confirmer avec le vendeur |
| CGTrader, e-2008 2024, environ 69 $ | Restylée | « Royalty Free » annoncé, page non vérifiée | Candidat, disponibilité et licence à confirmer |
| hum2d, e-2008 GT 2024, 759 000 polygones | Restylée | « Royalty Free » annoncé, prix non affiché | Candidat pour les rendus, à alléger pour le web |

Prix relevés en décembre 2026, à vérifier avant toute décision. Aucun achat sans accord explicite.

## Avant de choisir

- Une licence de modèle 3D ne donne aucun droit sur la marque ni sur le dessin de la voiture. Obtenir du vendeur une confirmation écrite d'usage commercial en ligne, y compris pour un modèle téléchargé par le navigateur.
- Retirer lion et inscriptions. Ne jamais laisser croire à un lien avec le constructeur. Un avis juridique est recommandé si la voiture devient la signature du site.
- Autre voie : photographier une vraie 2008, avec l'accord du propriétaire et une cession de droits du photographe, pour l'ouverture, le diptyque et la conclusion. L'exploration 3D garde alors la voiture actuelle.

## Fichier attendu

GLB, FBX ou BLEND. Carrosserie, vitrages, roues, pneus, optiques et feux séparés. Intérieur au moins simplifié. Matériaux PBR. Échelle réelle.

## Remplacement

1. Associer les matériaux du fichier dans `load_car` (`scripts/render/studio.py`), puis définir `FA_CAR_GLB`.
2. Relancer les scènes de `scripts/render/scenes.py` : ouverture (bureau et mobile), diptyque (quatre cadrages), détails, fond de l'exploration, conclusion.
3. Composer les médias avec `scripts/media/scenes.py`, alléger le modèle avec `pnpm model`.
4. Replacer les points de contrôle et les caméras dans `apps/website/src/scenes/voiture.ts`.
5. Mettre à jour les crédits, puis lancer `pnpm test`.
