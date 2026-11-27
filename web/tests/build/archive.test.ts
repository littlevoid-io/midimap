// `midimap.zip` with the device folders an app ships (`build/archive.ts`, option `devices` of `midimap()`): the other
// device folders left out, every other file kept, a device the archive does not hold refused.
import { existsSync, readdirSync } from 'node:fs'
import { resolve } from 'node:path'
import { strToU8, unzipSync } from 'fflate'
import { expect, test } from 'vitest'
import { devicesIn, pack, withDevices } from '../../build/archive.ts'
import { MIDIMAP } from '../../build/paths.ts'
import { archive } from '../../build/sources.ts'

// The device folders of the repo: those with a profile, as the catalog finds them.
const DEVICES = resolve(MIDIMAP, 'devices')
const REPO_DEVICES = readdirSync(DEVICES)
  .filter((name) => existsSync(resolve(DEVICES, name, 'profile.tsv')))
  .sort()

const FILES = [
  'midimap/core/host.py',
  'midimap/devices/catalog.py',
  'midimap/devices/desk/driver.tsv',
  'midimap/devices/desk/profile.tsv',
  'midimap/devices/lcxl3/driver.py',
  'midimap/devices/lcxl3/profile.tsv',
]
const PACKED = pack(new Map(FILES.map((path) => [path, strToU8(path)])))

test('the archive of the repo holds every device folder of the repo, the XL3 among them', () => {
  expect(devicesIn(archive())).toEqual(REPO_DEVICES)
  expect(REPO_DEVICES).toContain('lcxl3')
  expect(devicesIn(PACKED)).toEqual(['desk', 'lcxl3'])
})

test('the devices asked for stay, the other device folders go, every other file stays', () => {
  const kept = Object.keys(unzipSync(withDevices(PACKED, ['desk'])))
  expect(kept).toEqual(FILES.filter((path) => !path.includes('/lcxl3/')))
  expect(withDevices(PACKED, ['desk'])).toEqual(withDevices(PACKED, ['desk']))
})

test('a device the archive does not hold is refused', () => {
  expect(() => withDevices(PACKED, ['desk', 'minilab'])).toThrow(
    'no device minilab in midimap.zip; its devices: desk, lcxl3',
  )
})
