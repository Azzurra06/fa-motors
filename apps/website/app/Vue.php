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
            'inspection' => '<rect width="8" height="4" x="8" y="2" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path class="detail" d="m8.500 14 2.500 2.500 4.500-5"/>',
            'recherche' => '<path d="m21 21-4.340-4.340"/><circle cx="11" cy="11" r="8"/><path class="detail" d="M7 11a4 4 0 0 1 4-4"/>',
            'mecanique' => '<path d="M14.700 6.300a1 1 0 0 0 0 1.400l1.600 1.600a1 1 0 0 0 1.400 0l3.770-3.770a6 6 0 0 1-7.940 7.940l-6.910 6.910a2.120 2.120 0 0 1-3-3l6.910-6.910a6 6 0 0 1 7.940-7.940l-3.760 3.760z"/>',
            'plus' => '<path d="M5 12h14M12 5v14"/>',
            'coche' => '<path d="m5 12.500 4.500 4.500L19 7.500"/>',
            'croix' => '<path d="M18 6 6 18M6 6l12 12"/>',
            'tour' => '<path d="M21 12c0 2.2-4 4-9 4s-9-1.8-9-4 4-4 9-4c2 0 3.9.3 5.4.8M14.5 6l3.2 2.800L15 12"/>',
            'droite' => '<path d="M5 12h14M12 5l7 7-7 7"/>',
            'curseur' => '<path d="m18 8 4 4-4 4M6 8l-4 4 4 4M2 12h20"/>',
        ];

        return '<svg class="icone" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' . $traces[$nom] . '</svg>';
    }

    /** Pictogrammes des prestations, dessinés pour FA Motors : une même silhouette, un geste différent. */
    public function picto(string $id): string
    {
        $voiture = '<path d="M12 38H6v-6c0-2.4 1.6-4.2 4-4.6l9-1.7 7-5.6c1.6-1.3 3.6-2 5.7-2H40c2.4 0 4.7 1 6.3 2.8l4.7 5.1 6.5 1.6c2.7.7 4.5 3 4.5 5.7V38h-6M23.5 38h17M19 25.7h32"/><circle cx="17.7" cy="38" r="5.4"/><circle cx="46.3" cy="38" r="5.4"/>';
        $traces = [
            'inspection' => $voiture . '<path class="picto-geste" d="m27 8 4.5 4.5L41 3"/>',
            'recherche' => '<circle class="picto-geste" cx="28" cy="21" r="18"/><path class="picto-geste" d="m41 34 12 11"/><path d="M19 27h-2.500v-3.300c0-1.2.8-2.1 2-2.300l3.5-.7 3.2-2.900c.7-.6 1.6-.9 2.5-.9h3.500c1.1 0 2.1.4 2.8 1.300l2.2 2.5 2.8.7c1.2.3 1.9 1.3 1.9 2.500V27H38M24.5 27h8"/><circle cx="21.7" cy="27.5" r="2.5"/><circle cx="35.3" cy="27.5" r="2.5"/>',
            'mecanique' => '<path d="M12 38H6v-6c0-2.4 1.6-4.2 4-4.600l9-1.7 7-5.600c1.6-1.3 3.6-2 5.7-2H37c2.4 0 4 1 5.3 2.800l3 4.600M45.3 26H62v12h-6M23.5 38h17M19 25.700h26"/><path class="picto-geste" d="M45.3 26 58 8.5"/><path class="picto-geste" d="M51 18v7"/><circle cx="17.7" cy="38" r="5.4"/><circle cx="46.3" cy="38" r="5.4"/>',
            'vente' => $voiture . '<path class="picto-geste" d="M25 7.500h13.500M34 7.500v3.500M38.5 7.500v3"/><circle class="picto-geste" cx="21" cy="7.5" r="4"/>',
        ];

        return '<svg class="picto" viewBox="0 0 64 48" aria-hidden="true" focusable="false">' . ($traces[$id] ?? $voiture) . '</svg>';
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
