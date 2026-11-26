// The files of `mapper.zip`: `core`, `drivers`, `browser` (the Python side of the browser host), the littlelib modules
// they import (followed through their imports) and the XL3 profile. Paths in the archive start at `littlelib/`; no
// `__init__.py` is packed, so each folder is a namespace package and the TouchDesigner imports of
// `littlelib/__init__.py` never run. `archive()` packs them the same way each time: sorted, one fixed time.
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import { zipSync, type Zippable } from 'fflate'
import { MAPPER, MODULES } from './paths.ts'

const ROOTS = ['core', 'drivers', 'browser']
const PROFILE = 'profiles/lcxl3.tsv'
// `from littlelib.x import y` and `import littlelib.x as y`.
const IMPORT = /^(?:from|import) (littlelib(?:\.\w+)+)/gm

// A fixed time in every entry: the same files give the same archive.
const MTIME = new Date('2000-01-01T00:00:00Z')

// Archive path -> file on disk.
export type Sources = Map<string, string>

export function sources(): Sources {
  const files: Sources = new Map()
  const pending = ROOTS.flatMap((root) => pythonFiles(resolve(MAPPER, root)))
  while (pending.length > 0) {
    const file = pending.pop() as string
    if (files.has(archivePath(file))) continue
    files.set(archivePath(file), file)
    pending.push(...imported(file))
  }
  files.set(archivePath(resolve(MAPPER, PROFILE)), resolve(MAPPER, PROFILE))
  return files
}

function pythonFiles(folder: string): string[] {
  return readdirSync(folder)
    .filter((name) => name.endsWith('.py'))
    .map((name) => join(folder, name))
}

// The littlelib module files `file` imports; a module that is a folder (namespace package) has none.
function imported(file: string): string[] {
  const names = [...readFileSync(file, 'utf8').matchAll(IMPORT)].map((match) => match[1] as string)
  return names.map((name) => resolve(MODULES, ...name.split('.')) + '.py').filter((path) => existsSync(path))
}

function archivePath(file: string): string {
  return relative(MODULES, file).replaceAll('\\', '/')
}

// `mapper.zip`.
export function archive(): Uint8Array {
  const entries: Zippable = {}
  for (const [path, file] of [...sources()].sort()) entries[path] = [readFileSync(file), { mtime: MTIME }]
  return zipSync(entries, { level: 9 })
}
