// The Python files the web build ships in `midimap.zip` (`build/sources.ts`): every module the browser host imports,
// from its bridge and the driver modules the catalog loads on, and the device tables; nothing of the TouchDesigner host
// and no device notes. The package takes them from the wheel, the dev server from the tree: both give the same bytes.
// A file the rule misses breaks the worker at run time only.
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { strToU8, unzipSync } from 'fflate'
import { expect, test } from 'vitest'
import { pack } from '../../build/archive.ts'
import { SRC } from '../../build/paths.ts'
import { archive, browserEntries, sources } from '../../build/sources.ts'
import { wheelEntries } from '../../build/wheel.ts'

const BRIDGE = 'midimap/browser/bridge.py'
const DEVICE = ['midimap/devices/lcxl3/profile.tsv', 'midimap/devices/lcxl3/driver.tsv']
// The driver modules of the devices: the catalog imports them by name.
const DRIVER = /^midimap\/devices\/[^/]+\/driver\.py$/
const TOUCHDESIGNER = /^midimap\/td\//
// `from midimap.a import (b, c)`, `from midimap.a import b`, `import midimap.a.b`; also inside functions.
const IMPORT = /^\s*(?:from\s+(midimap(?:\.\w+)+)\s+import\s+(\([^)]*\)|[^\n#]+)|import\s+(midimap(?:\.\w+)+))/gm

function onDisk(path: string): boolean {
  return existsSync(resolve(SRC, path))
}

// The files of `from <module> import <names>`: the module's own file, else the submodules it names.
function filesOf(module: string, names: string): string[] {
  const path = module.replaceAll('.', '/')
  if (onDisk(`${path}.py`)) return [`${path}.py`]
  const listed = names.replace(/[()]/g, '').split(',')
  return listed.map((name) => `${path}/${name.trim().split(/\s+/)[0]}.py`).filter((file) => !file.endsWith('/.py'))
}

function importsOf(path: string): string[] {
  const text = readFileSync(resolve(SRC, path), 'utf-8')
  return [...text.matchAll(IMPORT)].flatMap((found) =>
    found[3] ? [`${found[3].replaceAll('.', '/')}.py`] : filesOf(found[1]!, found[2]!),
  )
}

// The files `start` imports, directly or through others.
function reached(start: string): Set<string> {
  const seen = new Set<string>()
  const pending = [start]
  while (pending.length) {
    const path = pending.pop()!
    if (seen.has(path)) continue
    seen.add(path)
    pending.push(...importsOf(path))
  }
  return seen
}

test('the archive holds every module the bridge and the device drivers import, directly or through others', () => {
  const shipped = new Set(sources().keys())
  const drivers = [...shipped].filter((path) => DRIVER.test(path))
  const imported = new Set([BRIDGE, ...drivers].flatMap((start) => [...reached(start)]))
  expect(imported).toContain('midimap/core/host.py')
  expect(imported).toContain('midimap/devices/catalog.py')
  const modules = readdirSync(resolve(SRC, 'midimap/devices'))
    .map((name) => `midimap/devices/${name}/driver.py`)
    .filter((module) => existsSync(resolve(SRC, module)))
  expect(drivers.sort()).toEqual(modules.sort())
  expect([...imported].filter((path) => !shipped.has(path))).toEqual([])
})

test('the archive holds the tables of the devices and nothing of the TouchDesigner host or the notes', () => {
  const paths = [...sources().keys()]
  expect(paths).toEqual(expect.arrayContaining(DEVICE))
  expect(paths.filter((path) => path.endsWith('.md'))).toEqual([])
  expect(paths.filter((path) => TOUCHDESIGNER.test(path))).toEqual([])
  expect(paths.filter((path) => !path.startsWith('midimap/'))).toEqual([])
})

test('the rule keeps the files of the browser host from the entries of a wheel', () => {
  const kept = ['midimap/core/host.py', 'midimap/devices/catalog.py', 'midimap/devices/lcxl3/profile.tsv']
  const dropped = [
    'midimap/__init__.py',
    'midimap/td/midimap.py',
    'midimap/td/comp/host.py',
    'midimap/td/panel/panel.html',
    'midimap/devices/lcxl3/notes.md',
    'midimap-0.1.0.dist-info/METADATA',
  ]
  const entries = new Map([...kept, ...dropped].map((path) => [path, strToU8(path)]))
  expect([...browserEntries(entries).keys()]).toEqual(kept)
})

test('the archive of the package, from the wheel, is the archive of the dev server, from the source tree', () => {
  expect(pack(browserEntries(wheelEntries()))).toEqual(archive())
}, 60_000)

test('the archive is the files on disk, packed the same way each time', () => {
  const packed = archive()
  expect(archive()).toEqual(packed)
  const entries = unzipSync(packed)
  expect(Object.keys(entries).sort()).toEqual([...sources().keys()].sort())
  for (const [path, file] of sources()) expect(Buffer.from(entries[path]!).equals(readFileSync(file))).toBe(true)
})
