<?php /** @var FA\Site\Vue $v @var array $s */ $prod = $v->config->production(); ?>
<section class="foued" data-ecran aria-labelledby="foued-titre">
  <figure class="foued-portrait"><div data-devoile><?= $v->image($s['portrait']['media'], $s['portrait']['provisoire'] ? 'Mains de mécanicien tenant une clé' : 'Portrait de Foued Addou', '(max-width: 900px) 100vw, 45vw') ?></div><?php if ($s['portrait']['provisoire'] && !$prod): ?><figcaption><?= $v->t($s['portrait']['mention']) ?></figcaption><?php endif ?></figure>
  <div class="foued-texte">
    <h2 class="titre-geant" id="foued-titre"><?= $v->t($s['titre']) ?></h2>
<?php foreach ($s['paragraphes'] as $i => $p): ?>
    <p<?= $i ? '' : ' class="chapeau"' ?>><?= $v->t($p) ?></p>
<?php endforeach ?>
    <ol class="route">
<?php foreach ($s['parcours'] as $e): ?>
      <li><b><?= $v->t($e['titre']) ?></b><?php if (!($prod && ($e['aConfirmer'] ?? false))): ?><span><?= $v->t($e['texte']) ?></span><?php endif ?></li>
<?php endforeach ?>
    </ol>
    <?= $v->rendre('partials/bouton', ['libelle' => 'Faire connaissance', 'chemin' => '/a-propos', 'variante' => 'ligne']) ?>
  </div>
</section>
