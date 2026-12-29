<?php

declare(strict_types=1);

namespace FA\Site\Content;

final class JsonContentRepository implements ContentRepository
{
    /** @var array<string, array<string, mixed>> */
    private array $cache = [];

    public function __construct(private readonly string $dossier)
    {
    }

    public function lire(string $nom): array
    {
        if (!preg_match('/^[a-z]+$/', $nom)) {
            throw new \InvalidArgumentException('Nom de contenu invalide.');
        }

        return $this->cache[$nom] ??= json_decode(
            (string) file_get_contents("{$this->dossier}/{$nom}.json"),
            true,
            flags: JSON_THROW_ON_ERROR,
        );
    }
}
