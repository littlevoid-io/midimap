// The Vite plugin of the package (`@littlevoid/midimap/vite`): serves and emits `midimap/` for `createMidimap`. The
// worker and `midimap.zip` were built into the package (`runtime/` beside this file, `rolldown.config.ts`); Pyodide
// comes from the `pyodide` package it depends on. Nothing is fetched from elsewhere.
import { createRequire } from 'node:module'
import { dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import type { Plugin } from 'vite'
import { DiskFile, pyodideFiles, runtimePlugin } from './runtime.ts'

function built(name: string, type: string): DiskFile {
  return new DiskFile(fileURLToPath(new URL(`./runtime/${name}`, import.meta.url)), type)
}

export function midimap(): Plugin {
  const pyodide = dirname(createRequire(import.meta.url).resolve('pyodide/package.json'))
  const files = {
    'worker.js': built('worker.js', 'text/javascript'),
    'midimap.zip': built('midimap.zip', 'application/zip'),
  }
  return runtimePlugin({ ...pyodideFiles(pyodide), ...files })
}
