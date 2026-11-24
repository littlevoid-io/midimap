// Vite plugin: puts the Pyodide runtime (from node_modules) in `pyodide/` next to the page and packs the Python files of
// the repo into `mapper.zip`. Nothing of either is committed; `npm ci` and `npm run build` make them again.
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { zipSync, type Zippable } from 'fflate'
import type { Plugin } from 'vite'
import { PYODIDE } from './paths.ts'
import { sources } from './sources.ts'

// What `loadPyodide` fetches; `pyodide.mjs` itself is bundled with the page.
const RUNTIME = ['pyodide.asm.mjs', 'pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json']
// A fixed time in every entry: the same files give the same archive.
const MTIME = new Date('2000-01-01T00:00:00Z')

export function archive(): Uint8Array {
  const entries: Zippable = {}
  for (const [path, file] of [...sources()].sort()) entries[path] = [readFileSync(file), { mtime: MTIME }]
  return zipSync(entries, { level: 9 })
}

export function runtime(): Plugin {
  return {
    name: 'pyodide-runtime',
    apply: 'build',
    generateBundle() {
      for (const name of RUNTIME) {
        this.emitFile({ type: 'asset', fileName: `pyodide/${name}`, source: readFileSync(resolve(PYODIDE, name)) })
      }
      this.emitFile({ type: 'asset', fileName: 'mapper.zip', source: archive() })
    },
  }
}
