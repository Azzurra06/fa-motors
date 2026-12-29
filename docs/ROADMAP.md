# Feuille de route

| Lot | Contenu | État |
| --- | --- | --- |
| 0 | Analyse, architecture, arborescence | Fait, à valider |
| 1 | Direction artistique et page d'accueil | Validée dans son ensemble. Itération 2 et nouveau périmètre **à valider** |
| 2 | Pages prestations, tarifs, à propos, conseils, contact, pages légales, SEO local | |
| 3 | Base de données, API, back-office, éditeur de contenus | |
| 4 | Demande de devis, simulateur, envoi de fichiers, e-mails | |
| 5 | Agenda, disponibilités, réservation | |
| 6 | Paiement Stripe en mode test, puis réel sur validation | |
| 7 | Recette, sécurité, performances, mise en ligne sur validation | |

## Détail du lot 1

1. Monogramme, logos, jetons, polices
2. Socle PHP, Vite, contenus centralisés, garde du mode démo
3. Production des images : rendus Blender par lampe, photos étalonnées, modèle 3D allégé
4. En-tête, menu prestations, menu mobile
5. Sections : ouverture, accès aux prestations, réassurance, récit de l'annonce, deux situations, exploration 3D, parcours, mécanique à domicile et vente, tarifs, Foued, zone, conseils, questions, conclusion
6. Accessibilité, mouvement réduit, repli sans WebGL ni JavaScript
7. Tests, mesures, paquet, documentation

## À valider avant le lot 2

- [ ] Direction artistique, logo, rythme de la page
- [ ] Ton des textes
- [ ] Voiture de démonstration (photos libres et modèle 3D) : avis sur les droits du constructeur, voir [VEHICULE.md](VEHICULE.md)
- [ ] Informations de Foued : téléphone, WhatsApp, e-mail, intitulé exact du BTS, formulation du parcours chez Peugeot, langues parlées
- [ ] Liste des interventions de mécanique (`content/mecanique.json`), spécialité par spécialité
- [ ] Lecture à la valise : proposée seule, ou seulement pendant une inspection
- [ ] Tarifs réels, point de départ, paliers et frais de déplacement
- [ ] Nom définitif, domaine, statut juridique, SIRET, assurance professionnelle, médiateur de la consommation
- [ ] Médias : voir [MEDIAS.md](MEDIAS.md)
