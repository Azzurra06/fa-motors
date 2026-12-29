<?php /** @var FA\Site\Vue $v @var array $s */ ?>
<section class="reperes" aria-label="Pourquoi me faire confiance" data-reperes>
  <div class="reperes-regle" aria-hidden="true"><i data-aiguille></i></div>
  <ul>
<?php foreach ($s as $r): ?>
    <li><b><?= $v->t($r['valeur']) ?></b><span><?= $v->t($r['texte']) ?></span></li>
<?php endforeach ?>
  </ul>
</section>
