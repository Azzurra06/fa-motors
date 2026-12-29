<?php /** @var FA\Site\Vue $v @var array $s @var array $prestations */ ?>
<section class="duo" aria-label="Mes deux prestations principales">
<?php foreach ($s as $i => $d): $p = $prestations[$d['prestation']]; ?>
  <article class="duo-volet">
    <?= $v->image($p['media'], $d['prestation'] === 'inspection' ? 'Voiture révélée sous les lumières du studio' : 'Voiture encore cachée sous une housse', '(max-width: 900px) 100vw, 60vw', 'duo-image') ?>
    <div class="duo-texte">
      <p class="duo-intitule"><b>0<?= $i + 1 ?></b> <span aria-hidden="true">/</span> <?= $v->t($d['intitule']) ?></p>
      <h2><?= $v->t($d['titre']) ?></h2>
      <p class="duo-resume"><?= $v->t($d['texte']) ?></p>
      <?= $v->rendre('partials/bouton', ['libelle' => $p['cta'], 'chemin' => $p['chemin']]) ?>
    </div>
  </article>
<?php endforeach ?>
</section>
