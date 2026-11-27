// The files of `midimap.zip`: `core`, `drivers`, `browser` (the Python side of the browser host; they import only the
// stdlib and each other), the device catalog and every device folder (`devices/<id>/`: its tables and driver module,
// not its notes). Paths in the archive start at `midimap/`; no `__init__.py` is packed, so each folder is a namespace
// package. `archive()` packs them the same way each time (`archive.ts`).
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join, relative, resolve } from 'node:path'
import { pack } from './archive.ts'
import { MIDIMAP, SRC } from './paths.ts'

const ROOTS = ['core', 'drivers', 'browser']
const DEVICES = resolve(MIDIMAP, 'devices')
const CATALOG = 'catalog.py'
// A device folder holds a profile, as the catalog finds it; the files of it the hosts read.
const PROFILE = 'profile.tsv'
const DEVICE_FILE = /\.(py|tsv)$/

// Archive path -> file on disk.
export type Sources = Map<string, string>

export function sources(): Sources {
  const files = [
    ...ROOTS.flatMap((root) => pythonFiles(resolve(MIDIMAP, root))),
    join(DEVICES, CATALOG),
    ...deviceFiles(),
  ]
  return new Map(files.map((file) => [archivePath(file), file]))
}

function pythonFiles(folder: string): string[] {
  return readdirSync(folder)
    .filter((name) => name.endsWith('.py'))
    .map((name) => join(folder, name))
}

function deviceFiles(): string[] {
  const folders = readdirSync(DEVICES)
    .map((name) => join(DEVICES, name))
    .filter((folder) => existsSync(join(folder, PROFILE)))
  return folders.flatMap((folder) =>
    readdirSync(folder)
      .filter((name) => DEVICE_FILE.test(name))
      .map((name) => join(folder, name)),
  )
}

function archivePath(file: string): string {
  return relative(SRC, file).replaceAll('\\', '/')
}

// `midimap.zip`.
export function archive(): Uint8Array {
  return pack(new Map([...sources()].map(([path, file]) => [path, readFileSync(file)])))
}
