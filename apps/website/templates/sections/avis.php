<?php /** @var FA\Site\Vue $v */ $avis = $v->contenu->lire('avis')['avis']; if (!$avis) { return; } // Aucun avis réel : section absente. ?>
<section class="avis" data-ecran aria-labelledby="avis-titre">
  <h2 id="avis-titre">Ils ont fait appel à moi.</h2>
  <ul>
<?php foreach ($avis as $x): ?>
    <li><blockquote><?= $v->t($x['texte']) ?></blockquote><p><b><?= $v->t($x['auteur']) ?></b> <span><?= (int) $x['note'] ?>/5 sur Google</span></p></li>
<?php endforeach ?>
  </ul>
</section>
