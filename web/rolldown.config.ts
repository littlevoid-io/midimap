// The rest of the package after `vite.library.ts`: the run-time files of `midimap/` in `dist/runtime/`, the Vite plugin
// for Node, and the type declarations of every entry (one bundled `.d.ts` each; `vue-tsc` reads the components).
import { defineConfig, type Plugin } from 'rolldown'
import { dts } from 'rolldown-plugin-dts'
import { ENTRIES, EXTERNAL } from './build/entries.ts'
import { archive, sources } from './build/sources.ts'

// `midimap.zip` beside the worker: the Python files, packed the same way each time. In watch mode a change of one of
// them builds the zip again.
const python: Plugin = {
  name: 'midimap-zip',
  buildStart() {
    for (const file of sources().values()) this.addWatchFile(file)
  },
  generateBundle() {
    this.emitFile({ type: 'asset', fileName: 'midimap.zip', source: archive() })
  },
}

export default defineConfig([
  // The worker loads `pyodide.mjs` from the folder it is served in, which the plugin fills from the installed
  // `pyodide` package: the module and the runtime files are always of one version.
  {
    input: { worker: 'src/host/worker/worker.ts' },
    platform: 'browser',
    external: ['pyodide'],
    plugins: [python],
    output: { dir: 'dist/runtime', format: 'esm', paths: { pyodide: './pyodide/pyodide.mjs' } },
  },
  {
    input: { vite: 'build/vite.ts' },
    platform: 'node',
    external: EXTERNAL,
    plugins: [dts()],
    output: { dir: 'dist', format: 'esm' },
  },
  {
    input: ENTRIES,
    external: EXTERNAL,
    plugins: [dts({ dtsOnly: true, tsc: { vue: true } })],
    output: { dir: 'dist', format: 'esm', chunkFileNames: '[name].js' },
  },
])
