// The automatic device of the browser host on an app's device folder: `midimap.zip` with a folder packed by the Vite
// plugin (`build/project.ts`, as `devices/<id>/`), its `driver.py` run from its file in Pyodide. On the fake port
// names of that device the bridge chooses it at the first scan, finds its pair at the second and starts it by its
// driver module.
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import type { PyodideAPI } from 'pyodide'
import { withEntries } from '../../build/archive.ts'
import { projectDevices } from '../../build/project.ts'
import { bridgeOf } from '../../src/host/worker/python.ts'
import { CONFIG, find, run } from './devices.ts'

const FILES = {
  'profile.tsv': 'control\tkind\trow\tcol\tsource\tindex\nk1\tencoder\t1\t1\tch1ctrl1\t1\n',
  'driver.tsv': 'setting\tvalue\nname\tPad\nport\tPAD\n',
  'driver.py':
    'from midimap.drivers.driver import Driver\n\n\nclass Pad(Driver):\n' +
    '    def start(self, controls, relative=False):\n        return [(0xB0, 0x7F, 2)]\n',
}
const PORTS = { inputs: ['loopMIDI Port', 'PAD'], outputs: ['loopMIDI Port', 'PAD'] }

// `archive` with the device folder `pad` of an app, packed as the plugin packs it.
function packed(archive: Uint8Array): Uint8Array {
  const root = mkdtempSync(join(tmpdir(), 'midimap-app-'))
  try {
    mkdirSync(join(root, 'pad'))
    for (const [name, text] of Object.entries(FILES)) writeFileSync(join(root, 'pad', name), text)
    return withEntries(archive, projectDevices(root).entries)
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
}

// Why the automatic device of the app's folder does not run; empty when it does.
export function checkAutomatic(pyodide: PyodideAPI, archive: Uint8Array): string {
  const bridge = bridgeOf(pyodide, packed(archive), { ...CONFIG, device: 'auto' })
  const scan = find(run(bridge, { kind: 'load' }), 'scan')
  const again = find(run(bridge, { kind: 'scanned', id: scan?.id, ...PORTS, note: '' }), 'scan')
  if (again === undefined) return 'no scan for the ports of the device chosen'
  const opening = find(run(bridge, { kind: 'scanned', id: again.id, ...PORTS, note: '' }), 'open')
  if (JSON.stringify(opening?.ports) !== '["PAD","PAD"]') return `opened ${JSON.stringify(opening)}`
  const started = find(run(bridge, { kind: 'opened', id: opening?.id, connected: true, note: '' }), 'device')
  return JSON.stringify(started?.messages) === '[[176,127,2]]' ? '' : `started ${JSON.stringify(started)}`
}
