<?php

declare(strict_types=1);

// Serveur PHP de développement : laisse passer les fichiers statiques.
if (PHP_SAPI === 'cli-server') {
    $fichier = __DIR__ . parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
    if (is_file($fichier)) {
        return false;
    }
}

require dirname(__DIR__) . '/app/bootstrap.php';

(new FA\Site\Kernel(FA\Site\Config::depuisEnvironnement(__DIR__)))
    ->repondre($_SERVER['REQUEST_METHOD'] ?? 'GET', $_SERVER['REQUEST_URI'] ?? '/');
