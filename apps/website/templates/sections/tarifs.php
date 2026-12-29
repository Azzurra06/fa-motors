<?php /** @var FA\Site\Vue $v @var array $s */
use FA\Site\Content\Tarif;
$groupes = $v->contenu->lire('tarifs')['groupes'];
$prod = $v->config->production();
$demo = false; ?>
<section class="tarifs" data-ecran data-tarifs aria-labelledby="tarifs-titre">
  <div class="tarifs-tete">
    <h2 id="tarifs-titre"><?= $v->t($s['titre']) ?></h2>
    <p><?= $v->t($s['texte']) ?></p>
    <div class="compteur" aria-hidden="true" data-compteur>
      <p class="compteur-nom" data-compteur-nom></p>
      <div class="compteur-valeur"><span class="compteur-prefixe" data-compteur-prefixe></span><span class="compteur-chiffres" data-compteur-chiffres></span></div>
      <p class="compteur-aide" data-compteur-aide></p>
    </div>
  </div>
  <div class="tarifs-listes">
<?php foreach ($groupes as $g): ?>
    <div class="tarifs-groupe">
      <h3><?= $v->t($g['nom']) ?></h3>
      <ul>
<?php foreach ($g['lignes'] as $l): $t = Tarif::depuis($l, $prod); $demo = $demo || (!$t->surDevis() && $l['demo']); ?>
        <li data-ligne data-centimes="<?= $t->centimes ?>" data-prefixe="<?= $v->t($t->prefixe()) ?>"><span class="ligne-nom"><?= $v->t($l['nom']) ?></span><span class="ligne-aide"><?= $v->t($l['aide']) ?></span><span class="ligne-prix"><?php if ($t->prefixe()): ?><small><?= $v->t($t->prefixe()) ?></small> <?php endif ?><?= $v->t($t->euros()) ?></span></li>
<?php endforeach ?>
      </ul>
    </div>
<?php endforeach ?>
    <div class="tarifs-pied">
      <?= $v->rendre('partials/bouton', ['libelle' => 'Estimer mon prix', 'chemin' => '/simulateur']) ?>
<?php if ($demo): ?>
      <p class="precision">Tarifs de démonstration, à valider avant la mise en ligne.</p>
<?php endif ?>
    </div>
  </div>
</section>
