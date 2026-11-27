// The Python files the web build ships in `midimap.zip` (`build/sources.ts`): every module the browser host imports,
// from its bridge and the driver modules the catalog loads on, and the device tables; nothing of the TouchDesigner host
// and no device notes. A file missing from the list breaks the worker at run time only.
import { existsSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { unzipSync } from 'fflate'
import { expect, test } from 'vitest'
import { SRC } from '../../build/paths.ts'
import { archive, sources } from '../../build/sources.ts'

const BRIDGE = 'midimap/browser/bridge.py'
const DEVICE = ['midimap/devices/lcxl3/profile.tsv', 'midimap/devices/lcxl3/driver.tsv']
// The driver modules of the devices: the catalog imports them by name.
const DRIVER = /^midimap\/devices\/[^/]+\/driver\.py$/
const TOUCHDESIGNER = /^midimap\/(comp|panel|base|weblink|export)\//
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
  expect(drivers).toEqual(['midimap/devices/lcxl3/driver.py'])
  expect([...imported].filter((path) => !shipped.has(path))).toEqual([])
})

test('the archive holds the tables of the devices and nothing of the TouchDesigner host or the notes', () => {
  const paths = [...sources().keys()]
  expect(paths).toEqual(expect.arrayContaining(DEVICE))
  expect(paths.filter((path) => path.endsWith('.md'))).toEqual([])
  expect(paths.filter((path) => TOUCHDESIGNER.test(path))).toEqual([])
  expect(paths.filter((path) => !path.startsWith('midimap/'))).toEqual([])
})

test('the archive is the files on disk, packed the same way each time', () => {
  const packed = archive()
  expect(archive()).toEqual(packed)
  const entries = unzipSync(packed)
  expect(Object.keys(entries).sort()).toEqual([...sources().keys()].sort())
  for (const [path, file] of sources()) expect(Buffer.from(entries[path]!).equals(readFileSync(file))).toBe(true)
})
