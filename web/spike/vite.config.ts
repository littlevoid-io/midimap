import { defineConfig } from 'vite'
import { runtime } from './build/runtime.ts'

// Cross-origin isolation: `performance.now()` steps of 5 µs instead of 100 µs, for the benchmark. Not needed to run.
const ISOLATION = { 'Cross-Origin-Opener-Policy': 'same-origin', 'Cross-Origin-Embedder-Policy': 'require-corp' }

// Builds `dist/`: the page, the worker, `pyodide/` and `mapper.zip`; every file is loaded from the page's own origin.
export default defineConfig({
  base: './',
  plugins: [runtime()],
  optimizeDeps: { exclude: ['pyodide'] },
  worker: { format: 'es' },
  build: { target: 'es2022' },
  preview: { port: 5191, strictPort: true, headers: ISOLATION },
})
