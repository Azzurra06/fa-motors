<?php /** @var FA\Site\Vue $v @var array $s @var array $prestations */
use FA\Site\Content\Tarif;
$m = $v->contenu->lire('mecanique');
$prod = $v->config->production();
$vente = $prestations['vente'];
// Tarif de départ de la vente : le plus bas des formules rattachées, ou « Sur devis ».
$lignes = array_column(array_merge(...array_column($v->contenu->lire('tarifs')['groupes'], 'lignes')), null, 'id');
$prix = array_filter(array_map(fn ($id) => Tarif::depuis($lignes[$id], $prod), $vente['tarifs']), fn ($t) => !$t->surDevis());
usort($prix, fn ($a, $b) => $a->centimes <=> $b->centimes); ?>
<section class="apres" data-apres aria-labelledby="apres-titre">
  <div class="apres-mecanique" data-ecran>
  <div class="apres-tete"><h2 class="titre-geant" id="apres-titre"><?= $v->t($s['titre']) ?></h2><p><?= $v->t($s['texte']) ?></p></div>
<?php if ($prestations['mecanique']['actif']): ?>
  <div class="mecanique" data-mecanique>
    <div class="mecanique-scene">
      <div class="mecanique-image est-devant" data-mecanique-image><?= $v->image($m['general']['media'], $m['general']['alt'], '(max-width: 900px) 100vw, 55vw') ?></div>
<?php foreach ($m['specialites'] as $x): ?>
      <div class="mecanique-image" data-mecanique-image><?= $v->image($x['media'], $x['alt'], '(max-width: 900px) 100vw, 55vw') ?></div>
<?php endforeach ?>
    </div>
    <div class="mecanique-texte">
      <h3><?= $v->t($m['titre']) ?></h3>
      <p class="mecanique-intro"><?= $v->t($m['texte']) ?></p>
      <div class="specialites">
<?php foreach ($m['specialites'] as $x): $id = $v->e($x['id']); ?>
        <div class="specialite" data-specialite>
          <h4><button type="button" id="specialite-<?= $id ?>" aria-expanded="false" aria-controls="detail-<?= $id ?>"><?= $v->t($x['nom']) ?><i aria-hidden="true"></i></button></h4>
          <div class="specialite-detail" id="detail-<?= $id ?>"><div><p><?= $v->t($x['texte']) ?></p></div></div>
        </div>
<?php endforeach ?>
      </div>
      <div class="mecanique-action">
        <?= $v->rendre('partials/bouton', $m['cta']) ?>
        <a class="lien-discret" href="<?= $v->url($m['autre']['chemin']) ?>"><?= $v->t($m['autre']['libelle']) ?></a>
      </div>
    </div>
  </div>
<?php endif ?>
  </div>
<?php if ($vente['actif']): ?>
  <article class="vente" data-ecran>
    <div class="vente-texte">
      <h3><?= $v->t($vente['accueil']['titre']) ?></h3>
      <p class="mecanique-intro"><?= $v->t($vente['accueil']['texte']) ?></p>
      <ul class="vente-points">
<?php foreach ($vente['accueil']['points'] as $point): ?>
        <li><?= $v->icone('coche') ?><?= $v->t($point) ?></li>
<?php endforeach ?>
      </ul>
      <div class="vente-action">
        <?= $v->rendre('partials/bouton', ['libelle' => $vente['cta'], 'chemin' => $vente['chemin']]) ?>
        <p class="vente-prix"><?php if ($prix): ?><span>À partir de</span><b><?= $v->t($prix[0]->euros()) ?></b><?php if ($lignes[$vente['tarifs'][0]]['demo']): ?><small>Tarif de démonstration</small><?php endif ?><?php else: ?><b>Sur devis</b><?php endif ?></p>
      </div>
    </div>
    <div class="vente-image" data-derive><?= $v->image($vente['media'], $vente['accueil']['alt'], '(max-width: 900px) 100vw, 60vw') ?></div>
  </article>
<?php endif ?>
</section>
