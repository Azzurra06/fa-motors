<?php /** @var FA\Site\Vue $v @var array $s @var array $prestations */
$actives = array_filter($prestations, fn ($p) => $p['actif']);
$vente = $actives['vente'] ?? null; ?>
<nav class="services" aria-label="Accès direct aux prestations">
  <ul class="services-piste">
<?php foreach ($actives as $id => $p): if ($id === 'vente') { continue; } ?>
    <li><a class="service" href="<?= $v->url($p['chemin']) ?>"><?= $v->picto($id) ?><span class="service-texte"><b><?= $v->t($p['nom']) ?></b><span><?= $v->t($p['accroche']) ?></span></span><?= $v->icone('fleche') ?></a></li>
<?php endforeach ?>
  </ul>
<?php if ($vente): ?>
  <p class="services-plus"><?= $v->t($s['complement']) ?> <a href="<?= $v->url($vente['chemin']) ?>"><?= $v->t($vente['nom']) ?><?= $v->icone('fleche') ?></a></p>
<?php endif ?>
</nav>
