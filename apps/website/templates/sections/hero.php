<?php /** @var FA\Site\Vue $v @var array $s */
$d = $v->media('hero-d'); $m = $v->media('hero-m');
$jeu = fn (string $n, array $x, string $ext) => implode(', ', array_map(fn ($l) => $v->url("media/scenes/{$n}-{$l}.{$ext}") . " {$l}w", $x['declinaisons']));
?>
<section class="hero" data-ecran data-hero style="--masque-d: url(<?= $v->url('media/scenes/hero_d-masque.webp') ?>); --masque-m: url(<?= $v->url('media/scenes/hero_m-masque.webp') ?>)" aria-labelledby="hero-titre">
  <div class="hero-scene">
    <picture class="hero-pose">
<?php foreach (['avif', 'webp'] as $ext): ?>
      <source media="(max-aspect-ratio: 1/1)" type="image/<?= $ext ?>" srcset="<?= $jeu('hero-m', $m, $ext) ?>" sizes="max(100vw, 56svh)">
<?php endforeach ?>
      <source type="image/avif" srcset="<?= $jeu('hero-d', $d, 'avif') ?>" sizes="116vw">
      <img src="<?= $v->url('media/scenes/hero-d-1400.webp') ?>" width="<?= $d['largeur'] ?>" height="<?= $d['hauteur'] ?>" alt="SUV bleu nuit vu de trois quarts dans un studio sombre, feux allumés" fetchpriority="high">
    </picture>
    <canvas class="hero-lumiere" data-relight="hero_d" data-relight-mobile="hero_m" aria-hidden="true"></canvas>
    <div class="hero-titre-plan">
      <h1 class="hero-titre" id="hero-titre"><?php foreach ($s['titre'] as $ligne): ?><span class="hero-ligne"><span><?= implode(' ', array_map(fn ($mot) => '<span class="mot">' . $v->t($mot) . '</span>', explode(' ', $ligne))) ?></span></span> <?php endforeach ?></h1>
    </div>
  </div>
  <div class="hero-bas">
    <p class="hero-texte"><?= $v->t($s['texte']) ?></p>
    <ul class="hero-actions" aria-label="Mes prestations">
<?php foreach ($s['actions'] as $act): ?>
      <li><?= $v->rendre('partials/bouton', $act) ?></li>
<?php endforeach ?>
<?php foreach ($s['secondaires'] as $act): ?>
      <li><a class="hero-lien" href="<?= $v->url($act['chemin']) ?>"><?= $v->icone($act['picto']) ?><span><?= $v->t($act['libelle']) ?></span><?= $v->icone('fleche') ?></a></li>
<?php endforeach ?>
    </ul>
  </div>
  <?= $v->rendre('sections/reassurance', ['s' => $reperes]) ?>
</section>
