import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

// The folders of the repo the spike reads its Python files from.
export const SPIKE = fileURLToPath(new URL('..', import.meta.url))
export const MAPPER = resolve(SPIKE, '../..')
export const LITTLELIB = resolve(MAPPER, '../..')
export const MODULES = resolve(LITTLELIB, '..')
export const REPO = resolve(MODULES, '..')
export const PYODIDE = resolve(SPIKE, 'node_modules/pyodide')
