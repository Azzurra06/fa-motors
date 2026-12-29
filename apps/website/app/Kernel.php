<?php

declare(strict_types=1);

namespace FA\Site;

use FA\Site\Content\JsonContentRepository;

/** Contrôleur frontal du site public. */
final readonly class Kernel
{
    private Vue $vue;

    public function __construct(private Config $config)
    {
        $this->vue = new Vue($config, new JsonContentRepository($config->dossierContenu));
    }

    public function repondre(string $methode, string $uri): void
    {
        header('Content-Type: text/html; charset=utf-8');
        header_remove('X-Powered-By');
        if (!in_array($methode, ['GET', 'HEAD'], true)) {
            http_response_code(405);
            header('Allow: GET, HEAD');

            return;
        }

        try {
            $chemin = parse_url($uri, PHP_URL_PATH) ?: '/';
            // Une seule URL par page : pas de barre finale.
            if ($chemin !== '/' && str_ends_with($chemin, '/')) {
                header('Location: /' . trim($chemin, '/'), true, 301);

                return;
            }
            if ($chemin === '/robots.txt') {
                header('Content-Type: text/plain; charset=utf-8');
                // Le lot 1 n'est pas destiné à être indexé.
                echo "User-agent: *\nDisallow: /\n";

                return;
            }
            [$code, $html] = $this->page($chemin);
            http_response_code($code);
            echo $html;
        } catch (\Throwable $erreur) {
            error_log((string) $erreur);
            http_response_code(500);
            echo $this->config->production()
                ? '<!doctype html><meta charset="utf-8"><title>Indisponible</title><p>Le site est momentanément indisponible.</p>'
                : '<pre>' . htmlspecialchars((string) $erreur) . '</pre>';
        }
    }

    /** @return array{int, string} */
    private function page(string $chemin): array
    {
        $contenu = $this->vue->contenu;
        if ($chemin === '/') {
            return [200, $this->gabarit('pages/accueil', $contenu->lire('accueil')['seo'], $chemin)];
        }
        if ($chemin === '/credits') {
            return [200, $this->gabarit('pages/credits', ['titre' => 'Crédits', 'description' => 'Crédits des images, du modèle 3D et des données.'], $chemin)];
        }
        $attente = $contenu->lire('navigation')['enPreparation'][$chemin] ?? null;
        if ($attente !== null) {
            return [200, $this->gabarit('pages/preparation', ['titre' => $attente['titre'], 'description' => ''], $chemin, ['page' => $attente])];
        }

        return [404, $this->gabarit('pages/404', ['titre' => 'Page introuvable', 'description' => ''], $chemin)];
    }

    /**
     * @param array{titre: string, description: string} $seo
     * @param array<string, mixed> $donnees
     */
    private function gabarit(string $page, array $seo, string $chemin, array $donnees = []): string
    {
        return $this->vue->rendre('gabarit', [
            'seo' => $seo,
            'chemin' => $chemin,
            'corps' => $this->vue->rendre($page, $donnees),
            'accueil' => $chemin === '/',
        ]);
    }
}
