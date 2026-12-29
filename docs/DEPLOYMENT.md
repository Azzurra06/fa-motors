# Déploiement sur Hostinger

**Aucune mise en ligne n'a été faite.** Elle demande une validation explicite. Le lot 1 n'est pas destiné au public : pages en préparation, coordonnées absentes, indexation bloquée.

## Points vérifiés sur l'offre mutualisée (lecture seule)

- PHP 8.3 actif, versions 7.3 à 8.5 disponibles.
- `pdo_mysql`, `gd`, `imagick`, `intl`, `fileinfo`, `zip` et `opcache` actifs.

## Points de vigilance

| Constat | Conséquence |
| --- | --- |
| `exec`, `shell_exec`, `proc_open` et équivalents désactivés | Aucun outil externe depuis PHP. PDF avec une bibliothèque PHP pure |
| `symlink` désactivé dans PHP | Pas de bascule de version par lien depuis PHP. Envoi du dossier complet |
| `sodium` désactivé par défaut | L'activer dans hPanel, ou utiliser `openssl` |
| Fuseau UTC par défaut | Europe/Paris est fixé dans le code |
| Cookies de session peu stricts par défaut | Options imposées par le code au lot 3 |
| Pas de processus permanent | E-mails en file d'attente traités par tâche cron |
| Envoi d'e-mails | SMTP authentifié avec SPF, DKIM et DMARC, jamais `mail()` |
| Ressources partagées | Images préparées à l'avance, PHP sans calcul lourd |

## Préparer le paquet

```bash
pnpm build && pnpm test && pnpm package
```

`dist/hostinger` contient :

```
app/  templates/  content/  .env.example     au-dessus de la racine web
public_html/                                 racine web
```

## Procédure, une fois validée

1. Créer un sous-domaine de préproduction protégé par mot de passe.
2. Sauvegarder le contenu existant du dossier cible avant tout remplacement.
3. Déposer le contenu de `dist/hostinger` dans le dossier du domaine, `public_html` prenant la place de `public_html`.
4. Créer `.env` depuis `.env.example`, à côté de `app/`.
5. Vérifier : HTTPS, `/`, une URL inconnue (404), « Sur devis » à la place des prix, `.env` inaccessible.
6. Retour arrière : remettre la sauvegarde de l'étape 2.

Le `.htaccess` n'a pas pu être éprouvé en local (le serveur PHP intégré l'ignore) : à vérifier en préproduction.

## Coûts récurrents

Hébergement existant et nom de domaine. Toutes les bibliothèques sont gratuites. Stripe (lot 6) prélève une commission par paiement, sans abonnement.
