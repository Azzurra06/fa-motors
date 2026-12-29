<?php /** @var FA\Site\Vue $v @var array $s */
$d = $v->media('hero-d'); $m = $v->media('hero-m');
$jeu = fn (string $n, array $x, string $ext) => implode(', ', array_map(fn ($l) => $v->url("media/scenes/{$n}-{$l}.{$ext}") . " {$l}w", $x['declinaisons']));
?>
<section class="hero" data-hero style="--masque-d: url(<?= $v->url('media/scenes/hero_d-masque.webp') ?>); --masque-m: url(<?= $v->url('media/scenes/hero_m-masque.webp') ?>)" aria-labelledby="hero-titre">
  <div class="hero-scene">
    <picture class="hero-pose">
<?php foreach (['avif', 'webp'] as $ext): ?>
      <source media="(max-aspect-ratio: 1/1)" type="image/<?= $ext ?>" srcset="<?= $jeu('hero-m', $m, $ext) ?>" sizes="100vw">
<?php endforeach ?>
      <source type="image/avif" srcset="<?= $jeu('hero-d', $d, 'avif') ?>" sizes="max(100vw, 178svh)">
      <img src="<?= $v->url('media/scenes/hero-d-1920.webp') ?>" width="<?= $d['largeur'] ?>" height="<?= $d['hauteur'] ?>" alt="Voiture bleu nuit éclairée par des tubes de studio" fetchpriority="high">
    </picture>
    <canvas class="hero-lumiere" data-relight="hero_d" data-relight-mobile="hero_m" aria-hidden="true"></canvas>
    <div class="hero-titre-plan">
      <h1 class="hero-titre" id="hero-titre"><?php foreach ($s['titre'] as $ligne): ?><span class="hero-ligne"><span><?= implode(' ', array_map(fn ($mot) => '<span class="mot">' . $v->t($mot) . '</span>', explode(' ', $ligne))) ?></span></span> <?php endforeach ?></h1>
    </div>
  </div>
  <div class="hero-bas">
    <p class="hero-texte"><?= $v->t($s['texte']) ?></p>
    <div class="hero-actions">
<?php foreach ($s['actions'] as $act): ?>
      <a class="plaque" href="<?= $v->url($act['chemin']) ?>"><span class="plaque-titre"><?= $v->t($act['libelle']) ?></span><span class="plaque-aide"><?= $v->t($act['aide']) ?></span><?= $v->icone('fleche') ?></a>
<?php endforeach ?>
    </div>
    <p class="hero-second"><?= $v->t($s['secondaire']['intro']) ?> <?php foreach ($s['secondaire']['liens'] as $l): ?><a href="<?= $v->url($l['chemin']) ?>"><?= $v->t($l['libelle']) ?></a> <?php endforeach ?></p>
  </div>
</section>
