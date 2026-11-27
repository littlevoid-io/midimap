// The Vite plugin of the package (`@littlevoid/midimap/vite`): serves and emits `midimap/` for `createMidimap`. The
// worker and `midimap.zip` were built into the package (`runtime/` beside this file, `rolldown.config.ts`); Pyodide
// comes from the `pyodide` package it depends on. Nothing is fetched from elsewhere.
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import type { Logger, Plugin } from 'vite'
import { withDevices, withEntries } from './archive.ts'
import { projectDevices, projectFolder } from './project.ts'
import { DiskFile, pyodideFiles, runtimePlugin, type Served } from './runtime.ts'

export interface MidimapPluginOptions {
  // The device folders of the package `midimap.zip` ships (`lcxl3`); default: every device of the package.
  devices?: string[]
  // The app's device folders, relative to the Vite root: `<id>/` with `profile.tsv`, `driver.tsv`, `driver.py`;
  // shipped too, one of a shipped id wins. Default `devices` where it exists.
  deviceFolder?: string
}

function built(name: string, type: string): DiskFile {
  return new DiskFile(fileURLToPath(new URL(`./runtime/${name}`, import.meta.url)), type)
}

// `midimap.zip` of the package with the devices asked for, repacked once; throws on a device the package does not hold.
function shipped(devices: string[] | undefined): () => Uint8Array {
  const file = built('midimap.zip', 'application/zip')
  if (devices === undefined) return () => file.read()
  const bytes = withDevices(new Uint8Array(readFileSync(file.path)), devices)
  return () => bytes
}

// `midimap.zip` with the app's device folders in `folder` (null: none), read on each request of a dev server; the
// folders the host will leave out are logged.
function archive(bytes: () => Uint8Array, folder: string | null, logger: Logger): Served {
  const read = () => {
    if (folder === null) return bytes()
    const { entries, problems } = projectDevices(folder)
    for (const problem of problems) logger.warn(`midimap: ${problem}`)
    return withEntries(bytes(), entries)
  }
  return { type: 'application/zip', read }
}

export function midimap(options: MidimapPluginOptions = {}): Plugin {
  const pyodide = dirname(createRequire(import.meta.url).resolve('pyodide/package.json'))
  const bytes = shipped(options.devices)
  return runtimePlugin((config) => ({
    ...pyodideFiles(pyodide),
    'worker.js': built('worker.js', 'text/javascript'),
    'midimap.zip': archive(bytes, projectFolder(config.root, options.deviceFolder), config.logger),
  }))
}
