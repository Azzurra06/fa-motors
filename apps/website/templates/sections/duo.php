<?php /** @var FA\Site\Vue $v @var array $s @var array $prestations */ ?>
<section class="duo" aria-label="Mes deux prestations principales">
<?php foreach ($s as $d): $p = $prestations[$d['prestation']]; ?>
  <article class="duo-volet">
    <?= $v->image($p['media'], $d['prestation'] === 'inspection' ? 'Voiture révélée sous les lumières du studio' : 'Voiture encore cachée sous une housse', '(max-width: 900px) 100vw, 60vw', 'duo-image') ?>
    <div class="duo-texte">
      <h2><?= $v->t($d['titre']) ?></h2>
      <p><?= $v->t($d['texte']) ?></p>
      <?= $v->rendre('partials/bouton', ['libelle' => $p['cta'], 'chemin' => $p['chemin']]) ?>
    </div>
  </article>
<?php endforeach ?>
</section>
