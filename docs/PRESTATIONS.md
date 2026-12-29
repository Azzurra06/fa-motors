# Prestations

Périmètre en vigueur. Il remplace toute version antérieure.

| Rang | Prestation | URL |
| --- | --- | --- |
| Principale | Inspection avant achat | `/inspection-avant-achat` |
| Principale | Recherche de véhicule | `/recherche-vehicule` |
| Principale | Mécanique et entretien à domicile | `/mecanique-entretien-domicile` |
| Complémentaire | Accompagnement à la vente | `/accompagnement-vente` |

L'ordre, les noms et l'activation viennent de `content/prestations.json`. Menu, accès directs, pied de page et sections s'y conforment.

## Mécanique à domicile

Contenus dans `content/mecanique.json`. Quatre spécialités sont mises en avant : révision, freinage, optiques, multimédia. Une cinquième entrée, « Une autre intervention ? », laisse le client décrire son besoin. Foued étudie la demande avant de confirmer la faisabilité.

**À valider par Foued.** La liste détaillée des interventions est un exemple. Elle est réservée à la page dédiée (lot 2) et n'apparaît jamais sur l'accueil. Tant que `aValider` vaut `true`, elle ne doit pas être publiée. Passer la valeur à `false`, spécialité par spécialité, suffit à la publier.

« Apple CarPlay » et « Android Auto » désignent une compatibilité. Aucun logo de ces marques n'est utilisé.

### Interventions qui demandent un atelier

- Ne jamais présenter les autres réparations comme toujours possibles à domicile.
- Ne citer aucun établissement tiers, ni nom, ni logo, ni lien de partenariat.
- Ne permettre ni réservation ni paiement d'une intervention qui relève d'un autre établissement.
- Texte retenu : « Certaines interventions nécessitent du matériel spécifique ou un passage en atelier. Expliquez-moi votre besoin et je vous indiquerai la solution la plus adaptée. »

## Tarification

La mécanique est sur devis. Dans `content/tarifs.json`, chaque ligne de mécanique porte quatre composantes, vides pour l'instant :

| Composante | Clé |
| --- | --- |
| Main-d'œuvre | `main_oeuvre` |
| Pièces et fournitures | `pieces` |
| Équipements | `equipements` |
| Frais de déplacement | `deplacement` |

Pour afficher plus tard un tarif de départ : `mode` à `a_partir_de`, `montant` en centimes, `demo` à `false` une fois le prix validé. Au lot 3, ces champs deviennent modifiables dans le back-office. Au lot 4, le devis les détaille ligne par ligne.

## Demande de devis mécanique (spécification, lot 4)

Le formulaire n'est pas développé. Ses questions sont fixées dans `content/formulaires/devis-mecanique.json` : cinq catégories, des champs propres à chacune, puis les champs communs.

- `source` : reprend la liste des interventions de la spécialité.
- `si` : la question n'apparaît que si la réponse indiquée a été donnée.
- La catégorie « Autre intervention » ne promet rien : elle annonce une étude préalable.
- Immatriculation et photos restent facultatives. Les fichiers seront stockés hors de la racine web.
- Le bouton « Demander un devis » pourra transmettre la spécialité affichée (`/devis?categorie=freinage`).
