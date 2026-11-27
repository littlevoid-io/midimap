// `midimap.zip` with the device folders an app ships (`build/archive.ts`, option `devices` of `midimap()`): the other
// device folders left out, every other file kept, a device the archive does not hold refused.
import { strToU8, unzipSync } from 'fflate'
import { expect, test } from 'vitest'
import { devicesIn, pack, withDevices } from '../../build/archive.ts'
import { archive } from '../../build/sources.ts'

const FILES = [
  'midimap/core/host.py',
  'midimap/devices/catalog.py',
  'midimap/devices/desk/driver.tsv',
  'midimap/devices/desk/profile.tsv',
  'midimap/devices/lcxl3/driver.py',
  'midimap/devices/lcxl3/profile.tsv',
]
const PACKED = pack(new Map(FILES.map((path) => [path, strToU8(path)])))

test('the archive of the repo holds the XL3', () => {
  expect(devicesIn(archive())).toEqual(['lcxl3'])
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
