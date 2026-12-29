<?php /** @var FA\Site\Vue $v @var array $s @var array $prestations */ ?>
<section class="duo" data-ecran aria-label="Mes deux prestations principales">
<?php foreach ($s as $d): $p = $prestations[$d['prestation']]; ?>
  <article class="duo-volet">
    <div class="duo-image">
      <div class="duo-plan">
        <?= $v->image($p['media'], $d['alt'], '(max-width: 900px) 1px, 60vw', 'duo-large') ?>
        <?= $v->image($p['media'] . '-m', $d['alt'], '(max-width: 900px) 100vw, 1px', 'duo-haute') ?>
        <?= $v->image($p['media'] . '-eclat', '', '(max-width: 900px) 1px, 60vw', 'duo-eclat') ?>
      </div>
    </div>
    <div class="duo-texte">
      <p class="duo-intitule"><?= $v->t($d['intitule']) ?></p>
      <h2><?= $v->t($d['titre']) ?></h2>
      <p class="duo-resume"><?= $v->t($d['texte']) ?></p>
      <?= $v->rendre('partials/bouton', ['libelle' => $p['cta'], 'chemin' => $p['chemin']]) ?>
    </div>
  </article>
<?php endforeach ?>
</section>
