// The files of `mapper.zip`: `core`, `drivers`, `browser` (the Python side of the browser host; they import only the
// stdlib and each other) and the XL3 profile. Paths in the archive start at `littlelib/`; no `__init__.py` is packed,
// so each folder is a namespace package and the TouchDesigner imports of `littlelib/__init__.py` never run.
// `archive()` packs them the same way each time: sorted, one fixed time.
import { readFileSync, readdirSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import { zipSync, type Zippable } from 'fflate'
import { MAPPER, MODULES } from './paths.ts'

const ROOTS = ['core', 'drivers', 'browser']
const PROFILE = 'profiles/lcxl3.tsv'

// A fixed time in every entry: the same files give the same archive.
const MTIME = new Date('2000-01-01T00:00:00Z')

// Archive path -> file on disk.
export type Sources = Map<string, string>

export function sources(): Sources {
  const files = [...ROOTS.flatMap((root) => pythonFiles(resolve(MAPPER, root))), resolve(MAPPER, PROFILE)]
  return new Map(files.map((file) => [archivePath(file), file]))
}

function pythonFiles(folder: string): string[] {
  return readdirSync(folder)
    .filter((name) => name.endsWith('.py'))
    .map((name) => join(folder, name))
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
