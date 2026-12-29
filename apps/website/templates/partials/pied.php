<?php
/** @var FA\Site\Vue $v */
$ent = $v->contenu->lire('entreprise');
$nav = $v->contenu->lire('navigation');
$prestations = array_filter($v->contenu->lire('prestations')['prestations'], fn ($p) => $p['actif']);
$prod = $v->config->production();
$contacts = [
    ['Téléphone', 'telephone', $ent['telephone'], $ent['telephone'] ? 'tel:' . preg_replace('/\s+/', '', $ent['telephone']) : null],
    ['E-mail', 'email', $ent['email'], $ent['email'] ? 'mailto:' . $ent['email'] : null],
    ['WhatsApp', 'whatsapp', $ent['whatsapp'] ? 'WhatsApp' : null, $ent['whatsapp'] ? 'https://wa.me/' . preg_replace('/\D/', '', $ent['whatsapp']) . '?text=' . rawurlencode($ent['messageWhatsapp']) : null],
];
?>
<footer class="pied" data-ecran>
  <div class="pied-grille">
    <div class="pied-marque">
      <a class="marque" href="<?= $v->url('/') ?>" aria-label="<?= $v->e($ent['nom']) ?>, accueil"><?= $v->monogramme() ?><span><?= $v->e($ent['nomLong']) ?></span></a>
      <p class="pied-signature"><?= implode('<br>', array_map($v->t(...), preg_split('/(?<=\.) /', $ent['signature']))) ?></p>
      <p><?= $v->t($ent['metier']) ?>.</p>
    </div>
    <nav aria-labelledby="pied-prestations">
      <h2 id="pied-prestations">Prestations</h2>
      <ul>
<?php foreach ($prestations as $p): ?>
        <li><a href="<?= $v->url($p['chemin']) ?>"><span><?= $v->t($p['nom']) ?></span></a></li>
<?php endforeach ?>
      </ul>
    </nav>
    <nav aria-labelledby="pied-navigation">
      <h2 id="pied-navigation">Navigation</h2>
      <ul>
<?php foreach ($nav['principale'] as $lien): if (!isset($lien['menu'])): ?>
        <li><a href="<?= $v->url($lien['chemin']) ?>"><span><?= $v->t($lien['libelle']) ?></span></a></li>
<?php endif; endforeach ?>
      </ul>
    </nav>
    <div>
      <h2>Contact</h2>
      <ul>
        <li><strong><?= $v->t($ent['fondateur']) ?></strong></li>
<?php foreach ($contacts as [$nom, $cle, $valeur, $href]): ?>
<?php if ($href): ?>
        <li><a href="<?= $v->e($href) ?>"><span><?= $v->e($valeur) ?></span></a></li>
<?php elseif (!$prod): ?>
        <li><button type="button" data-a-renseigner="<?= $v->t("{$nom} à renseigner : champ « {$cle} » dans content/entreprise.json.") ?>"><span><?= $nom ?></span></button></li>
<?php endif ?>
<?php endforeach ?>
        <li><?= $v->t($ent['zoneCourte']) ?></li>
      </ul>
    </div>
  </div>
  <div class="pied-nom" aria-hidden="true" data-lampe-nom><span><?= $v->e($ent['nom']) ?></span><span class="pied-nom-lumiere"><?= $v->e($ent['nom']) ?></span></div>
  <div class="pied-bas">
    <p>© <?= date('Y') ?> <?= $v->e($ent['nom']) ?></p>
    <ul>
<?php foreach ($nav['legale'] as $lien): ?>
      <li><a href="<?= $v->url($lien['chemin']) ?>"><?= $v->t($lien['libelle']) ?></a></li>
<?php endforeach ?>
    </ul>
  </div>
</footer>
