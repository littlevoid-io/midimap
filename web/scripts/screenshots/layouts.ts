// The layout image of each device of `src/midimap/devices` (a folder with a `profile.tsv`, as `devices/catalog.py`
// finds them): `docs/screenshots/devices/<id>.png`, the panel of the browser host on that device (`host.ts`), dark, in
// edit mode, six encoders and faders bound, the device status `ready`. A new device folder gets its image. Height:
// HEIGHTS by device, else HEIGHT.
import { existsSync, readdirSync } from 'node:fs'
import { resolve } from 'node:path'
import { REPO } from '../../build/paths.ts'
import type { Shot } from './shots.ts'

const DEVICES = resolve(REPO, 'src/midimap/devices')
const WIDTH = 960
const HEIGHT = 440
// Devices whose rows need more height than HEIGHT: the XL3 has nine rows with faders.
const HEIGHTS: Record<string, number> = { lcxl3: 560 }

function layoutOf(device: string): Shot {
  return {
    name: `devices/${device}`,
    variant: 'ready',
    query: `device=${device}`,
    steps: [{ wait: 'html[data-bound]' }],
    viewport: { width: WIDTH, height: HEIGHTS[device] ?? HEIGHT },
    scheme: 'dark',
    area: 'page',
  }
}

export const LAYOUTS: Shot[] = readdirSync(DEVICES, { withFileTypes: true })
  .filter((entry) => entry.isDirectory() && existsSync(resolve(DEVICES, entry.name, 'profile.tsv')))
  .map((entry) => layoutOf(entry.name))
