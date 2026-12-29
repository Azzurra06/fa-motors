# FA Motors

Site vitrine et futur back-office de Foued Addou, conseiller et mécanicien automobile indépendant dans l'Hérault et le Gard. « FA Motors » est un nom provisoire, modifiable dans `content/entreprise.json`.

État : **lot 1** (page d'accueil et direction artistique), en attente de validation. Rien n'est en ligne.

## Voir le site en local

Prérequis : Node 22 ou plus, pnpm 10, PHP 8.3 ou plus. Sur macOS :

```bash
brew install php node pnpm
```

Puis, à la racine du dépôt :

```bash
pnpm install
```

```bash
pnpm start
```

Le site s'ouvre sur <http://localhost:8080>. Pour travailler avec rechargement à chaud : `pnpm dev` (même adresse).

## Commandes

| Commande | Rôle |
| --- | --- |
| `pnpm start` | Compile puis sert le site en mode démo |
| `pnpm dev` | PHP et Vite avec rechargement à chaud |
| `pnpm build` | Compile les styles et scripts dans `apps/website/public/build` |
| `pnpm test` | Recette automatisée (après `pnpm build`) |
| `pnpm typecheck`, `pnpm lint` | TypeScript strict, ESLint et Prettier |
| `pnpm package` | Prépare `dist/hostinger`, sans rien envoyer |
| `pnpm preview` | Exporte une copie statique de démonstration dans `dist/apercu` |

## Modifier un contenu

Tous les textes, tarifs et listes sont dans `content/*.json`. Aucune recompilation : on enregistre, on recharge la page. Le back-office du lot 3 éditera ces mêmes données en base.

## Ce qui est fictif, ce qui ne l'est pas

| Élément | État |
| --- | --- |
| Tarifs | **Fictifs** (`demo: true`), signalés à l'écran. En production ils deviennent « Sur devis » |
| Zone d'intervention | Communes réelles (données officielles). Point de départ et paliers **fictifs** |
| Voiture 3D, scènes | Images de synthèse, signalées. Véhicule provisoire, voir [VEHICULE.md](docs/VEHICULE.md) |
| Photos | Photos d'ambiance sous licence libre. Elles ne montrent ni Foued ni ses réalisations |
| Avis | Aucun. La section reste masquée tant que `content/avis.json` est vide |
| Téléphone, WhatsApp, e-mail | **À renseigner**. Les boutons concernés l'expliquent au lieu de simuler un envoi |
| Interventions de mécanique | Exemples **à valider par Foued**. Leur liste n'est pas affichée sur l'accueil |
| Devis, simulateur, réservation, paiement | Non développés. Les liens mènent à une page « en préparation » |

## Documentation

[Prestations](docs/PRESTATIONS.md) · [Architecture](docs/ARCHITECTURE.md) · [Direction artistique](docs/DESIGN_SYSTEM.md) · [Feuille de route](docs/ROADMAP.md) · [Décisions](docs/DECISIONS.md) · [Déploiement](docs/DEPLOYMENT.md) · [Tests](docs/TESTING.md) · [Médias à fournir](docs/MEDIAS.md) · [Journal](CHANGELOG.md)
