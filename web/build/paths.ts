import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

// The folders of the repo the browser host reads its Python files from.
export const WEB = fileURLToPath(new URL('..', import.meta.url))
export const MAPPER = resolve(WEB, '..')
export const LITTLELIB = resolve(MAPPER, '../..')
export const MODULES = resolve(LITTLELIB, '..')
export const REPO = resolve(MODULES, '..')
export const PYODIDE = resolve(WEB, 'node_modules/pyodide')
