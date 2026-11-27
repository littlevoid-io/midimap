// The Vite plugin of the package (`@littlevoid/midimap/vite`): serves and emits `midimap/` for `createMidimap`. The
// worker and `midimap.zip` were built into the package (`runtime/` beside this file, `rolldown.config.ts`); Pyodide
// comes from the `pyodide` package it depends on. Nothing is fetched from elsewhere.
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import type { Plugin } from 'vite'
import { withDevices } from './archive.ts'
import { DiskFile, pyodideFiles, runtimePlugin, type Served } from './runtime.ts'

export interface MidimapPluginOptions {
  // The device folders `midimap.zip` ships (`lcxl3`); default: every device of the package.
  devices?: string[]
}

function built(name: string, type: string): DiskFile {
  return new DiskFile(fileURLToPath(new URL(`./runtime/${name}`, import.meta.url)), type)
}

// `midimap.zip` with the devices asked for, repacked once; throws on a device the package does not hold.
function archive(devices: string[] | undefined): Served {
  const file = built('midimap.zip', 'application/zip')
  if (devices === undefined) return file
  const bytes = withDevices(new Uint8Array(readFileSync(file.path)), devices)
  return { type: file.type, read: () => bytes }
}

export function midimap(options: MidimapPluginOptions = {}): Plugin {
  const pyodide = dirname(createRequire(import.meta.url).resolve('pyodide/package.json'))
  const files = {
    'worker.js': built('worker.js', 'text/javascript'),
    'midimap.zip': archive(options.devices),
  }
  return runtimePlugin({ ...pyodideFiles(pyodide), ...files })
}
