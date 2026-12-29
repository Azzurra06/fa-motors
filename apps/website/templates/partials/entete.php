<?php
/** @var FA\Site\Vue $v @var string $chemin */
$nav = $v->contenu->lire('navigation');
$ent = $v->contenu->lire('entreprise');
$prestations = array_filter($v->contenu->lire('prestations')['prestations'], fn ($p) => $p['actif']);
?>
<header class="entete" data-entete>
  <a class="marque" href="<?= $v->url('/') ?>" aria-label="<?= $v->e($ent['nom']) ?>, accueil"><?= $v->monogramme() ?><span aria-hidden="true"><?= $v->e($ent['nomLong']) ?></span></a>
  <nav class="nav" aria-label="Navigation principale">
    <ul>
<?php foreach ($nav['principale'] as $lien): ?>
<?php if (($lien['menu'] ?? null) === 'prestations'): ?>
      <li class="nav-deroulant">
        <button type="button" class="nav-lien" aria-expanded="false" aria-controls="menu-prestations" data-menu><?= $v->t($lien['libelle']) ?><?= $v->icone('bas') ?></button>
        <div class="volet" id="menu-prestations" data-volet>
          <ul>
<?php foreach ($prestations as $i => $p): ?>
            <li><a href="<?= $v->url($p['chemin']) ?>" data-apercu="<?= $i ?>"><b><?= $v->t($p['nom']) ?></b><span><?= $v->t($p['resume']) ?></span></a></li>
<?php endforeach ?>
          </ul>
          <div class="volet-images" aria-hidden="true">
<?php foreach ($prestations as $i => $p): ?>
            <?= $v->image($p['media'], '', '420px', $i === 0 ? 'est-actif' : '') ?>
<?php endforeach ?>
          </div>
        </div>
      </li>
<?php else: ?>
      <li><a class="nav-lien" href="<?= $v->url($lien['chemin']) ?>"<?= $chemin === $lien['chemin'] ? ' aria-current="page"' : '' ?>><?= $v->t($lien['libelle']) ?></a></li>
<?php endif ?>
<?php endforeach ?>
    </ul>
  </nav>
  <a class="entete-action" href="<?= $v->url($nav['action']['chemin']) ?>"><span><?= $v->t($nav['action']['libelle']) ?></span></a>
  <button type="button" class="burger" aria-expanded="false" aria-controls="menu-mobile" data-burger><span class="burger-texte">Menu</span><i aria-hidden="true"></i></button>
  <div class="progression" aria-hidden="true" data-progression><i></i></div>
</header>
<div class="mobile" id="menu-mobile" data-mobile inert>
  <nav aria-label="Navigation mobile">
    <ul class="mobile-principal">
<?php foreach ($prestations as $p): ?>
      <li><a href="<?= $v->url($p['chemin']) ?>"><span><?= $v->t($p['nom']) ?></span></a></li>
<?php endforeach ?>
    </ul>
    <ul class="mobile-second">
<?php foreach ($nav['principale'] as $lien): if (!isset($lien['menu'])): ?>
      <li><a href="<?= $v->url($lien['chemin']) ?>"><?= $v->t($lien['libelle']) ?></a></li>
<?php endif; endforeach ?>
    </ul>
  </nav>
  <?= $v->rendre('partials/bouton', $nav['action']) ?>
</div>
