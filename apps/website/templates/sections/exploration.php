<?php /** @var FA\Site\Vue $v @var array $s */ ?>
<section class="exploration" data-ecran data-exploration aria-labelledby="exploration-titre">
  <div class="exploration-tete">
    <h2 id="exploration-titre"><?= $v->t($s['titre']) ?></h2>
    <p data-exploration-aide><?= $v->t($s['texte']) ?></p>
  </div>
  <div class="exploration-scene" data-scene>
    <?= $v->image('explorateur', 'Voiture bleu nuit vue de trois quarts avant', '100vw', 'exploration-pose') ?>
    <canvas aria-hidden="true" data-canvas></canvas>
    <div class="rotation" aria-hidden="true" data-rotation><span class="rotation-piste"><i></i></span><b>360°</b><span>Faites tourner la voiture</span></div>
    <div class="reperes-3d" aria-hidden="true" data-reperes-3d>
<?php foreach ($s['points'] as $i => $p): ?>
      <button type="button" tabindex="-1" data-repere="<?= $i ?>"><i></i><span><?= $v->t($p['nom']) ?></span></button>
<?php endforeach ?>
    </div>
  </div>
  <div class="exploration-commandes">
    <div class="exploration-liste" role="tablist" aria-label="Points de contrôle">
<?php foreach ($s['points'] as $i => $p): ?>
      <button type="button" role="tab" id="point-<?= $v->e($p['id']) ?>" aria-controls="fiche-<?= $v->e($p['id']) ?>" aria-selected="false" tabindex="<?= $i === 0 ? 0 : -1 ?>" data-point="<?= $v->e($p['id']) ?>"><?= $v->t($p['nom']) ?></button>
<?php endforeach ?>
    </div>
  </div>
  <div class="fiches" data-fiches>
    <div class="fiches-tete">
      <button type="button" class="exploration-vue" data-vue-ensemble><?= $v->icone('gauche') ?>Vue d'ensemble</button>
    </div>
<?php foreach ($s['points'] as $p): ?>
    <div class="fiche" role="tabpanel" id="fiche-<?= $v->e($p['id']) ?>" aria-labelledby="point-<?= $v->e($p['id']) ?>" tabindex="0" data-fiche hidden>
      <figure class="fiche-figure"><?= $v->image($p['media'], '', '460px', 'fiche-image') ?><figcaption><?= $v->t($p['legende']) ?></figcaption></figure>
      <h3><?= $v->t($p['nom']) ?></h3>
      <p><?= $v->t($p['texte']) ?></p>
      <h4>Signes à surveiller</h4>
      <ul><?php foreach ($p['signes'] as $signe): ?><li><?= $v->t($signe) ?></li><?php endforeach ?></ul>
    </div>
<?php endforeach ?>
    <div class="fiches-pied">
      <button type="button" data-pas="-1" aria-label="Point de contrôle précédent"><?= $v->icone('gauche') ?><span>Précédent</span></button>
      <p aria-live="polite"><b data-fiche-rang>1</b> / <?= count($s['points']) ?></p>
      <button type="button" data-pas="1" aria-label="Point de contrôle suivant"><span>Suivant</span><?= $v->icone('droite') ?></button>
    </div>
  </div>
</section>
