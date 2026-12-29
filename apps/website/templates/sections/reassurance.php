<?php /** @var FA\Site\Vue $v @var array $s Bandeau intégré au bas de l'ouverture. */ ?>
<ul class="reperes" aria-label="Pourquoi me faire confiance">
<?php foreach ($s as $r): ?>
  <li><b><?= $v->t($r['valeur']) ?></b><span><?= $v->t($r['texte']) ?></span></li>
<?php endforeach ?>
</ul>
