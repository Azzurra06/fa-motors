<?php /** @var FA\Site\Vue $v @var array $s @var array $prestations */
use FA\Site\Content\Tarif;
$lignes = array_column(array_merge(...array_column($v->contenu->lire('tarifs')['groupes'], 'lignes')), null, 'id');
$demo = false;
$liste = array_values(array_filter($prestations, fn ($p) => $p['rang'] === 'complementaire' && $p['actif']));
$alts = ['mecanique' => 'Mécanicien penché sur un moteur', 'nettoyage' => "Lavage à la main d'une carrosserie", 'vente' => 'Petite citadine garée de profil']; ?>
<section class="apres" data-apres aria-labelledby="apres-titre">
  <div class="apres-tete"><h2 class="titre-geant" id="apres-titre"><?= $v->t($s['titre']) ?></h2><p><?= $v->t($s['texte']) ?></p></div>
<?php foreach ($liste as $i => $p):
    // Tarif de départ : le plus bas des formules rattachées, ou « Sur devis ».
    $prix = array_map(fn ($id) => Tarif::depuis($lignes[$id], $v->config->production()), $p['tarifs']);
    $prix = array_filter($prix, fn ($t) => !$t->surDevis());
    usort($prix, fn ($a, $b) => $a->centimes <=> $b->centimes);
    $demo = $demo || ($prix && array_filter($p['tarifs'], fn ($id) => $lignes[$id]['demo'])); ?>
  <article class="planche planche-<?= $i + 1 ?>">
    <div class="planche-image" data-devoile><?= $v->image($p['media'], $alts[$p['id']] ?? '', '(max-width: 900px) 100vw, 60vw') ?></div>
    <div class="planche-texte">
      <h3><?= $v->t($p['titre']) ?></h3>
      <p><?= $v->t($p['resume']) ?></p>
      <p class="precision"><?= $v->t($p['detail']) ?></p>
      <div class="planche-action">
        <?= $v->rendre('partials/bouton', ['libelle' => $p['cta'], 'chemin' => $p['chemin']]) ?>
        <p class="planche-prix"><?php if ($prix): ?><span>À partir de</span> <b><?= $v->t($prix[0]->euros()) ?></b><?php else: ?><b>Sur devis</b><?php endif ?></p>
      </div>
    </div>
  </article>
<?php endforeach ?>
<?php if ($demo): ?>
  <p class="precision apres-note">Tarifs de démonstration, à valider avant la mise en ligne.</p>
<?php endif ?>
</section>
