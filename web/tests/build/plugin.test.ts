// The run-time files of the Vite plugin (`build/runtime.ts`): the Pyodide files it takes from the installed package
// exist, a build emits every file below `midimap/`, and a dev server serves them below the app's base.
import { existsSync } from 'node:fs'
import type { ServerResponse } from 'node:http'
import { expect, test } from 'vitest'
import type { Connect, Plugin } from 'vite'
import { PYODIDE } from '../../build/paths.ts'
import { DiskFile, FOLDER, pyodideFiles, runtimePlugin, type Runtime } from '../../build/runtime.ts'

type Handler = Connect.NextHandleFunction
type Emitted = { fileName: string; source: Uint8Array | string }
// The hooks as Vite calls them; the plugin defines each as a function.
type Hooks = {
  configResolved(config: { base: string }): void
  configureServer(server: { middlewares: { use(path: string, handler: Handler): void } }): void
  generateBundle(this: { emitFile(file: Emitted): string }): void
}

const FILES: Runtime = {
  'worker.js': { type: 'text/javascript', read: () => 'worker' },
  'midimap.zip': { type: 'application/zip', read: () => new Uint8Array([1, 2]) },
}

function hooks(plugin: Plugin): Hooks {
  return plugin as unknown as Hooks
}

// The middleware a dev server on `base` gets, and the path it is mounted on.
function middleware(base: string): { path: string; handler: Handler } {
  const plugin = hooks(runtimePlugin(() => FILES))
  plugin.configResolved({ base })
  const mounted: { path: string; handler: Handler }[] = []
  plugin.configureServer({ middlewares: { use: (path, handler) => mounted.push({ path, handler }) } })
  return mounted[0]!
}

test('every Pyodide file of the plugin is in the installed package, below `pyodide/`', () => {
  const files = pyodideFiles(PYODIDE)
  expect(Object.keys(files).sort()).toEqual(
    ['pyodide-lock.json', 'pyodide.asm.mjs', 'pyodide.asm.wasm', 'pyodide.mjs', 'python_stdlib.zip'].map(
      (name) => `pyodide/${name}`,
    ),
  )
  for (const served of Object.values(files)) expect(existsSync((served as DiskFile).path)).toBe(true)
})

test('a build emits every file below the folder of the plugin', () => {
  const emitted: Emitted[] = []
  const plugin = hooks(runtimePlugin(() => FILES))
  plugin.configResolved({ base: '/' })
  plugin.generateBundle.call({ emitFile: (file) => String(emitted.push(file)) })
  expect(emitted.map((file) => [file.fileName, file.source])).toEqual([
    [`${FOLDER}/worker.js`, 'worker'],
    [`${FOLDER}/midimap.zip`, new Uint8Array([1, 2])],
  ])
})

test('a dev server serves the files below the base with their type and leaves other paths to Vite', () => {
  const { path, handler } = middleware('/app/')
  expect(path).toBe('/app/midimap')
  const headers: Record<string, string> = {}
  const ended: unknown[] = []
  const response = {
    setHeader: (name: string, value: string) => (headers[name] = value),
    end: (body: unknown) => ended.push(body),
  }
  const passed: string[] = []
  for (const url of ['/worker.js?v=1', '/other.js'])
    handler({ url } as Connect.IncomingMessage, response as unknown as ServerResponse, () => passed.push(url))
  expect([headers['Content-Type'], ended, passed]).toEqual(['text/javascript', ['worker'], ['/other.js']])
})
