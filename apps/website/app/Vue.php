<?php

declare(strict_types=1);

namespace FA\Site;

use FA\Site\Content\ContentRepository;

/** Rendu des gabarits PHP et fonctions d'aide. Toute sortie passe par e() ou t(). */
final class Vue
{
    /** @var array<string, mixed>|null */
    private ?array $manifeste = null;

    public function __construct(public readonly Config $config, public readonly ContentRepository $contenu)
    {
    }

    /** @param array<string, mixed> $donnees */
    public function rendre(string $gabarit, array $donnees = []): string
    {
        $fichier = dirname(__DIR__) . "/templates/{$gabarit}.php";
        $v = $this;
        ob_start();
        (static function () use ($fichier, $donnees, $v): void {
            extract($donnees, EXTR_SKIP);
            require $fichier;
        })();

        return (string) ob_get_clean();
    }

    public function e(?string $texte): string
    {
        return htmlspecialchars((string) $texte, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
    }

    /** Texte éditorial : échappement + typographie française (apostrophes, insécables). */
    public function t(?string $texte): string
    {
        $texte = str_replace("'", '’', (string) $texte);
        $texte = (string) preg_replace('/ ([?!;:€»])/u', "\u{00A0}$1", $texte);
        $texte = (string) preg_replace('/« /u', "«\u{00A0}", $texte);
        $texte = (string) preg_replace('/(\d) (\d{3})\b/u', "$1\u{202F}$2", $texte);

        return $this->e($texte);
    }

    public function url(string $chemin): string
    {
        return $this->e(rtrim($this->config->base, '/') . '/' . ltrim($chemin, '/'));
    }

    /** @return array<string, mixed> */
    public function media(string $nom): array
    {
        $tous = $this->contenu->lire('media');

        return $tous[$nom] ?? throw new \RuntimeException("Média inconnu : {$nom}");
    }

    /** Image responsive AVIF + WebP avec dimensions réservées (pas de décalage de mise en page). */
    public function image(string $nom, string $alt, string $tailles = '100vw', string $classe = '', bool $prioritaire = false): string
    {
        $m = $this->media($nom);
        $jeu = fn (string $ext): string => implode(', ', array_map(
            fn (int $l): string => $this->url("media/{$m['dossier']}/{$nom}-{$l}.{$ext}") . " {$l}w",
            $m['declinaisons'],
        ));
        $defaut = $m['declinaisons'][intdiv(count($m['declinaisons']), 2)];

        return sprintf(
            '<picture class="%s"><source type="image/avif" srcset="%s" sizes="%s"><img src="%s" srcset="%s" sizes="%3$s" width="%d" height="%d" alt="%s" %s></picture>',
            $this->e($classe),
            $jeu('avif'),
            $this->e($tailles),
            $this->url("media/{$m['dossier']}/{$nom}-{$defaut}.webp"),
            $jeu('webp'),
            $m['largeur'],
            $m['hauteur'],
            $this->t($alt),
            $prioritaire ? 'fetchpriority="high" decoding="async"' : 'loading="lazy" decoding="async"',
        );
    }

    public function monogramme(string $classe = ''): string
    {
        $m = $this->contenu->lire('entreprise')['monogramme'];

        return sprintf(
            '<svg class="mono %s" viewBox="%s" aria-hidden="true" focusable="false"><path d="%s" fill="currentColor"/><path class="mono-accent" d="%s"/></svg>',
            $this->e($classe),
            $this->e($m['viewBox']),
            $this->e($m['structure']),
            $this->e($m['accent']),
        );
    }

    public function icone(string $nom): string
    {
        // Tracés Lucide (licence ISC), intégrés pour éviter toute dépendance à l'exécution.
        $traces = [
            'fleche' => '<path d="M5 12h14M12 5l7 7-7 7"/>',
            'bas' => '<path d="m6 9 6 6 6-6"/>',
            'gauche' => '<path d="M19 12H5M12 19l-7-7 7-7"/>',
            'telephone' => '<path d="M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384"/>',
            'message' => '<path d="M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719"/>',
            'courrier' => '<path d="m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"/><rect x="2" y="4" width="20" height="16" rx="2"/>',
            'plus' => '<path d="M5 12h14M12 5v14"/>',
            'croix' => '<path d="M18 6 6 18M6 6l12 12"/>',
            'curseur' => '<path d="m18 8 4 4-4 4M6 8l-4 4 4 4M2 12h20"/>',
        ];

        return '<svg class="icone" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' . $traces[$nom] . '</svg>';
    }

    /** Balises CSS / JS : serveur Vite en développement, fichiers compilés sinon. */
    public function ressources(): string
    {
        if ($this->config->viteDev !== null) {
            $h = $this->e($this->config->viteDev);

            return "<script type=\"module\" src=\"{$h}/@vite/client\"></script><script type=\"module\" src=\"{$h}/src/main.ts\"></script>";
        }
        $chemin = $this->config->racineWeb . '/build/manifest.json';
        if (!is_file($chemin)) {
            throw new \RuntimeException('Ressources non compilées : lancez « pnpm build ».');
        }
        $this->manifeste ??= json_decode((string) file_get_contents($chemin), true, flags: JSON_THROW_ON_ERROR);
        $entree = $this->manifeste['src/main.ts'];
        $html = '';
        foreach ($this->manifeste as $f) {
            // Les deux graisses utilisées dans le premier écran.
            if (preg_match('/(barlow-condensed-latin-600|manrope-latin-wght).*\.woff2$/', $f['file'])) {
                $html .= '<link rel="preload" as="font" type="font/woff2" crossorigin href="' . $this->url('build/' . $f['file']) . '">';
            }
        }
        foreach ($entree['css'] ?? [] as $css) {
            $html .= '<link rel="stylesheet" href="' . $this->url("build/{$css}") . '">';
        }

        return $html . '<script type="module" src="' . $this->url('build/' . $entree['file']) . '"></script>';
    }
}
