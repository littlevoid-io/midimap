// The browser host of midimap: `createMidimap` starts the Python `core` (Pyodide) in a worker, with Web MIDI and the
// store on the page. The worker, Pyodide and the Python files come from the app's own origin (`midimap/`, served and
// emitted by the Vite plugin `midimap()`, `build/vite.ts`).
import type { StateStorage } from 'zustand/middleware'
import type { Transport } from '../transport.ts'
import type { Adapter } from './adapter.ts'
import type { Dragged } from './drags.ts'
import { Client } from './client.ts'
import type { Endpoint, Flag, Flags, FromWorker, Ports, Times, ToWorker } from './messages.ts'
import { requestMidi } from './midi.ts'
import { createStored, hydrated, type StoredView } from './store.ts'

export interface MidimapEvents {
  // The device status changed (also in the `state` of the panel).
  status(status: string): void
  // The MIDI ports open now (in, out): those of `ports`, or those found; empty: none.
  ports(ports: Ports): void
  // The names of the steps an undo and a redo would take back; null: none.
  history(undo: string | null, redo: string | null): void
  // The host failed on a message; it goes on with the next.
  error(message: string): void
}

export interface Midimap {
  // Resolves once the host runs, with its start times; rejects when it cannot start.
  readonly ready: Promise<Times>
  // For `mountPanel`.
  readonly transport: Transport
  // What the host keeps (map, preset files, fields); written by the host only.
  readonly store: StoredView
  // Adds the targets of an adapter; the returned function removes them.
  add(adapter: Adapter): () => void
  // Targets and owners dragged over the panel (null: no longer), the point of the drag and the drop, (u, v) from its
  // bottom left. Owners are mapped as one group each, from the control hit on.
  drag(items: Dragged | null): void
  point(u: number, v: number): void
  drop(items: Dragged, u: number, v: number): void
  // Binds targets to a control (`k1`, `s3`, ... of the device profile) from there on, as a drop on it does: one undo
  // step, kept in the store.
  bind(targets: string[], control: string): void
  // Runs an action as a device button does (`page.next`, `preset.save`, ...).
  act(action: string): void
  undo(): void
  redo(): void
  flag(name: Flag, value: boolean): void
  // Writes the current preset, or the live state (`_live.*`), as TouchDesigner does on a project save.
  save(): void
  // Stops the worker and closes the ports.
  close(): void
}

export interface MidimapOptions {
  // Where `worker.js`, `pyodide/` and `midimap.zip` are served; default `midimap/` of the document.
  base?: string | URL
  // Where the store is kept (`localStorage` by default), and its key there (`midimap`).
  storage?: StateStorage
  key?: string
  // Toggles of midimap; default `FLAGS`.
  flags?: Partial<Flags>
  // The device: one that `midimap({ devices, deviceFolder })` ships (`lcxl3`), or `generic`; default `auto`: the
  // first device whose ports are present, else `generic`, chosen again after a reconnect.
  device?: string
  // Encoders send ticks: they get no positions.
  relative?: boolean
  // MIDI in and out port names; default `AUTOMATIC`: the ports of the device found by their names.
  ports?: Ports
  // Web MIDI with SysEx; default `requestMidi`. A fake for tests and demos.
  midi?: () => Promise<MIDIAccess>
  events?: Partial<MidimapEvents>
}

// The defaults of the toggles, as on the `midimap` COMP.
export const FLAGS: Flags = {
  Active: true,
  Autoreconnect: true,
  Followselection: false,
  Followclosegaps: true,
  Dropinsequence: true,
  Toggleonturn: true,
  Changemarks: true,
  Paneldriveinedit: true,
  Panelhardwarepositions: true,
}
// No port set: the host finds them, as `Inport` and `Outport` left empty on the `midimap` COMP.
export const AUTOMATIC: Ports = ['', '']
// The device chosen by the port names, as `Driver` `auto` on the `midimap` COMP.
const AUTOMATIC_DEVICE = 'auto'

// The worker is a file of `base` as well, not a module of the app's bundle: no bundler has to find or rewrite it.
export function createMidimap(options: MidimapOptions = {}): Midimap {
  const base = new URL(options.base ?? 'midimap/', document.baseURI).href
  const worker = new Worker(new URL('worker.js', base), { type: 'module' })
  const endpoint: Endpoint<ToWorker, FromWorker> = worker
  const store = createStored(options.storage, options.key)
  const access = options.midi ?? requestMidi
  const client = new Client({ endpoint, store, access, events: options.events, terminate: () => worker.terminate() })
  const config = {
    device: options.device ?? AUTOMATIC_DEVICE,
    relative: options.relative ?? false,
    ports: options.ports ?? AUTOMATIC,
    flags: { ...FLAGS, ...options.flags },
  }
  void hydrated(store).then(() => client.start(base, config))
  return client
}
