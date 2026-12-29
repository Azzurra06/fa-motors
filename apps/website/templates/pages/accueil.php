<?php
/** @var FA\Site\Vue $v */
$a = $v->contenu->lire('accueil');
$prestations = array_column($v->contenu->lire('prestations')['prestations'], null, 'id');
foreach (['hero', 'recit', 'duo', 'exploration', 'parcours', 'apres', 'tarifs', 'foued', 'zone', 'avis', 'conseils', 'faq', 'final'] as $section) {
    echo $v->rendre("sections/{$section}", ['s' => $a[$section] ?? [], 'prestations' => $prestations, 'reperes' => $a['reassurance']]);
}
