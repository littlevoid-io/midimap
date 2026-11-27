// The module worker of the browser host (`createMidimap`): Pyodide and `midimap.zip` from `base` on the app's origin.
import { loadPyodide } from 'pyodide'
import type { Config, Endpoint, FromWorker, ToWorker } from '../messages.ts'
import { bridgeOf } from './python.ts'
import { browserTiming } from './runtime.ts'
import { Server } from './serve.ts'

async function boot(base: string, config: Config) {
  const begin = performance.now()
  const archive = fetch(new URL('midimap.zip', base)).then((response) => {
    if (!response.ok) throw new Error(`midimap.zip: ${response.status} ${response.statusText}`)
    return response.arrayBuffer()
  })
  const pyodide = await loadPyodide({ indexURL: new URL('pyodide/', base).href })
  const files = await archive
  const loaded = performance.now()
  const bridge = bridgeOf(pyodide, files, config)
  return { bridge, times: { runtime: loaded - begin, sources: performance.now() - loaded } }
}

// The scope of a module worker; typed as the page's `self` by the DOM library this package compiles with.
new Server(self as unknown as Endpoint<FromWorker, ToWorker>, boot, browserTiming)
