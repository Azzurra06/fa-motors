<?php /** @var FA\Site\Vue $v @var array $s */ $n = count($s['etapes']); ?>
<section class="recit est-intro" data-ecran data-recit style="--etapes: <?= $n ?>" aria-labelledby="recit-titre">
  <div class="recit-defile"><div class="recit-cadre">
    <div class="recit-images" aria-hidden="true">
      <div class="recit-image recit-image-annonce" data-recit-image><?= $v->image('annonce', '', '(max-width: 900px) 100vw, 70vw') ?></div>
<?php foreach ($s['etapes'] as $e): ?>
      <div class="recit-image" data-recit-image><?php if ($e['media']): ?><?= $v->image($e['media'], '', '(max-width: 900px) 100vw, 62vw') ?><?php else: ?>
        <div class="carnet">
          <div class="carnet-page"><p>Carnet d'entretien</p>
            <ul><li><span>15 000 km</span><i class="tampon">Révision</i></li><li><span>30 000 km</span><i class="tampon">Révision</i></li><li class="manque"><span>45 000 km</span></li><li class="manque"><span>60 000 km</span></li></ul>
          </div>
        </div><?php endif ?></div>
<?php endforeach ?>
    </div>
    <div class="recit-texte">
      <div class="petite-annonce">
        <p class="petite-annonce-tete"><b><?= $v->t($s['annonce']['modele']) ?></b><span><?= $v->t(implode(', ', $s['annonce']['details'])) ?></span></p>
        <div class="recit-coeur">
          <div class="recit-intro" data-recit-intro>
            <h2 id="recit-titre"><?= $v->t($s['titre']) ?></h2>
            <p><?= $v->t($s['intro']) ?></p>
          </div>
          <ol data-recit-liste>
<?php foreach ($s['etapes'] as $i => $e): ?>
            <li data-recit-etape>
              <button type="button" class="affirmation" data-recit-choix aria-expanded="false" aria-controls="controle-<?= $i ?>"><span><?= $v->t($e['phrase']) ?></span></button>
              <div class="reponse" id="controle-<?= $i ?>"><div><h3><?= $v->t($e['titre']) ?></h3><p><?= $v->t($e['texte']) ?></p></div></div>
            </li>
<?php endforeach ?>
          </ol>
        </div>
        <p class="petite-annonce-prix"><b><?= $v->t($s['annonce']['prix']) ?></b><span><?= $v->t($s['annonce']['mention']) ?></span></p>
        <div class="recit-progres" role="group" aria-label="Points de contrôle de l'annonce">
<?php foreach ($s['etapes'] as $i => $e): ?>
          <button type="button" data-recit-segment tabindex="<?= $i ? -1 : 0 ?>" aria-label="<?= $v->t(($i + 1) . ' sur ' . $n . ' : ' . $e['phrase']) ?>"><i></i></button>
<?php endforeach ?>
          <span data-recit-compte aria-hidden="true">Faites défiler</span>
        </div>
      </div>
    </div>
  </div></div>
  <p class="recit-fin" data-mots><?= implode('<br>', array_map($v->t(...), $s['conclusion'])) ?></p>
</section>
