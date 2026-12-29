<?php /** @var FA\Site\Vue $v @var array $s */ ?>
<section class="final" data-ecran data-final aria-labelledby="final-titre">
  <?= $v->image('final', '', '100vw', 'final-pose') ?>
  <canvas data-relight="final" aria-hidden="true"></canvas>
  <div class="final-texte">
    <h2 class="titre-geant" id="final-titre"><?= implode('<br>', array_map($v->t(...), $s['titre'])) ?></h2>
    <p><?= str_replace('Contactez-moi', '<span class="insecable">Contactez-moi</span>', $v->t($s['texte'])) ?></p>
    <?= $v->rendre('partials/contact-actions') ?>
  </div>
</section>
