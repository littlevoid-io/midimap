// Starts Pyodide and the Python host of `mapper.zip`, in the thread that calls it (page or worker).
import { loadPyodide } from 'pyodide'
import type { Frame, Steps } from './messages.ts'

// Where `mapper.zip` is unpacked; `host.py` sits at its top.
const SOURCES = '/home/pyodide/mapper'

// The Python `Host` (`python/host.py`) as Pyodide hands it over.
interface PythonList {
  toJs: () => number[]
  destroy: () => void
}
interface PythonDict {
  toJs: (options: { dict_converter: typeof Object.fromEntries }) => Record<string, number>
  destroy: () => void
}
interface Host {
  receive: (...message: number[]) => void
  flush: () => PythonList
  changes: () => PythonDict
  start: () => PythonList
  forget: () => void
  pauses: () => PythonList
}

// The host in JS values: each call converts and frees what Python returned.
export class Mapper {
  private readonly host: Host

  constructor(host: Host) {
    this.host = host
  }

  receive(message: number[]): void {
    this.host.receive(...message)
  }

  flush(): Frame {
    const feedback = this.host.flush()
    const changes = this.host.changes()
    const frame = { feedback: feedback.toJs(), changes: changes.toJs({ dict_converter: Object.fromEntries }) }
    feedback.destroy()
    changes.destroy()
    return frame
  }

  start(): number[] {
    const start = this.host.start()
    const bytes = start.toJs()
    start.destroy()
    return bytes
  }

  forget(): void {
    this.host.forget()
  }

  // The Python GC pauses (ms) since the last call.
  pauses(): number[] {
    const pauses = this.host.pauses()
    const values = pauses.toJs()
    pauses.destroy()
    return values
  }
}

// Loads the runtime from `<base>pyodide/` and the Python files from `<base>mapper.zip`; `steps` in ms.
export async function startMapper(base: string): Promise<{ mapper: Mapper; steps: Steps }> {
  const begin = performance.now()
  const archive = fetch(new URL('mapper.zip', base)).then((response) => response.arrayBuffer())
  const pyodide = await loadPyodide({ indexURL: new URL('pyodide/', base).href })
  const loaded = performance.now()
  pyodide.unpackArchive(await archive, 'zip', { extractDir: SOURCES })
  const unpacked = performance.now()
  pyodide.runPython(`import sys; sys.path.insert(0, ${JSON.stringify(SOURCES)})`)
  const host = pyodide.pyimport('host').Host() as Host
  const done = performance.now()
  const steps = { runtime: loaded - begin, sources: unpacked - loaded, host: done - unpacked, total: done - begin }
  return { mapper: new Mapper(host), steps }
}
