<?php
/** @var FA\Site\Vue $v */
$ent = $v->contenu->lire('entreprise');
$liens = [
    ['WhatsApp', 'message', $ent['whatsapp'] ? 'https://wa.me/' . preg_replace('/\D/', '', $ent['whatsapp']) . '?text=' . rawurlencode($ent['messageWhatsapp']) : null, 'whatsapp'],
    ['Téléphone', 'telephone', $ent['telephone'] ? 'tel:' . preg_replace('/\s+/', '', $ent['telephone']) : null, 'telephone'],
];
?>
<div class="contacts">
<?php foreach ($liens as [$nom, $icone, $href, $cle]): ?>
<?php if ($href): ?>
  <a class="contact" href="<?= $v->e($href) ?>"><?= $v->icone($icone) ?><span><?= $nom ?></span></a>
<?php elseif (!$v->config->production()): // Coordonnée manquante : signalée en recette, masquée en production. ?>
  <button type="button" class="contact" data-a-renseigner="<?= $v->t("Numéro à renseigner : champ « {$cle} » dans content/entreprise.json.") ?>"><?= $v->icone($icone) ?><span><?= $nom ?></span></button>
<?php endif ?>
<?php endforeach ?>
  <a class="contact" href="<?= $v->url('/contact') ?>"><?= $v->icone('courrier') ?><span>Formulaire</span></a>
</div>
