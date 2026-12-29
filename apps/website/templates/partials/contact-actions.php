<?php
/** @var FA\Site\Vue $v */
$ent = $v->contenu->lire('entreprise');
$liens = [
    ['WhatsApp', 'message', $ent['whatsapp'] ? 'https://wa.me/' . preg_replace('/\D/', '', $ent['whatsapp']) . '?text=' . rawurlencode($ent['messageWhatsapp']) : null, 'whatsapp'],
    ['Téléphone', 'telephone', $ent['telephone'] ? 'tel:' . preg_replace('/\s+/', '', $ent['telephone']) : null, 'telephone'],
];
// WhatsApp est l'action principale, les deux autres restent en retrait.
$corps = fn (string $icone, string $nom): string => $v->icone($icone) . '<span class="bouton-texte" data-texte="' . $nom . '"><span>' . $nom . '</span></span>';
?>
<div class="contacts">
<?php foreach ($liens as $i => [$nom, $icone, $href, $cle]): $classe = 'bouton ' . ($i ? 'bouton-contour' : 'bouton-plein bouton-fort'); ?>
<?php if ($href): ?>
  <a class="<?= $classe ?>" href="<?= $v->e($href) ?>"><?= $corps($icone, $nom) ?></a>
<?php elseif (!$v->config->production()): // Coordonnée manquante : signalée en recette, masquée en production. ?>
  <button type="button" class="<?= $classe ?>" data-a-renseigner="<?= $v->t("Numéro à renseigner : champ « {$cle} » dans content/entreprise.json.") ?>"><?= $corps($icone, $nom) ?></button>
<?php endif ?>
<?php endforeach ?>
  <a class="bouton bouton-contour" href="<?= $v->url('/contact') ?>"><?= $corps('courrier', 'Formulaire') ?></a>
</div>
