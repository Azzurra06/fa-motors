import tailwindcss from '@tailwindcss/vite';
import { defineConfig, type Plugin } from 'vite';

/** Recharge la page quand un gabarit PHP ou un contenu change. */
const rechargerPhp = (): Plugin => ({
  name: 'recharger-php',
  configureServer(serveur) {
    serveur.watcher.add(['templates', 'app', '../../content']);
    serveur.watcher.on('change', (f) => {
      if (/\.(php|json)$/.test(f)) serveur.ws.send({ type: 'full-reload' });
    });
  },
});

export default defineConfig({
  base: './',
  publicDir: false,
  plugins: [tailwindcss(), rechargerPhp()],
  server: { port: 5173, strictPort: true, cors: true, origin: 'http://localhost:5173' },
  build: {
    outDir: 'public/build',
    emptyOutDir: true,
    manifest: 'manifest.json',
    target: 'es2022',
    chunkSizeWarningLimit: 800,
    rollupOptions: { input: 'src/main.ts' },
  },
});
