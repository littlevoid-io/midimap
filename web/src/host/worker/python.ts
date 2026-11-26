// The Python side of the browser host in a Pyodide instance: `mapper.zip` unpacked and on `sys.path`, the bridge
// (`browser/bridge.py`) built from the config of the page. The worker and the Node bridge test build it the same way.
import type { PyodideAPI } from 'pyodide'
import type { Config } from '../messages.ts'

// Where `mapper.zip` is unpacked: its paths start at `littlelib/`.
export const SOURCES = '/home/pyodide/mapper'
const MODULE = 'littlelib.midi.mapper.browser.bridge'

// The bridge as Pyodide hands it over: one call per input, JSON texts both ways.
export interface Bridge {
  handle(text: string): string
}

// Unpacks `mapper.zip` and puts it on `sys.path`.
export function unpack(pyodide: PyodideAPI, archive: ArrayBuffer | Uint8Array): void {
  pyodide.unpackArchive(archive, 'zip', { extractDir: SOURCES })
  const path = JSON.stringify(SOURCES)
  pyodide.runPython(`import sys\nif ${path} not in sys.path: sys.path.insert(0, ${path})`)
}

export function bridgeOf(pyodide: PyodideAPI, archive: ArrayBuffer | Uint8Array, config: Config): Bridge {
  unpack(pyodide, archive)
  return pyodide.pyimport(MODULE).Bridge(JSON.stringify(config)) as Bridge
}
