<?php /** @var FA\Site\Vue $v @var array $page */ ?>
<section class="simple">
  <h1><?= $v->t($page['titre']) ?></h1>
  <p>Cette page sera développée au lot <?= (int) $page['lot'] ?>, après validation de la direction artistique.</p>
  <?= $v->rendre('partials/bouton', ['libelle' => "Revenir à l'accueil", 'chemin' => '/']) ?>
</section>
