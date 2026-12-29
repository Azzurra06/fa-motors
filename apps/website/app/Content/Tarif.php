<?php

declare(strict_types=1);

namespace FA\Site\Content;

/**
 * Règle d'affichage d'un prix. Point de passage unique : un montant de démonstration
 * n'est jamais publié en production, il devient « Sur devis ».
 */
final readonly class Tarif
{
    private function __construct(public string $mode, public ?int $centimes)
    {
    }

    /** @param array{mode: string, montant: ?int, demo?: bool} $ligne */
    public static function depuis(array $ligne, bool $production): self
    {
        $demo = $ligne['demo'] ?? true; // absence d'indication = considéré comme fictif
        if ($ligne['mode'] === 'devis' || $ligne['montant'] === null || ($production && $demo)) {
            return new self('devis', null);
        }

        return new self($ligne['mode'], $ligne['montant']);
    }

    public function surDevis(): bool
    {
        return $this->centimes === null;
    }

    public function euros(): string
    {
        if ($this->centimes === null) {
            return 'Sur devis';
        }

        return number_format($this->centimes / 100, $this->centimes % 100 === 0 ? 0 : 2, ',', ' ') . ' €';
    }

    public function prefixe(): string
    {
        return $this->mode === 'a_partir_de' ? 'à partir de' : '';
    }
}
