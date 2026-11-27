// A device of tables only in the browser host: a folder with a profile and a driver table, written beside the unpacked
// `midimap.zip`, found by the catalog in Pyodide. On fake port names the bridge opens the pair its table names, sends
// the start of the table and writes the target of a control. Written before the catalog is first imported.
import type { PyodideAPI } from 'pyodide'
import type { Config, FromWorker } from '../../src/host/messages.ts'
import { AUTOMATIC, FLAGS } from '../../src/host/midimap.ts'
import { bridgeOf, SOURCES, type Bridge } from '../../src/host/worker/python.ts'

const FOLDER = `${SOURCES}/midimap/devices/desk`
const FILES = {
  'profile.tsv': 'control\tkind\trow\tcol\tsource\tindex\nk1\tencoder\t1\t1\tch1ctrl1\t1\n',
  'driver.tsv': 'setting\tvalue\nname\tDesk\nport\tDESK\nrole\tMIDIIN2 MIDIOUT2\nexclude\tMIDIOUT3\nstart\tB0 7F 01\n',
}
const PAIR = ['MIDIIN2 (DESK 1 MIDI)', 'MIDIOUT2 (DESK 1 MIDI)']
const PORTS = {
  inputs: ['DESK 1 MIDI', PAIR[0]],
  outputs: ['DESK 1 MIDI', PAIR[1], 'MIDIOUT3 (DESK 1 MIDI)'],
}
export const CONFIG: Config = {
  device: 'desk',
  relative: false,
  ports: AUTOMATIC,
  flags: FLAGS,
  stored: {
    map: 'control\ttarget\nk1\tdesk:Gain\n',
    files: {},
    fields: { page: 1, layer: 1, preset: '', mode: 'edit' },
  },
  params: [{ id: 'desk:Gain', label: 'Gain', style: 'float', value: 0 }],
  active: null,
}

export type Output = FromWorker & Record<string, unknown>

export function writeDevice(pyodide: PyodideAPI): void {
  pyodide.FS.mkdirTree(FOLDER)
  for (const [name, text] of Object.entries(FILES)) pyodide.FS.writeFile(`${FOLDER}/${name}`, text)
}

export function run(bridge: Bridge, input: Record<string, unknown>): Output[] {
  return JSON.parse(bridge.handle(JSON.stringify({ now: 1, ...input }))) as Output[]
}

export function find(outputs: Output[], kind: string): Output | undefined {
  return outputs.find((output) => output.kind === kind)
}

// Why the device of tables only does not run; empty when it does.
export function checkDevice(pyodide: PyodideAPI, archive: Uint8Array): string {
  const bridge = bridgeOf(pyodide, archive, CONFIG)
  run(bridge, { kind: 'load' })
  const opening = find(run(bridge, { kind: 'scanned', id: 1, ...PORTS, note: '' }), 'open')
  if (JSON.stringify(opening?.ports) !== JSON.stringify(PAIR)) return `opened ${JSON.stringify(opening)}`
  const started = find(run(bridge, { kind: 'opened', id: opening?.id, connected: true, note: '' }), 'device')
  if (JSON.stringify(started?.messages) !== '[[176,127,1]]') return `started ${JSON.stringify(started)}`
  const written = find(run(bridge, { kind: 'midi', message: [0xb0, 1, 127], time: 1.1 }), 'write')
  return JSON.stringify(written?.values) === '{"desk:Gain":1}' ? '' : `wrote ${JSON.stringify(written)}`
}
