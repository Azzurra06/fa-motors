<?php

declare(strict_types=1);

namespace FA\Site;

/** Configuration d'exécution, lue dans l'environnement ou dans un fichier .env hors dépôt. */
final readonly class Config
{
    public function __construct(
        public string $env,
        public string $dossierContenu,
        public ?string $viteDev = null,
        public string $base = '/',
        public string $racineWeb = '',
    ) {
    }

    /** @param string $racineWeb dossier public servi par le serveur web (public/ en local, public_html/ chez Hostinger) */
    public static function depuisEnvironnement(string $racineWeb): self
    {
        $env = self::lireFichier(dirname(__DIR__, 3) . '/.env') + self::lireFichier(dirname(__DIR__) . '/.env');
        $lire = static fn (string $cle): ?string => ($v = getenv($cle)) !== false && $v !== '' ? $v : ($env[$cle] ?? null);

        $contenu = $lire('CONTENT_DIR')
            ?? (is_dir(dirname(__DIR__) . '/content') ? dirname(__DIR__) . '/content' : dirname(__DIR__, 3) . '/content');

        // Sans configuration explicite, on se place dans le cas le plus prudent.
        return new self($lire('APP_ENV') ?? 'production', $contenu, $lire('VITE_DEV'), $lire('ASSET_BASE') ?? '/', $racineWeb);
    }

    public function production(): bool
    {
        return $this->env === 'production';
    }

    /** @return array<string, string> */
    private static function lireFichier(string $chemin): array
    {
        if (!is_file($chemin)) {
            return [];
        }
        $valeurs = parse_ini_file($chemin, false, INI_SCANNER_RAW);

        return is_array($valeurs) ? array_map(strval(...), $valeurs) : [];
    }
}
