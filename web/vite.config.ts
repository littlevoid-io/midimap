import tailwindcss from '@tailwindcss/vite'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'
import { viteSingleFile } from 'vite-plugin-singlefile'
import { symbols } from './symbols.ts'

// The Web Server DAT of the panel in TouchDesigner (`Panelport`). The dev server hands the socket of the page on to it.
const HOST = 'ws://127.0.0.1:9981'

// Builds one file, `../panel/panel.html`, which TouchDesigner serves: scripts and styles are inlined.
export default defineConfig({
  plugins: [symbols(), vue(), tailwindcss(), viteSingleFile()],
  build: { outDir: '../panel', emptyOutDir: false, modulePreload: false, rolldownOptions: { input: 'panel.html' } },
  // `fs.allow`: the page imports `../spec/palette.json`.
  server: { port: 5183, strictPort: true, fs: { allow: ['..'] }, proxy: { '^/\\?key=': { target: HOST, ws: true } } },
})
