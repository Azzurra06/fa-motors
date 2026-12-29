<?php

declare(strict_types=1);

// Chargement PSR-4 minimal : le site public n'a aucune dépendance PHP au lot 1.
// Composer prendra le relais au lot 3 (API, emails, Stripe).
spl_autoload_register(static function (string $classe): void {
    if (str_starts_with($classe, 'FA\\Site\\')) {
        $fichier = __DIR__ . '/' . str_replace('\\', '/', substr($classe, 8)) . '.php';
        if (is_file($fichier)) {
            require $fichier;
        }
    }
});
