<?php /** @var FA\Site\Vue $v @var array $s */
$liste = array_values(array_filter($s['realisations'], fn ($r) => !($v->config->production() && $r['demo'])));
if (!$liste) { return; } ?>
<section class="comparateur" data-comparateur aria-labelledby="comparateur-titre">
  <div class="comparateur-scenes">
<?php foreach ($liste as $i => $r): ?>
    <div class="comparaison" data-comparaison<?= $i ? ' hidden' : '' ?>>
      <?= $v->image($r['apres'], $r['nom'] . ' après nettoyage', '100vw') ?>
      <div class="comparaison-avant"><?= $v->image($r['avant'], $r['nom'] . ' avant nettoyage', '100vw') ?></div>
      <div class="comparaison-ligne" aria-hidden="true"><i><?= $v->icone('curseur') ?></i></div>
      <span class="etiquette etiquette-avant" aria-hidden="true">Avant</span><span class="etiquette etiquette-apres" aria-hidden="true">Après</span>
      <input type="range" min="0" max="100" value="50" step="1" aria-label="Comparer avant et après : <?= $v->t($r['nom']) ?>">
    </div>
<?php endforeach ?>
  </div>
  <div class="comparateur-texte">
    <h2 id="comparateur-titre"><?= $v->t($s['titre']) ?></h2>
    <p><?= $v->t($s['texte']) ?></p>
    <div class="onglets" role="group" aria-label="Choisir une réalisation">
<?php foreach ($liste as $i => $r): ?>
      <button type="button" aria-pressed="<?= $i ? 'false' : 'true' ?>" data-choix="<?= $i ?>"><?= $v->t($r['nom']) ?></button>
<?php endforeach ?>
    </div>
    <p class="precision"><?= $v->t($s['mention']) ?></p>
  </div>
</section>
