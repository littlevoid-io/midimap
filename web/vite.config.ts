/// <reference types="vitest/config" />
import tailwindcss from '@tailwindcss/vite'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'
import { viteSingleFile } from 'vite-plugin-singlefile'
import { repoRuntime } from './build/repo.ts'
import { symbols } from './symbols.ts'

// The Web Server DAT of the panel in TouchDesigner (`Panelport`). The dev server hands the socket of the page on to it.
const HOST = 'ws://127.0.0.1:9981'
// The web link of littlelib: compiled and tested with the page; its `partysocket` resolves from this package.
const WEBLINK = '../../../utils/weblink'

// Builds one file, `../panel/panel.html`, which TouchDesigner serves: scripts and styles are inlined. The components
// compile in custom element mode only for their styles: those come as strings, which the panel adopts into the tree
// it renders in (`src/sheets.ts`), never into the document head of a host page. The dev server also serves the
// worker, Pyodide and `mapper.zip` for the browser host (`demo.html`); the build of the panel has none of them. The
// package: `vite.library.ts`, `rolldown.config.ts`.
export default defineConfig(({ command }) => ({
  plugins: [
    symbols(),
    vue({ customElement: true }),
    tailwindcss(),
    viteSingleFile(),
    ...(command === 'serve' ? [repoRuntime()] : []),
  ],
  build: { outDir: '../panel', emptyOutDir: false, modulePreload: false, rolldownOptions: { input: 'panel.html' } },
  resolve: { dedupe: ['partysocket'] },
  // Pyodide loads its runtime files relative to its own module: it is not pre-bundled.
  optimizeDeps: { exclude: ['pyodide'] },
  // `fs.allow`: the page imports the tables of `../spec` and the web link.
  server: {
    port: 5183,
    strictPort: true,
    fs: { allow: ['..', WEBLINK] },
    proxy: { '^/\\?key=': { target: HOST, ws: true } },
  },
  test: { include: ['tests/**/*.test.ts', `${WEBLINK}/*.test.ts`] },
}))
