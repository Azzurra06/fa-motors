<?php
/** @var FA\Site\Vue $v */
$ent = $v->contenu->lire('entreprise');
$nav = $v->contenu->lire('navigation');
$prestations = array_filter($v->contenu->lire('prestations')['prestations'], fn ($p) => $p['actif']);
?>
<footer class="pied">
  <div class="pied-grille">
    <p class="pied-signature"><?= $v->t($ent['signature']) ?></p>
    <nav aria-label="Prestations">
      <ul>
<?php foreach ($prestations as $p): ?>
        <li><a href="<?= $v->url($p['chemin']) ?>"><?= $v->t($p['nom']) ?></a></li>
<?php endforeach ?>
      </ul>
    </nav>
    <nav aria-label="Le site">
      <ul>
<?php foreach ($nav['principale'] as $lien): if (!isset($lien['menu'])): ?>
        <li><a href="<?= $v->url($lien['chemin']) ?>"><?= $v->t($lien['libelle']) ?></a></li>
<?php endif; endforeach ?>
      </ul>
    </nav>
    <div class="pied-identite">
      <p><?= $v->t($ent['fondateur']) ?><br><?= $v->t($ent['metier']) ?><br><?= $v->t($ent['zone']) ?></p>
<?php if ($ent['telephone']): ?><p><a href="tel:<?= $v->e(preg_replace('/\s+/', '', $ent['telephone'])) ?>"><?= $v->e($ent['telephone']) ?></a></p><?php endif ?>
<?php if ($ent['email']): ?><p><a href="mailto:<?= $v->e($ent['email']) ?>"><?= $v->e($ent['email']) ?></a></p><?php endif ?>
    </div>
  </div>
  <div class="pied-nom" aria-hidden="true" data-lampe-nom><span><?= $v->e($ent['nom']) ?></span><span class="pied-nom-lumiere"><?= $v->e($ent['nom']) ?></span></div>
  <div class="pied-bas">
    <p>© <?= date('Y') ?> <?= $v->e($ent['nom']) ?></p>
    <ul>
<?php foreach ($nav['legale'] as $lien): ?>
      <li><a href="<?= $v->url($lien['chemin']) ?>"><?= $v->t($lien['libelle']) ?></a></li>
<?php endforeach ?>
    </ul>
  </div>
</footer>
