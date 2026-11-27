// The checks of the installed package in the consumer (`consumer.ts`): every file of its `exports` is there, the app
// build emitted the run-time files of `midimap/`, and Pyodide starts from those files alone and imports the bridge from
// the emitted `midimap.zip`.
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
import type { loadPyodide as LoadPyodide } from 'pyodide'
import { manifest, NAME } from './project.ts'

const EMITTED = [
  'worker.js',
  'midimap.zip',
  'pyodide/pyodide.mjs',
  'pyodide/pyodide.asm.mjs',
  'pyodide/pyodide.asm.wasm',
  'pyodide/python_stdlib.zip',
  'pyodide/pyodide-lock.json',
]
const SOURCES = '/home/pyodide/midimap'

function check(passed: boolean, message: string): void {
  if (!passed) throw new Error(message)
}

function filesOf(target: unknown): string[] {
  if (typeof target === 'string') return [target]
  return Object.values(target as Record<string, unknown>).flatMap(filesOf)
}

export function checkExports(folder: string): void {
  const installed = join(folder, 'node_modules', NAME)
  const files = filesOf(manifest(installed).exports)
  const missing = files.filter((file) => !existsSync(join(installed, file)))
  check(missing.length === 0, `exports without a file: ${missing.join(', ')}`)
}

export function checkEmitted(folder: string): void {
  const missing = EMITTED.filter((file) => !existsSync(join(folder, 'dist', 'midimap', file)))
  check(missing.length === 0, `not emitted below dist/midimap: ${missing.join(', ')}`)
}

// Pyodide from the emitted folder only, the Python files from the emitted archive; the bridge module imports, the
// app's device folder joins the catalog.
export async function checkPython(folder: string): Promise<void> {
  const emitted = join(folder, 'dist', 'midimap')
  const module = (await import(pathToFileURL(join(emitted, 'pyodide', 'pyodide.mjs')).href)) as {
    loadPyodide: typeof LoadPyodide
  }
  const pyodide = await module.loadPyodide({ indexURL: join(emitted, 'pyodide') })
  // Pyodide takes a plain `Uint8Array`, not the `Buffer` subclass Node reads.
  const archive = new Uint8Array(readFileSync(join(emitted, 'midimap.zip')))
  pyodide.unpackArchive(archive, 'zip', { extractDir: SOURCES })
  const found = pyodide.runPython(`
import sys
sys.path.insert(0, ${JSON.stringify(SOURCES)})
import midimap.browser.bridge as bridge
import midimap.browser.devices as devices
import midimap.devices.catalog as catalog
app = catalog.merged(devices.PROJECT)
catalog.profile("lcxl3").is_file() and "lcxl3" in catalog.DEVICES and "pad" in app.drivers and callable(bridge.Bridge)
`) as boolean
  check(found, 'the bridge, the XL3 device or the device folder of the app is missing from midimap.zip')
}
