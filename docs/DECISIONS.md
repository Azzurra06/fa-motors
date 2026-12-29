# Décisions

**1. PHP rend les pages publiques, pas Astro.** Astro est excellent pour un contenu connu à la compilation. Ici Foued doit changer un tarif ou un article sans recompiler, et l'hébergement n'a pas de serveur Node durable. Il aurait fallu charger ces contenus en JavaScript (moins bon en SEO) ou relancer une compilation à chaque modification. PHP les écrit directement dans la page.

**2. Pas de React sur la vitrine.** La page d'accueil est surtout du contenu et des scènes graphiques. React est réservé aux écrans à états nombreux (configurateur, réservation, back-office).

**3. Lumière calculée en direct sur des images photoréalistes.** Une voiture 3D temps réel dans l'ouverture aurait été lourde et moins belle. Chaque lampe est calculée séparément sous Blender, puis mélangée par un petit shader. Le poids est celui de quelques images.

**4. La 3D temps réel est limitée à l'exploration.** Elle est chargée à l'approche de la section, avec image fixe de repli.

**5. Repli automatique.** Si l'appareil n'atteint pas environ 22 images par seconde au démarrage, l'image fixe remplace la lumière animée.

**6. Mode démo par exclusion.** Sans configuration, le site se comporte comme en production : aucun prix fictif.

**7. Pas de carte Leaflet.** Une carte SVG des deux départements et 691 communes suffit. Elle évite tuiles, clé d'API et appels tiers.

**8. Le site reste non indexé** (`noindex` et `robots.txt`) jusqu'à la validation des contenus réels.

**9. Vocabulaire.** « Expert en automobile » est un titre réglementé : il n'est jamais employé. Une inspection donne des observations, pas une garantie ni un contrôle technique.

**10. Le récit ne détourne pas le défilement.** La scène reste fixe pendant environ deux écrans. La position choisit l'état affiché, un premier cran de molette ouvre le premier contrôle, et la jauge avance à chaque geste. Aucun aimantage : la molette et le pavé tactile gardent leur inertie.

**11. Les sections ne font plus 100 % de la hauteur par principe.** Elles sont bornées en `clamp()`, avec un plafond sur les grands écrans.

**12. Trois prestations principales, une complémentaire.** Le périmètre est décrit dans [PRESTATIONS.md](PRESTATIONS.md). Les interventions de mécanique suivent la même règle que les tarifs : non validé, donc non publié.

**13. Pas de comparaison avant/après.** Sans travaux réels à montrer, la section n'apportait qu'une image de synthèse. Elle est retirée avec ses ressources. Elle pourra revenir avec de vraies photos.

**14. Une vraie voiture photographiée, une 3D faite maison.** Aucun modèle libre de Peugeot 2008 restylée n'était au niveau. L'ouverture, le diptyque et la conclusion partent de photographies libres, et l'exploration utilise un modèle construit pour le projet. Ce modèle sert aussi à calculer la lumière posée sur les photos, ce qui conserve l'éclairage animé. Droits et limites : [VEHICULE.md](VEHICULE.md).

**15. Mécanique en accordéon.** Quatre lignes, une seule ouverte, une photographie qui suit. Les listes détaillées sont réservées à la page dédiée.
