<?php

declare(strict_types=1);

namespace FA\Site\Content;

/**
 * Source des contenus. Au lot 1 : fichiers JSON de démonstration.
 * Au lot 3 : une implémentation PDO lira les mêmes structures depuis MySQL,
 * sans modification des gabarits ni recompilation du front.
 */
interface ContentRepository
{
    /** @return array<string, mixed> */
    public function lire(string $nom): array;
}
