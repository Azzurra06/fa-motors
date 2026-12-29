<?php /** @var FA\Site\Vue $v @var array $s */ $n = count($s['etapes']); ?>
<section class="recit" data-recit style="--etapes: <?= $n ?>" aria-labelledby="recit-titre">
  <div class="recit-defile"><div class="recit-cadre">
    <div class="recit-images" aria-hidden="true">
      <div class="recit-image recit-image-annonce" data-recit-image><?= $v->image('annonce', '', '100vw') ?></div>
<?php foreach ($s['etapes'] as $e): ?>
      <div class="recit-image" data-recit-image><?php if ($e['media']): ?><?= $v->image($e['media'], '', '(max-width: 900px) 100vw, 62vw') ?><?php else: ?>
        <div class="carnet">
          <div class="carnet-page"><p>Carnet d'entretien</p>
            <ul><li><span>15 000 km</span><i class="tampon">Révision</i></li><li><span>30 000 km</span><i class="tampon">Révision</i></li><li class="manque"><span>45 000 km</span></li><li class="manque"><span>60 000 km</span></li></ul>
          </div>
        </div><?php endif ?></div>
<?php endforeach ?>
    </div>
    <div class="recit-ouverture" data-recit-ouverture>
      <h2 class="titre-geant" id="recit-titre"><?= $v->t($s['titre']) ?></h2>
      <p><?= $v->t($s['intro']) ?></p>
    </div>
    <div class="recit-texte">
      <div class="petite-annonce" data-petite-annonce>
        <p class="petite-annonce-tete"><b><?= $v->t($s['annonce']['modele']) ?></b><span><?= $v->t(implode(', ', $s['annonce']['details'])) ?></span></p>
        <ol>
<?php foreach ($s['etapes'] as $e): ?>
          <li data-recit-etape>
            <p class="affirmation"><span><?= $v->t($e['phrase']) ?></span></p>
            <div class="reponse"><div><h3><?= $v->t($e['titre']) ?></h3><p><?= $v->t($e['texte']) ?></p></div></div>
          </li>
<?php endforeach ?>
        </ol>
        <p class="petite-annonce-prix"><b><?= $v->t($s['annonce']['prix']) ?></b><span><?= $v->t($s['annonce']['mention']) ?></span></p>
      </div>
    </div>
  </div></div>
  <p class="recit-fin" data-mots><?= $v->t($s['conclusion']) ?></p>
</section>
