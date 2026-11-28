import { defineConfig } from 'vite';
import { midimap } from '@littlevoid/midimap/vite';

// `midimap()` serves `midimap/` (worker, Python sources, Pyodide) in dev and emits it on build. The panel bundles Vue:
// the app chunk is about 510 KB.
export default defineConfig({
  plugins: [midimap()],
  build: { chunkSizeWarningLimit: 1024 },
});
