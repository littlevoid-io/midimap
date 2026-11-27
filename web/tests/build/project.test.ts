// The app's device folders of the Vite plugin (`deviceFolder` of `midimap()`, `build/project.ts`): the folder found
// below the root, the device folders packed as `devices/<id>/` beside the shipped ones, notes left out, the folders the
// host will refuse reported.
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { strToU8, unzipSync } from 'fflate'
import { afterEach, beforeEach, expect, test } from 'vitest'
import { pack, withDevices, withEntries } from '../../build/archive.ts'
import { projectDevices, projectFolder } from '../../build/project.ts'

const TABLES = { 'profile.tsv': 'control\n', 'driver.tsv': 'setting\tvalue\n' }
let root = ''

function device(folder: string, id: string, files: Record<string, string>): void {
  mkdirSync(join(root, folder, id), { recursive: true })
  for (const [name, text] of Object.entries(files)) writeFileSync(join(root, folder, id, name), text)
}

beforeEach(() => {
  root = mkdtempSync(join(tmpdir(), 'midimap-project-'))
})

afterEach(() => rmSync(root, { recursive: true, force: true }))

test('the folder is `devices` below the root where it exists, else none; a folder set must exist', () => {
  expect(projectFolder(root, undefined)).toBeNull()
  expect(() => projectFolder(root, 'hardware')).toThrow('deviceFolder hardware is not a folder below')
  device('devices', 'desk', TABLES)
  device('hardware', 'desk', TABLES)
  expect(projectFolder(root, undefined)).toBe(join(root, 'devices'))
  expect(projectFolder(root, 'hardware')).toBe(join(root, 'hardware'))
})

test('the device folders are packed with their tables and driver module, sorted; notes and other folders stay out', () => {
  device('devices', 'pad', { ...TABLES, 'driver.py': 'pass\n', 'notes.md': '' })
  device('devices', 'desk', TABLES)
  device('devices', 'assets', { 'readme.md': '' })
  const { entries, problems } = projectDevices(join(root, 'devices'))
  expect([...entries.keys()]).toEqual([
    'devices/desk/profile.tsv',
    'devices/desk/driver.tsv',
    'devices/pad/profile.tsv',
    'devices/pad/driver.tsv',
    'devices/pad/driver.py',
  ])
  expect(problems).toEqual([])
})

test('a folder the host will refuse is packed, so its status names it, and reported for the log', () => {
  device('devices', 'Desk', TABLES)
  device('devices', 'generic', TABLES)
  device('devices', 'pad', { 'profile.tsv': 'control\n' })
  const { entries, problems } = projectDevices(join(root, 'devices'))
  expect(entries.has('devices/Desk/profile.tsv')).toBe(true)
  expect(problems.map((problem) => problem.replace(/^device folder .*[\\/](\w+) left out/, '$1'))).toEqual([
    'Desk: the id is not lowercase letters and digits, or is reserved',
    'generic: the id is not lowercase letters and digits, or is reserved',
    'pad: driver.tsv is missing',
  ])
})

test('the app devices join the shipped devices it selects; none leave the archive as it was', () => {
  const shipped = pack(
    new Map(
      ['midimap/devices/lcxl3/profile.tsv', 'midimap/devices/mft/profile.tsv'].map((path) => [path, strToU8(path)]),
    ),
  )
  const entries = new Map([['devices/lcxl3/profile.tsv', strToU8('app')]])
  const archive = withEntries(withDevices(shipped, ['lcxl3']), entries)
  expect(Object.keys(unzipSync(archive)).sort()).toEqual([
    'devices/lcxl3/profile.tsv',
    'midimap/devices/lcxl3/profile.tsv',
  ])
  expect(withEntries(shipped, new Map())).toBe(shipped)
})
