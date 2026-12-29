<?php /** @var FA\Site\Vue $v */ ?>
<section class="simple">
  <h1>Mauvaise sortie.</h1>
  <p>Cette page n'existe pas, ou plus. Reprenons la route depuis l'accueil.</p>
  <?= $v->rendre('partials/bouton', ['libelle' => "Revenir à l'accueil", 'chemin' => '/']) ?>
</section>
