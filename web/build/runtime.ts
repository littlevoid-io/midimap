// The files the browser host loads at run time, in `midimap/` below the app's base: the worker (`worker.js`), the
// Python files (`midimap.zip`) and the Pyodide runtime (`pyodide/`, from the `pyodide` package). A dev server serves
// them, a build emits them. The package plugin (`vite.ts`) reads them from the package, the repo (`repo.ts`) from the
// sources.
import { readFileSync } from 'node:fs'
import type { ServerResponse } from 'node:http'
import { resolve } from 'node:path'
import type { Connect, Plugin, ResolvedConfig } from 'vite'

// The folder below the app's base.
export const FOLDER = 'midimap'

// A file of the folder: its media type and how to read it (on each request in a dev server).
export interface Served {
  type: string
  read(): Uint8Array | string
}

// Files by their path in the folder.
export type Runtime = Record<string, Served>

// What `pyodide.mjs` loads from its folder, with its media type.
const PYODIDE: Record<string, string> = {
  'pyodide.mjs': 'text/javascript',
  'pyodide.asm.mjs': 'text/javascript',
  'pyodide.asm.wasm': 'application/wasm',
  'python_stdlib.zip': 'application/zip',
  'pyodide-lock.json': 'application/json',
}

// A file on disk, read on each request.
export class DiskFile implements Served {
  readonly path: string
  readonly type: string

  constructor(path: string, type: string) {
    this.path = path
    this.type = type
  }

  read(): Uint8Array {
    return readFileSync(this.path)
  }
}

// The Pyodide files of the package installed in `folder`, as `pyodide/<name>`.
export function pyodideFiles(folder: string): Runtime {
  const names = Object.entries(PYODIDE)
  return Object.fromEntries(names.map(([name, type]) => [`pyodide/${name}`, new DiskFile(resolve(folder, name), type)]))
}

function reply(response: ServerResponse, served: Served): void {
  response.setHeader('Content-Type', served.type)
  response.setHeader('Cache-Control', 'no-store')
  response.end(served.read())
}

// Serves a file of `files` (`url` below the folder); anything else goes on to Vite.
function serve(
  files: Runtime,
  request: Connect.IncomingMessage,
  response: ServerResponse,
  next: Connect.NextFunction,
): void {
  const path = (request.url ?? '').split('?')[0]?.replace(/^\//, '') ?? ''
  const served = files[path]
  if (served) reply(response, served)
  else next()
}

// The files are `made` once the config is resolved: they may depend on its root and log to its logger.
export function runtimePlugin(made: (config: ResolvedConfig) => Runtime): Plugin {
  let base = '/'
  let files: Runtime = {}
  return {
    name: 'midimap',
    configResolved(config) {
      base = config.base
      files = made(config)
    },
    configureServer(server) {
      server.middlewares.use(`${base}${FOLDER}`, (request, response, next) => serve(files, request, response, next))
    },
    generateBundle() {
      for (const [path, served] of Object.entries(files))
        this.emitFile({ type: 'asset', fileName: `${FOLDER}/${path}`, source: served.read() })
    },
  }
}
