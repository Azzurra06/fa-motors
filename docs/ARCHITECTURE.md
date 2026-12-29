# Architecture

## Vue d'ensemble

```
Navigateur
  │  HTML complet (PHP), puis CSS et JS compilés
  ▼
Hostinger mutualisé (LiteSpeed, PHP 8.3)
  ├── site public     PHP + gabarits            lot 1, développé
  ├── /api            Slim 4 + PDO              lot 3
  ├── /admin          React compilé en statique lot 3
  └── MySQL           migrations Phinx          lot 3
```

Node ne sert qu'à compiler, sur le poste de développement. Aucun processus Node ne tourne en production.

## Technologies

| Besoin | Choix | Pourquoi |
| --- | --- | --- |
| Pages publiques | PHP 8.3, gabarits natifs | Contenu dans le HTML initial et modifiable sans recompiler, sur l'hébergement déjà payé |
| Compilation | Vite 8, TypeScript strict | Rapide, sorties statiques avec manifeste |
| Styles | Tailwind 4 (jetons `@theme`) et CSS dédié | Jetons partagés entre site et back-office |
| Animations | GSAP, ScrollTrigger, SplitText | Défilement natif conservé, gratuit |
| 3D | three.js sans surcouche, chargé à l'approche | Aucun coût pour qui ne descend pas jusque-là |
| Lumière de l'ouverture | WebGL natif, environ 4 ko | Pas de moteur 3D pour le premier écran |
| Carte | SVG tracé depuis les données officielles | Aucun serveur de tuiles, aucun traceur, aucun abonnement |
| Configurateur, réservation, back-office | React (lots 3 à 6) | Écrans à états nombreux. Inutile sur la vitrine |
| API | Slim 4, PDO, Phinx, Symfony Mailer | Légers et compatibles avec le mutualisé |
| Paiement | Stripe Checkout, PHP | Lot 6, sur validation explicite seulement |

Astro a été évalué puis écarté : voir [DECISIONS.md](DECISIONS.md).

## Dépôt

```
apps/website/
  app/          noyau PHP : routes, configuration, vue, accès aux contenus
  templates/    gabarits (une section = un fichier)
  src/          TypeScript, CSS, scènes
  public/       racine web : index.php, .htaccess, médias, build/
apps/admin/     lot 3
apps/api/       lot 3
packages/ui/    jetons de design et logos SVG, partagés
content/        contenus et données de démonstration
scripts/        serveur local, paquet, chaîne de production des médias
tests/          recette automatisée
docs/
```

## Contenus

Les gabarits ne connaissent que l'interface `ContentRepository`. Aujourd'hui `JsonContentRepository` lit `content/`. Au lot 3, une implémentation MySQL la remplace sans toucher aux pages. Les fichiers JSON serviront de données initiales.

Garde anti-publication : `Tarif::depuis()` retire tout montant marqué `demo: true` quand `APP_ENV=production`, et `production` est la valeur par défaut. Oublier la configuration masque donc les prix, jamais l'inverse. Un test le vérifie. La même règle s'appliquera côté serveur au paiement.

Même principe pour les interventions de mécanique : une liste marquée `aValider` n'est pas publiée. Périmètre et règles : [PRESTATIONS.md](PRESTATIONS.md).

## Arborescence du site

| URL | Page | Lot |
| --- | --- | --- |
| `/` | Accueil | 1 |
| `/credits` | Crédits des médias et données | 1 |
| `/inspection-avant-achat` | Inspection avant achat | 2 |
| `/recherche-vehicule` | Recherche de véhicule | 2 |
| `/mecanique-entretien-domicile` | Mécanique et entretien à domicile | 2 |
| `/accompagnement-vente` | Accompagnement à la vente | 2 |
| `/tarifs`, `/a-propos`, `/contact` | | 2 |
| `/conseils`, `/conseils/{article}` | | 2 |
| `/zone-intervention/{ville}` | Seulement si le contenu local est réellement utile | 2 |
| `/mentions-legales`, `/confidentialite`, `/conditions-generales-de-vente` | | 2 |
| `/devis`, `/simulateur` | | 4 |
| `/reservation`, `/reservation/{jeton}` | | 5 et 6 |
| `/admin` | Back-office, non indexé | 3 |

## Modèle de données prévu (lot 3)

Montants en centimes, dates en UTC, affichage en Europe/Paris.

- `users`, `login_attempts`, `password_resets`, `audit_log`
- `settings` (coordonnées, horaires, mode démo), `media`
- `services` (rang principal ou complémentaire), `specialities`, `interventions` (avec `is_validated`), `prices` (avec `is_demo`), `price_components` (main-d'œuvre, pièces, équipements, déplacement), `travel_tiers`
- `pages`, `articles`, `faqs`, `reviews` (source et preuve obligatoires), `works` (avant/après réels)
- `customers`, `vehicles`, `quote_requests` (catégorie et réponses propres à la catégorie), `quote_files`, `quotes`, `quote_lines`
- `availability_rules`, `availability_exceptions`, `appointments` (créneau unique, verrouillage transactionnel)
- `payments`, `stripe_events` (idempotence), `mail_queue`

## Sécurité

Seul `public_html` est servi : code, contenus et `.env` restent au-dessus. Prévu au lot 3 : `password_hash`, sessions `HttpOnly`, `Secure` et `SameSite`, jetons CSRF, limitation des tentatives, requêtes préparées. Les documents des clients seront stockés hors racine web et délivrés par un contrôleur authentifié. Aucun traceur ni service tiers au lot 1, donc aucun bandeau de consentement.
