// The device folders of a web app (`deviceFolder` of `midimap()`, `build/vite.ts`): `<folder>/<id>/` with
// `profile.tsv`, `driver.tsv` and an optional `driver.py`, packed into `midimap.zip` as `devices/<id>/` beside the
// package. The Python host merges them with the shipped devices as TouchDesigner merges its `Devicefolder`
// (`browser/devices.py`, `merged` of `devices/catalog.py`): one of a shipped id wins, a broken one is left out with
// its error in the status. The problems seen here (the id, a missing table) go to the log of the dev server too.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { join, resolve } from 'node:path'
import type { Entries } from './archive.ts'

// The files of a device folder that run; notes stay out.
const FILES = ['profile.tsv', 'driver.tsv', 'driver.py']
// The id rules of `projectDevices` (`devices/catalog.py`): lowercase letters and digits, not a menu item without a
// device.
const ID = /^[a-z0-9]+$/
const RESERVED = ['auto', 'generic']
// Where the archive holds them, as `PROJECT` of `browser/devices.py`.
export const PREFIX = 'devices'

export interface ProjectDevices {
  entries: Entries
  // One line per device folder that the host will leave out, for the log.
  problems: string[]
}

// The folder of the option below `root`: default `devices` where it exists; null: none. Throws on a folder set that
// does not exist.
export function projectFolder(root: string, folder: string | undefined): string | null {
  const path = resolve(root, folder ?? PREFIX)
  if (existsSync(path) && statSync(path).isDirectory()) return path
  if (folder === undefined) return null
  throw new Error(`midimap: deviceFolder ${folder} is not a folder below ${root}`)
}

// What the host will refuse in the device folder `id` holding `files`; empty: nothing.
function problem(id: string, files: string[]): string {
  if (!ID.test(id) || RESERVED.includes(id)) return 'the id is not lowercase letters and digits, or is reserved'
  return files.includes('driver.tsv') ? '' : 'driver.tsv is missing'
}

// The device folders of `folder` (those with a profile, as the catalog finds them), sorted, as archive entries.
export function projectDevices(folder: string): ProjectDevices {
  const entries: Entries = new Map()
  const problems: string[] = []
  const ids = readdirSync(folder).filter((id) => existsSync(join(folder, id, 'profile.tsv')))
  for (const id of ids.sort()) {
    const files = FILES.filter((name) => existsSync(join(folder, id, name)))
    for (const name of files) entries.set(`${PREFIX}/${id}/${name}`, readFileSync(join(folder, id, name)))
    const found = problem(id, files)
    if (found) problems.push(`device folder ${join(folder, id)} left out: ${found}`)
  }
  return { entries, problems }
}
