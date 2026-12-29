<?php /** @var FA\Site\Vue $v @var array $s */ ?>
<section class="parcours" data-ecran data-parcours aria-labelledby="parcours-titre">
  <div class="parcours-cadre">
  <div class="parcours-tete">
    <h2 id="parcours-titre"><?= $v->t($s['titre']) ?></h2>
  </div>
    <div class="parcours-nav" role="tablist" data-parcours-nav aria-label="Choisir une prestation">
<?php foreach ($s['variantes'] as $i => $va): ?>
      <button type="button" role="tab" id="onglet-<?= $v->e($va['id']) ?>" aria-controls="parcours-<?= $v->e($va['id']) ?>" aria-selected="<?= $i ? 'false' : 'true' ?>" tabindex="<?= $i ? -1 : 0 ?>"><?= $v->icone($va['id']) ?><span><?= $v->t($va['nom']) ?></span></button>
<?php endforeach ?>
    </div>
  <div class="parcours-corps">
    <div class="tambour" aria-hidden="true"><span>0</span><span class="tambour-rouleau"><span data-tambour><i>1</i><i>2</i><i>3</i><i>4</i></span></span></div>
    <div class="parcours-listes">
<?php foreach ($s['variantes'] as $i => $va): ?>
      <div role="tabpanel" id="parcours-<?= $v->e($va['id']) ?>" aria-labelledby="onglet-<?= $v->e($va['id']) ?>"<?= $i ? ' hidden' : '' ?>><ol>
<?php foreach ($va['etapes'] as $k => [$titre, $texte]): ?>
        <li data-etape="<?= $k ?>"><span class="etape-num" aria-hidden="true">0<?= $k + 1 ?></span><h3><?= $v->t($titre) ?></h3><p><?= $v->t($texte) ?></p></li>
<?php endforeach ?>
      </ol></div>
<?php endforeach ?>
    </div>
  </div>
  </div>
</section>
