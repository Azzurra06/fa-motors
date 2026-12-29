<?php
/** @var FA\Site\Vue $v @var array $seo @var string $chemin @var string $corps @var bool $accueil */
$ent = $v->contenu->lire('entreprise');
$titre = $seo['titre'] . ' | ' . $ent['nom'];
$base = $ent['url'] ? rtrim($ent['url'], '/') : null;
?>
<!doctype html>
<html lang="fr" data-base="<?= $v->url('') ?>">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title><?= $v->t($titre) ?></title>
<?php if ($seo['description']): ?><meta name="description" content="<?= $v->t($seo['description']) ?>">
<?php endif ?>
<?php if (!$v->config->production() || !$accueil): ?><meta name="robots" content="noindex">
<?php endif ?>
<meta name="theme-color" content="#08090c">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="<?= $v->e($ent['nom']) ?>">
<meta property="og:title" content="<?= $v->t($titre) ?>">
<?php if ($base): ?><link rel="canonical" href="<?= $v->e($base . $chemin) ?>">
<meta property="og:url" content="<?= $v->e($base . $chemin) ?>">
<meta property="og:image" content="<?= $v->e($base . '/media/scenes/hero-d-1920.webp') ?>">
<?php endif ?>
<link rel="icon" href="<?= $v->url('favicon.svg') ?>" type="image/svg+xml">
<script>document.documentElement.classList.add('js')</script>
<?= $v->ressources() ?>
<?php if ($accueil && $base): ?>
<script type="application/ld+json"><?= json_encode([
    '@context' => 'https://schema.org',
    '@type' => 'ProfessionalService',
    'name' => $ent['nom'],
    'url' => $base,
    'founder' => ['@type' => 'Person', 'name' => $ent['fondateur']],
    'areaServed' => [
        ['@type' => 'AdministrativeArea', 'name' => 'Hérault'],
        ['@type' => 'AdministrativeArea', 'name' => 'Gard'],
    ],
], JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_THROW_ON_ERROR) ?></script>
<?php endif ?>
</head>
<body<?= $accueil ? ' class="page-accueil"' : ' class="page-simple"' ?>>
<a class="evitement" href="#contenu">Aller au contenu</a>
<?= $v->rendre('partials/entete', ['chemin' => $chemin]) ?>
<main id="contenu" tabindex="-1"><?= $corps ?></main>
<?= $v->rendre('partials/pied') ?>
<div class="annonce-etat" role="status" aria-live="polite" data-toast></div>
</body>
</html>
