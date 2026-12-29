<?php /** @var FA\Site\Vue $v @var array $s */
$geo = $v->contenu->lire('geo'); $z = $v->contenu->lire('zones');
if ($v->config->production() && $z['demo']) { $z['paliers'] = []; } ?>
<section class="zone" data-ecran data-zone aria-labelledby="zone-titre"
  data-config="<?= $v->e(json_encode(['km' => $geo['kmParUnite'], 'depart' => $z['depart'], 'paliers' => $z['paliers'], 'reperes' => $z['reperes']], JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR)) ?>">
  <div class="zone-texte">
    <h2 class="titre-geant" id="zone-titre"><?= $v->t($s['titre']) ?></h2>
    <p><?= $v->t($s['texte']) ?></p>
    <div class="recherche" data-recherche>
      <label for="commune">Commune ou code postal</label>
      <input id="commune" type="text" autocomplete="off" spellcheck="false" placeholder="Lunel, 30000..." role="combobox" aria-expanded="false" aria-controls="communes" aria-autocomplete="list">
      <ul id="communes" role="listbox" aria-label="Communes" hidden></ul>
    </div>
    <div class="zone-resultat" role="status" aria-live="polite" data-resultat></div>
<?php if ($z['demo'] && $z['paliers']): ?><p class="precision">Point de départ et paliers de démonstration, distances à vol d'oiseau.</p><?php endif ?>
  </div>
  <svg class="carte" viewBox="-60 -40 <?= $geo['largeur'] + 120 ?> <?= $geo['hauteur'] + 80 ?>" role="img" aria-label="Carte de l'Hérault et du Gard" data-carte>
    <defs><clipPath id="terre"><?php foreach ($geo['departements'] as $d): ?><path d="<?= $v->e($d) ?>"/><?php endforeach ?></clipPath></defs>
<?php foreach ($geo['departements'] as $code => $d): ?>
    <path class="carte-dep" pathLength="1" data-dep="<?= $v->e((string) $code) ?>" d="<?= $v->e($d) ?>"/>
<?php endforeach ?>
    <g clip-path="url(#terre)"><g data-cercles></g></g>
    <g data-villes></g><g data-cible></g>
  </svg>
</section>
