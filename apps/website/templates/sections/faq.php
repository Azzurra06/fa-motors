<?php /** @var FA\Site\Vue $v @var array $s */ ?>
<section class="faq" data-ecran aria-labelledby="faq-titre">
  <h2 id="faq-titre"><?= $v->t($s['titre']) ?></h2>
  <div class="faq-liste">
<?php foreach ($v->contenu->lire('faq')['questions'] as $q): ?>
    <details name="faq"><summary><span><?= $v->t($q['q']) ?></span><?= $v->icone('plus') ?></summary><div class="faq-reponse"><p><?= $v->t($q['r']) ?></p></div></details>
<?php endforeach ?>
  </div>
</section>
