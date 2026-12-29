<?php /** @var FA\Site\Vue $v @var array $s @var array $prestations */
$liste = array_values(array_filter($prestations, fn ($p) => $p['rang'] === 'complementaire' && $p['actif']));
$alts = ['mecanique' => 'Mécanicien penché sur un moteur', 'nettoyage' => "Lavage à la main d'une carrosserie", 'vente' => 'Petite citadine garée de profil']; ?>
<section class="apres" data-apres aria-labelledby="apres-titre">
  <div class="apres-tete"><h2 class="titre-geant" id="apres-titre"><?= $v->t($s['titre']) ?></h2><p><?= $v->t($s['texte']) ?></p></div>
<?php foreach ($liste as $i => $p): ?>
  <article class="planche planche-<?= $i + 1 ?>">
    <div class="planche-image" data-devoile><?= $v->image($p['media'], $alts[$p['id']] ?? '', '(max-width: 900px) 100vw, 60vw') ?></div>
    <div class="planche-texte">
      <h3><?= $v->t($p['nom']) ?></h3>
      <p><?= $v->t($p['resume']) ?></p>
      <p class="precision"><?= $v->t($p['detail']) ?></p>
      <?= $v->rendre('partials/bouton', ['libelle' => $p['cta'], 'chemin' => $p['chemin'], 'variante' => 'ligne']) ?>
    </div>
  </article>
<?php endforeach ?>
</section>
