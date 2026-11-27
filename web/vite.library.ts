// The browser entries of the package `@littlevoid/midimap` as ES modules in `dist/`. Vue, Reka UI, VueUse, the panel
// styles and its fonts are bundled: the panel is an app of its own in a shadow root, so an app of any framework, with
// or without Tailwind, mounts it as it is. External: what an app shares with the package (`zustand` for its store; the
// panel libraries the adapters hand values to, whose classes `instanceof` must match). The worker, `midimap.zip`, the
// Vite plugin and the type declarations: `rolldown.config.ts`.
import tailwindcss from '@tailwindcss/vite'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'
import { ENTRIES, EXTERNAL } from './build/entries.ts'
import { symbols } from './symbols.ts'

export default defineConfig({
  plugins: [symbols(), vue({ customElement: true }), tailwindcss()],
  // A library build keeps `process.env.NODE_ENV` for the app's bundler; the bundled Vue is built for production here,
  // so that a page without a bundler runs it too.
  define: { 'process.env.NODE_ENV': JSON.stringify('production') },
  build: {
    outDir: 'dist',
    emptyOutDir: true,
    lib: { entry: ENTRIES, formats: ['es'] },
    rolldownOptions: { external: (id) => EXTERNAL.test(id), output: { chunkFileNames: '[name].js' } },
  },
})
