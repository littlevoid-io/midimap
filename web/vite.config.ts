import tailwindcss from '@tailwindcss/vite'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'
import { viteSingleFile } from 'vite-plugin-singlefile'
import { symbols } from './symbols.ts'

// The Web Server DAT of the view in TouchDesigner (`Mapport`). The dev server hands the socket of the page on to it.
const HOST = 'ws://127.0.0.1:9981'

// Builds one file, `../view/view.html`, which TouchDesigner serves: scripts and styles are inlined.
export default defineConfig({
  plugins: [symbols(), vue(), tailwindcss(), viteSingleFile()],
  build: { outDir: '../view', emptyOutDir: false, modulePreload: false, rolldownOptions: { input: 'view.html' } },
  // `fs.allow`: the page imports `../spec/palette.json`.
  server: { port: 5183, strictPort: true, fs: { allow: ['..'] }, proxy: { '^/\\?key=': { target: HOST, ws: true } } },
})
