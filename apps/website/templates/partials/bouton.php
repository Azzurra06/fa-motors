<?php /** @var FA\Site\Vue $v @var string $libelle @var string $chemin */ $variante ??= 'plein'; ?>
<a class="bouton bouton-<?= $v->e($variante) ?>" href="<?= $v->url($chemin) ?>"><span class="bouton-texte" data-texte="<?= $v->t($libelle) ?>"><span><?= $v->t($libelle) ?></span></span><?= $v->icone('fleche') ?></a>
