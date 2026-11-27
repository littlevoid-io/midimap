// The files of `midimap.zip`, by one rule (`BROWSER`) on the files of the wheel: `core`, `drivers`, `browser` (the
// Python side of the browser host; they import only the stdlib and each other) and `devices` (the catalog, each
// device's tables and driver module, not its notes). Nothing of the TouchDesigner host, no `__init__.py`, no
// dist-info: each folder is a namespace package. Paths start at `midimap/`, as in the wheel. The package takes them
// from the wheel `uv build` makes (`wheel.ts`); the dev server and the tests from the source tree, by the same rule.
import { readdirSync, readFileSync } from 'node:fs'
import { join, relative } from 'node:path'
import { pack, type Entries } from './archive.ts'
import { MIDIMAP, SRC } from './paths.ts'

export const BROWSER = /^midimap\/(core|drivers|browser|devices)\/(?:[^/]+\/)*[^/]+\.(py|tsv)$/

// Archive path -> file on disk.
export type Sources = Map<string, string>

// The entries of `entries` the browser host loads.
export function browserEntries(entries: Entries): Entries {
  return new Map([...entries].filter(([path]) => BROWSER.test(path)))
}

// The files of the source tree the rule keeps.
export function sources(): Sources {
  const names = readdirSync(MIDIMAP, { recursive: true, encoding: 'utf8' }).map((name) => join(MIDIMAP, name))
  const files = names.map((file): [string, string] => [relative(SRC, file).replaceAll('\\', '/'), file])
  return new Map(files.filter(([path]) => BROWSER.test(path)).sort())
}

// `midimap.zip` from the source tree.
export function archive(): Uint8Array {
  return pack(new Map([...sources()].map(([path, file]) => [path, readFileSync(file)])))
}
