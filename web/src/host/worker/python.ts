// The Python side of the browser host in a Pyodide instance: `midimap.zip` unpacked and on `sys.path`, the bridge
// (`browser/bridge.py`) built from the config of the page. The worker and the Node bridge test build it the same way.
import type { PyodideAPI } from 'pyodide'
import type { Config } from '../messages.ts'

// Where `midimap.zip` is unpacked: its paths start at `midimap/`.
export const SOURCES = '/home/pyodide/midimap'
const MODULE = 'midimap.browser.bridge'

// The bridge as Pyodide hands it over: one call per input, JSON texts both ways.
export interface Bridge {
  handle(text: string): string
}

// Unpacks `midimap.zip` and puts it on `sys.path`.
export function unpack(pyodide: PyodideAPI, archive: ArrayBuffer | Uint8Array): void {
  pyodide.unpackArchive(archive, 'zip', { extractDir: SOURCES })
  const path = JSON.stringify(SOURCES)
  pyodide.runPython(`import sys\nif ${path} not in sys.path: sys.path.insert(0, ${path})`)
}

export function bridgeOf(pyodide: PyodideAPI, archive: ArrayBuffer | Uint8Array, config: Config): Bridge {
  unpack(pyodide, archive)
  return pyodide.pyimport(MODULE).Bridge(JSON.stringify(config)) as Bridge
}
