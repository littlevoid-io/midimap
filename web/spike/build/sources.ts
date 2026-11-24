// The files of `mapper.zip`: `core`, `drivers`, the littlelib modules they import (followed through their imports), the
// XL3 profile and the spike host. Paths in the archive start at `littlelib/`; no `__init__.py` is packed, so each
// folder is a namespace package and the TouchDesigner imports of `littlelib/__init__.py` never run.
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import { MAPPER, MODULES, SPIKE } from './paths.ts'

const ROOTS = ['core', 'drivers']
const PROFILE = 'profiles/lcxl3.tsv'
const HOST = 'python/host.py'
// `from littlelib.x import y` and `import littlelib.x as y`.
const IMPORT = /^(?:from|import) (littlelib(?:\.\w+)+)/gm

// Archive path -> file on disk.
export type Sources = Map<string, string>

export function sources(): Sources {
  const files: Sources = new Map([['host.py', resolve(SPIKE, HOST)]])
  const pending = [...ROOTS.flatMap((root) => pythonFiles(resolve(MAPPER, root))), ...imported(resolve(SPIKE, HOST))]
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
  const names = [...readFileSync(file, 'utf8').matchAll(IMPORT)].map((match) => match[1])
  return names.map((name) => resolve(MODULES, ...name.split('.')) + '.py').filter((path) => existsSync(path))
}

function archivePath(file: string): string {
  return relative(MODULES, file).replaceAll('\\', '/')
}
