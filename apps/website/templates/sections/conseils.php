<?php /** @var FA\Site\Vue $v @var array $s */ $articles = array_slice($v->contenu->lire('articles')['articles'], 0, 3); if (!$articles) { return; } ?>
<section class="conseils" data-ecran aria-labelledby="conseils-titre">
  <h2 id="conseils-titre"><?= $v->t($s['titre']) ?></h2>
<?php foreach ($articles as $i => $a): ?>
  <article class="article<?= $i ? '' : ' article-une' ?>">
    <a href="<?= $v->url($a['chemin']) ?>">
      <div class="article-image" data-devoile><?= $v->image($a['media'], '', $i ? '(max-width: 900px) 40vw, 26vw' : '(max-width: 900px) 100vw, 64vw') ?></div>
      <div class="article-texte"><p class="article-theme"><?= $v->t($a['theme']) ?></p><h3><?= $v->t($a['titre']) ?></h3><p><?= $v->t($a['chapeau']) ?></p></div>
    </a>
  </article>
<?php endforeach ?>
</section>
