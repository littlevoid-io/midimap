import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

// The folders of the repo the browser host reads its Python files from.
export const WEB = fileURLToPath(new URL('..', import.meta.url))
export const REPO = resolve(WEB, '..')
// The folder that holds the package `midimap`.
export const SRC = resolve(REPO, 'src')
export const MIDIMAP = resolve(SRC, 'midimap')
export const PYODIDE = resolve(WEB, 'node_modules/pyodide')
