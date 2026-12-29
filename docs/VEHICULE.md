# Véhicule principal

Peugeot 2008 de deuxième génération restylée, finition GT, repeinte en bleu profond.

| Emplacement | Nature |
| --- | --- |
| Ouverture, diptyque « déjà trouvée », conclusion | Vraies photographies, repeintes et rééclairées en studio |
| Exploration 3D, gros plans carrosserie, échappement et roue | Modèle 3D réalisé pour le projet |

## Photographies

Auteur : Alexander-93, Wikimedia Commons, licence CC BY-SA 4.0. Usage commercial autorisé, à deux conditions : citer l'auteur (page `/credits`) et laisser les images modifiées sous la même licence. Ce ne sont pas des images « sans obligation ».

Plaques, lion, nom du modèle, enseigne du vendeur et vignettes sont retirés.

## Modèle 3D

`scripts/render/vehicule.py` construit la voiture entière : caisse lissée, vitrages, optiques, calandre, roues, habitacle simplifié. Les proportions et les contours ont été relevés sur des photographies dont la position de prise de vue a été retrouvée par calcul. Aucun logo, aucune inscription.

L'ouverture change légèrement l'angle de la photo d'origine : l'image est reprojetée sur le modèle 3D.

Limites connues : habitacle simplifié, dessous de caisse absent, motif de calandre approché. Le modèle est fait pour les cadrages du site, pas pour un très gros plan.

## Droits du constructeur

Le modèle 3D et les photos sont utilisables, mais la marque et le dessin de la voiture appartiennent au constructeur. Ne jamais remettre le lion ni le nom, ne jamais laisser croire à un lien commercial. Un avis juridique reste recommandé avant la mise en ligne si cette voiture devient la signature du site. La solution la plus sûre à terme : photographier de vraies voitures suivies par Foued, avec l'accord des propriétaires.

## Régénérer

```bash
python3 scripts/render/vehicule.py voiture.glb
```

```bash
pnpm model voiture.glb
```

Puis, avec `FA_CAR_GLB=voiture.glb` :

1. Rendre les scènes `photo_hero_d`, `photo_hero_m`, `photo_duo`, `photo_duo_m`, `photo_final` avec `scripts/render/studio.py`, chacune dans un dossier `p_<nom>`.
2. Télécharger les trois photos en 1920 px (`avant.jpg` = 9300, `droite.jpg` = 9298, `arriere.jpg` = 9288) et les détourer (`*-a.png`, modèle ISNet, licence Apache 2.0).
3. Calculer la housse avec `scripts/render/housse.py housse.npz .029 64`, puis rendre `photo_housse` et `photo_housse_m` avec `--covered housse.npz`.
4. Composer avec `scripts/media/photo2008.py`, puis encoder avec `scripts/media/scenes.py`.
5. Refaire l'image de repli de l'exploration avec `scripts/media/explorateur.mjs`.

Les points de contrôle et les caméras de l'exploration sont dans `apps/website/src/scenes/voiture.ts`.
