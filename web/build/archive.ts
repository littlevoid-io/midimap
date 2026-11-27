// `midimap.zip` as bytes: packed the same way each time (sorted entries, one fixed time), and repacked with the device
// folders an app ships (`midimap({ devices })`, `build/vite.ts`) and its own (`build/project.ts`). No Node file access:
// the Vite plugin bundles it.
import { unzipSync, zipSync, type Zippable } from 'fflate'

// A fixed time in every entry: the same files give the same archive.
const MTIME = new Date('2000-01-01T00:00:00Z')
// An entry of a device folder, `midimap/devices/<id>/<file>`, with its id.
const DEVICE = /^midimap\/devices\/([^/]+)\//

// Archive path -> file content.
export type Entries = Map<string, Uint8Array>

export function pack(entries: Entries): Uint8Array {
  const zippable: Zippable = {}
  for (const [path, data] of [...entries].sort()) zippable[path] = [data, { mtime: MTIME }]
  return zipSync(zippable, { level: 9 })
}

// The ids of the device folders in `archive`, sorted.
export function devicesIn(archive: Uint8Array): string[] {
  const ids = Object.keys(unzipSync(archive)).map((path) => DEVICE.exec(path)?.[1])
  return [...new Set(ids.filter((id) => id !== undefined))].sort()
}

// `archive` with the device folders `devices` only; throws on a device it does not hold.
export function withDevices(archive: Uint8Array, devices: string[]): Uint8Array {
  const shipped = devicesIn(archive)
  const unknown = devices.filter((device) => !shipped.includes(device))
  if (unknown.length > 0)
    throw new Error(`midimap: no device ${unknown.join(', ')} in midimap.zip; its devices: ${shipped.join(', ')}`)
  const entries = Object.entries(unzipSync(archive)).filter(([path]) => {
    const device = DEVICE.exec(path)?.[1]
    return device === undefined || devices.includes(device)
  })
  return pack(new Map(entries))
}

// `archive` with `entries` added; none: `archive` itself.
export function withEntries(archive: Uint8Array, entries: Entries): Uint8Array {
  if (entries.size === 0) return archive
  return pack(new Map([...Object.entries(unzipSync(archive)), ...entries]))
}
