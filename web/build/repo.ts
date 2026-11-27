// `midimap/` on the dev server of this repo (`demo.html`): the files the package plugin (`vite.ts`) takes from the
// package, made from the sources here. `midimap.zip` is packed again on each request; `worker.js` imports the worker
// module, which Vite compiles like any other.
import type { Plugin } from 'vite'
import { PYODIDE } from './paths.ts'
import { pyodideFiles, runtimePlugin } from './runtime.ts'
import { archive } from './sources.ts'

const WORKER = "import '/src/host/worker/worker.ts'\n"

function worker(): string {
  return WORKER
}

export function repoRuntime(): Plugin {
  const files = {
    'worker.js': { type: 'text/javascript', read: worker },
    'midimap.zip': { type: 'application/zip', read: archive },
  }
  return runtimePlugin(() => ({ ...pyodideFiles(PYODIDE), ...files }))
}
